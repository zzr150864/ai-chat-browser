from typing import Optional
from sqlalchemy import select, func, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Tag, ConversationTag


async def list_tags(session: AsyncSession):
    q = (
        select(
            Tag,
            func.count(ConversationTag.conversation_id).label("conversation_count"),
        )
        .outerjoin(ConversationTag, Tag.id == ConversationTag.tag_id)
        .group_by(Tag.id)
        .order_by(Tag.name)
    )
    rows = (await session.execute(q)).all()
    result = []
    for tag, count in rows:
        tag.conversation_count = count
        result.append(tag)
    return result


async def create_tag(name: str, color: str, session: AsyncSession):
    tag = Tag(name=name, color=color)
    session.add(tag)
    await session.commit()
    await session.refresh(tag)
    return tag


async def update_tag(tag_id: int, data: dict, session: AsyncSession):
    q = update(Tag).where(Tag.id == tag_id).values(**data)
    await session.execute(q)
    await session.commit()


async def delete_tag(tag_id: int, session: AsyncSession):
    q = delete(Tag).where(Tag.id == tag_id)
    await session.execute(q)
    await session.commit()


async def add_tag_to_conversation(conv_id: int, tag_id: int, session: AsyncSession):
    ct = ConversationTag(conversation_id=conv_id, tag_id=tag_id)
    session.add(ct)
    await session.commit()


async def remove_tag_from_conversation(conv_id: int, tag_id: int, session: AsyncSession):
    q = delete(ConversationTag).where(
        ConversationTag.conversation_id == conv_id,
        ConversationTag.tag_id == tag_id,
    )
    await session.execute(q)
    await session.commit()
