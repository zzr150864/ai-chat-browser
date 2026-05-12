import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel


# --- Conversation ---

class ConversationOut(BaseModel):
    id: int
    external_id: Optional[str] = None
    platform: str
    title: str
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None
    message_count: int
    is_archived: bool
    is_favorite: bool
    source_file: Optional[str] = None
    metadata_json: Optional[str] = None
    imported_at: datetime.datetime
    tags: List["TagOut"] = []

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_with_tags(cls, obj):
        return cls(
            id=obj.id,
            external_id=obj.external_id,
            platform=obj.platform,
            title=obj.title,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            message_count=obj.message_count,
            is_archived=bool(obj.is_archived),
            is_favorite=bool(obj.is_favorite),
            source_file=obj.source_file,
            metadata_json=obj.metadata_json,
            imported_at=obj.imported_at,
            tags=[TagOut.model_validate(t) for t in obj.tags],
        )


class ConversationUpdateIn(BaseModel):
    title: Optional[str] = None
    is_archived: Optional[bool] = None
    is_favorite: Optional[bool] = None


# --- Message ---

class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    seq: int
    created_at: Optional[datetime.datetime] = None
    metadata_json: Optional[str] = None

    model_config = {"from_attributes": True}


class ConversationDetailOut(ConversationOut):
    messages: List[MessageOut] = []

    @classmethod
    def from_orm_with_messages(cls, obj):
        return cls(
            id=obj.id,
            external_id=obj.external_id,
            platform=obj.platform,
            title=obj.title,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            message_count=obj.message_count,
            is_archived=bool(obj.is_archived),
            is_favorite=bool(obj.is_favorite),
            source_file=obj.source_file,
            metadata_json=obj.metadata_json,
            imported_at=obj.imported_at,
            tags=[TagOut.model_validate(t) for t in obj.tags],
            messages=[MessageOut.model_validate(m) for m in obj.messages],
        )


# --- Tag ---

class TagCreateIn(BaseModel):
    name: str
    color: str = "#6366f1"


class TagUpdateIn(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None


class TagOut(BaseModel):
    id: int
    name: str
    color: str
    conversation_count: int = 0

    model_config = {"from_attributes": True}


# --- Search ---

class SearchResult(BaseModel):
    conversation_id: int
    title: str
    platform: str
    snippet: str
    created_at: Optional[datetime.datetime] = None
    message_count: int


# --- Stats ---

class OverviewStats(BaseModel):
    total_conversations: int
    total_messages: int
    platform_counts: Dict[str, int]
    tag_count: int
    date_range: Optional[Dict[str, Optional[str]]] = None


class TimelinePoint(BaseModel):
    period: str
    count: int
    platform_breakdown: Dict[str, int]


class PlatformStats(BaseModel):
    platform: str
    count: int
    avg_messages_per_conv: float
    first_imported: Optional[datetime.datetime] = None
    last_imported: Optional[datetime.datetime] = None


# --- Import ---

class ImportResult(BaseModel):
    imported_count: int
    skipped_count: int
    errors: List[str] = []


# --- API envelope ---

class APIResponse(BaseModel):
    data: Optional[object] = None
    error: Optional[dict] = None

    @classmethod
    def ok(cls, data):
        return cls(data=data)

    @classmethod
    def fail(cls, code: str, message: str):
        return cls(error={"code": code, "message": message})
