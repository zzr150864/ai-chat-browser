import json
import re
from typing import List
import httpx
from bs4 import BeautifulSoup
from .base import BaseParser, ParsedConversation, ParsedMessage
from . import register_parser


@register_parser
class DeepSeekParser(BaseParser):
    platform_name = "deepseek"

    # ---- File-based import (backup) ----

    def can_parse(self, file_path: str) -> bool:
        if not file_path.lower().endswith(".json"):
            return False
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "conversations" in data:
                return True
            if isinstance(data, list) and len(data) > 0:
                item = data[0]
                return isinstance(item, dict) and ("messages" in item or "session" in item or "chat_session" in item)
            return False
        except Exception:
            return False

    def parse(self, file_path: str) -> List[ParsedConversation]:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("conversations") if isinstance(data, dict) else data
        if not isinstance(items, list):
            items = [items]
        return self._extract_conversations(items)

    # ---- URL-based import ----

    def can_parse_url(self, url: str) -> bool:
        return "chat.deepseek.com/share/" in url or "chat.deepseek.com/a/d/" in url

    def parse_url(self, url: str) -> List[ParsedConversation]:
        # Extract share_id from URL
        # https://chat.deepseek.com/share/kxybtclc5i7ogo217k
        share_id = url.rstrip("/").split("/")[-1]

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Origin": "https://chat.deepseek.com",
            "Referer": "https://chat.deepseek.com/",
        }

        # Use the official share content API
        api_url = f"https://chat.deepseek.com/api/v0/share/content?share_id={share_id}"
        resp = httpx.get(api_url, headers=headers, follow_redirects=True, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        if data.get("code") != 0:
            raise ValueError(f"API error: {data.get('msg', 'unknown error')}")

        biz_data = data.get("data", {}).get("biz_data", {})
        title = biz_data.get("title", "Shared Conversation")
        msgs_raw = biz_data.get("messages", [])

        messages = []
        for msg in msgs_raw:
            role = "user" if msg.get("role") == "USER" else "assistant"
            content = msg.get("content", "")
            if content:
                ts = msg.get("inserted_at")
                created_at = None
                if ts:
                    import datetime
                    try:
                        created_at = datetime.datetime.fromtimestamp(ts).isoformat()
                    except (ValueError, OSError):
                        created_at = str(ts)
                messages.append(ParsedMessage(
                    role=role,
                    content=content,
                    created_at=created_at,
                ))

        if not messages:
            raise ValueError("No messages found in share content")

        return [ParsedConversation(
            external_id=share_id,
            title=title,
            platform="deepseek",
            messages=messages,
        )]

    # ---- Helpers ----

    def _normalize_messages(self, msgs: list) -> list:
        result = []
        for msg in msgs:
            if not isinstance(msg, dict):
                continue
            role = msg.get("role", "user").lower()
            if role in ("assistant", "ai", "bot"):
                role = "assistant"
            elif role in ("user", "human"):
                role = "user"
            content = msg.get("content", "")
            if not content:
                continue
            result.append(ParsedMessage(
                role=role,
                content=content,
                created_at=msg.get("created_at") or msg.get("timestamp"),
            ))
        return result

    def _extract_conversations(self, items: list) -> List[ParsedConversation]:
        results = []
        for item in items:
            msgs_raw = item.get("messages") or item.get("session", {}).get("messages") or []
            messages = self._normalize_messages(msgs_raw)
            title = item.get("title") or item.get("name") or "DeepSeek Chat"
            results.append(ParsedConversation(
                external_id=item.get("id") or item.get("session_id", ""),
                title=title,
                platform="deepseek",
                messages=messages,
                created_at=item.get("created_at") or item.get("create_time"),
                updated_at=item.get("updated_at"),
            ))
        return results
