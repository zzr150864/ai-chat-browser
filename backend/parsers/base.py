from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class ParsedMessage:
    role: str  # user | assistant | system
    content: str
    created_at: Optional[str] = None
    metadata: Optional[Dict] = None


@dataclass
class ParsedConversation:
    external_id: str
    title: str
    platform: str
    messages: List[ParsedMessage] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    metadata: Optional[Dict] = None


class BaseParser(ABC):
    @property
    @abstractmethod
    def platform_name(self) -> str: ...

    @abstractmethod
    def can_parse(self, file_path: str) -> bool:
        """Return True if this parser can handle the file at file_path."""
        ...

    @abstractmethod
    def parse(self, file_path: str) -> List[ParsedConversation]:
        """Parse file into normalized conversation objects."""
        ...

    # URL-based import (for platforms that support share links)
    def can_parse_url(self, url: str) -> bool:
        """Return True if this parser can handle the given URL."""
        return False

    def parse_url(self, url: str) -> List[ParsedConversation]:
        """Fetch a share link URL and parse conversations from it."""
        raise NotImplementedError
