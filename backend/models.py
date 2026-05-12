import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    external_id = Column(String, nullable=True)
    platform = Column(String, nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=True)
    message_count = Column(Integer, nullable=False, default=0)
    is_archived = Column(Integer, nullable=False, default=0)
    is_favorite = Column(Integer, nullable=False, default=0)
    source_file = Column(String, nullable=True)
    metadata_json = Column(Text, nullable=True)
    imported_at = Column(DateTime, nullable=False, default=datetime.datetime.utcnow)

    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.seq")
    tags = relationship("Tag", secondary="conversation_tags", back_populates="conversations")


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (UniqueConstraint("conversation_id", "seq"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    seq = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=True)
    metadata_json = Column(Text, nullable=True)

    conversation = relationship("Conversation", back_populates="messages")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    color = Column(String, nullable=False, default="#6366f1")
    created_at = Column(DateTime, nullable=False, default=datetime.datetime.utcnow)

    conversations = relationship("Conversation", secondary="conversation_tags", back_populates="tags")


class ConversationTag(Base):
    __tablename__ = "conversation_tags"

    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
