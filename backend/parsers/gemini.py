import json
from typing import List
from .base import BaseParser, ParsedConversation, ParsedMessage
from . import register_parser


@register_parser
class GeminiParser(BaseParser):
    platform_name = "gemini"

    def can_parse(self, file_path: str) -> bool:
        if not file_path.lower().endswith(".json"):
            return False
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Google Takeout format: array of conversation objects with 'messages'
            if isinstance(data, list) and len(data) > 0:
                item = data[0]
                return "messages" in item and isinstance(item.get("messages"), list)
            return False
        except Exception:
            return False

    def parse(self, file_path: str) -> List[ParsedConversation]:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        results = []
        for item in data:
            messages = []
            for msg in item.get("messages", []):
                content = ""
                role = "user"
                if isinstance(msg, dict):
                    role = "user" if msg.get("author") == "user" else "assistant"
                    # Gemini might store content in 'content' or 'parts'
                    if "content" in msg:
                        content = msg["content"]
                    elif "parts" in msg:
                        parts = msg["parts"]
                        if isinstance(parts, list):
                            content = " ".join(
                                p.get("text", "") if isinstance(p, dict) else str(p)
                                for p in parts
                            )
                    created_at = msg.get("created_at") or msg.get("create_time")
                else:
                    content = str(msg)

                if content.strip():
                    messages.append(ParsedMessage(
                        role=role,
                        content=content,
                        created_at=created_at if isinstance(created_at, str) else None,
                    ))

            title = item.get("title") or item.get("name") or "Gemini Chat"
            results.append(ParsedConversation(
                external_id=item.get("id") or item.get("conversation_id", ""),
                title=title,
                platform="gemini",
                messages=messages,
                created_at=item.get("created_at") or item.get("create_time"),
                updated_at=item.get("updated_at") or item.get("update_time"),
            ))
        return results
