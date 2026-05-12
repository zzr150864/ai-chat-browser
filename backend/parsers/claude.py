import json
from typing import List
from .base import BaseParser, ParsedConversation, ParsedMessage
from . import register_parser


@register_parser
class ClaudeParser(BaseParser):
    platform_name = "claude"

    def can_parse(self, file_path: str) -> bool:
        if not file_path.lower().endswith(".json"):
            return False
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return isinstance(data, list) and len(data) > 0 and "chat_messages" in data[0]
        except Exception:
            return False

    def parse(self, file_path: str) -> List[ParsedConversation]:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        results = []
        for item in data:
            messages = []
            for msg in item.get("chat_messages", []):
                messages.append(ParsedMessage(
                    role=msg.get("sender", "user"),
                    content=msg.get("message", ""),
                    created_at=msg.get("created_at"),
                ))
            results.append(ParsedConversation(
                external_id=item.get("uuid", ""),
                title=item.get("name", "Untitled"),
                platform="claude",
                messages=messages,
                created_at=item.get("created_at"),
                updated_at=item.get("updated_at"),
            ))
        return results
