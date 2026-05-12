import json
import re
import datetime
from typing import List
from html import unescape
import httpx
from bs4 import BeautifulSoup
from .base import BaseParser, ParsedConversation, ParsedMessage
from . import register_parser


@register_parser
class DoubaoParser(BaseParser):
    platform_name = "doubao"

    # ---- File-based import (backup) ----

    def can_parse(self, file_path: str) -> bool:
        if not file_path.lower().endswith(".json"):
            return False
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and len(data) > 0:
                item = data[0]
                keys = set(item.keys()) if isinstance(item, dict) else set()
                if keys & {"chat_id", "thread_id", "share_info", "message_snapshot"}:
                    return True
            if isinstance(data, dict):
                keys = set(data.keys())
                if keys & {"conversations", "chats", "chat_list", "sessions"}:
                    return True
            return False
        except Exception:
            return False

    def parse(self, file_path: str) -> List[ParsedConversation]:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            items = data.get("conversations") or data.get("chats") or [data]
        else:
            items = data
        if not isinstance(items, list):
            items = [items]
        return self._extract_conversations(items)

    # ---- URL-based import ----

    def can_parse_url(self, url: str) -> bool:
        return "doubao.com/thread/" in url or "doubao.com/share/" in url

    def parse_url(self, url: str) -> List[ParsedConversation]:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        resp = httpx.get(url, headers=headers, follow_redirects=True, timeout=30)
        resp.raise_for_status()
        html = resp.text

        # Extract the data-fn-args attribute containing shareInfo + message_snapshot
        share_data = None
        match = re.search(
            r'data-fn-args="([^"]*message_snapshot[^"]*?)"\s*(?:nonce|data-|>)',
            html, re.DOTALL
        )
        if match:
            decoded = unescape(match.group(1))
            try:
                arr = json.loads(decoded)
                if isinstance(arr, list) and len(arr) >= 3:
                    share_data = arr[2]
            except json.JSONDecodeError:
                pass

        if not share_data:
            raise ValueError("Could not find conversation data in 豆包 page")

        data = share_data.get("data", share_data)
        share_info = data.get("share_info", {})
        title = share_info.get("share_name", "豆包 Chat")
        share_id = share_info.get("share_id", url.rstrip("/").split("/")[-1])
        share_time_ms = share_info.get("share_time", 0)

        msg_snapshot = data.get("message_snapshot", {})
        msg_list = msg_snapshot.get("message_list", [])

        if not msg_list:
            raise ValueError("No messages found in 豆包 share data")

        messages = []
        for msg in msg_list:
            role = self._determine_role(msg)
            text = self._extract_text(msg)
            if not text:
                continue

            ts = msg.get("create_time")
            created_at = None
            if ts:
                try:
                    created_at = datetime.datetime.fromtimestamp(ts).isoformat()
                except (ValueError, OSError):
                    pass

            messages.append(ParsedMessage(
                role=role,
                content=text,
                created_at=created_at,
            ))

        if not messages:
            raise ValueError("No messages could be extracted")

        created_at = None
        if share_time_ms:
            try:
                created_at = datetime.datetime.fromtimestamp(share_time_ms / 1000).isoformat()
            except (ValueError, OSError):
                pass

        return [ParsedConversation(
            external_id=share_id,
            title=title,
            platform="doubao",
            messages=messages,
            created_at=created_at,
        )]

    # ---- Helpers ----

    def _determine_role(self, msg: dict) -> str:
        """Determine if message is from user or assistant."""
        ext = msg.get("ext", {})
        # inner_bot_id is "0" for user messages, has value for bot/assistant
        inner_bot_id = ext.get("inner_bot_id", "")
        if inner_bot_id and inner_bot_id != "0":
            return "assistant"

        # message_type: 1 might be user, 2 might be assistant
        msg_type = msg.get("message_type")
        if msg_type == 2:
            return "assistant"

        # reply_id: "0" means root question, likely user
        reply_id = msg.get("reply_id", "")
        if reply_id == "0":
            return "user"

        # Check bot_id in ext
        bot_id = ext.get("bot_id", "")
        if bot_id and bot_id != "0":
            return "assistant"

        return "user"

    def _extract_text(self, msg: dict) -> str:
        """Extract text content from a message's content field."""
        content_raw = msg.get("content", "")
        if not content_raw:
            return ""

        try:
            blocks = json.loads(content_raw)
        except (json.JSONDecodeError, TypeError):
            return content_raw if isinstance(content_raw, str) else str(content_raw)

        if not isinstance(blocks, list):
            return str(blocks)

        texts = []
        for block in blocks:
            if isinstance(block, str):
                texts.append(block)
                continue
            if not isinstance(block, dict):
                continue

            block_type = block.get("block_type", 0)
            # Type 10040 = thinking/icon block, skip it
            if block_type == 10040:
                continue

            inner = block.get("content", {})

            # Case 1: inner is a dict with text_block (user messages)
            if isinstance(inner, dict):
                text_block = inner.get("text_block", {})
                if isinstance(text_block, dict):
                    text = text_block.get("text", "")
                    if text:
                        texts.append(text)
                        continue
                # Also check for direct text key
                text = inner.get("text", "")
                if text:
                    texts.append(text)
                continue

            # Case 2: inner is a JSON string (assistant messages)
            if isinstance(inner, str):
                try:
                    parsed = json.loads(inner)
                except (json.JSONDecodeError, TypeError):
                    # If it doesn't look like JSON metadata, include it
                    if not inner.startswith("{"):
                        texts.append(inner)
                    continue

                if isinstance(parsed, dict):
                    # Check for text content
                    text = parsed.get("text", "")
                    if text:
                        texts.append(text)
                    # Otherwise it's likely metadata (icon_url etc.), skip
                continue

        return "\n".join(texts)

    def _extract_conversations(self, items: list) -> List[ParsedConversation]:
        results = []
        for item in items:
            msgs_raw = (
                item.get("messages")
                or item.get("message_list")
                or item.get("chat_info", {}).get("messages")
                or []
            )
            messages = []
            for msg in msgs_raw:
                text = self._extract_text(msg)
                role = self._determine_role(msg) if isinstance(msg, dict) else "user"
                if text:
                    messages.append(ParsedMessage(
                        role=role,
                        content=text,
                        created_at=msg.get("created_at") if isinstance(msg, dict) else None,
                    ))

            title = (
                item.get("title")
                or item.get("share_name")
                or item.get("name")
                or "豆包 Chat"
            )
            ext_id = (
                item.get("id")
                or item.get("share_id")
                or item.get("chat_id")
                or ""
            )

            results.append(ParsedConversation(
                external_id=str(ext_id),
                title=title,
                platform="doubao",
                messages=messages,
                created_at=item.get("created_at") or item.get("share_time"),
            ))
        return results
