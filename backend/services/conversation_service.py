import json
import datetime
from typing import Optional
from sqlalchemy import select, func, delete, text, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..models import Conversation, Message
from ..parsers import detect_parser, detect_parser_for_url, get_parser


async def import_file(
    file_path: str,
    source_filename: str,
    platform_hint: Optional[str],
    session: AsyncSession,
) -> tuple:
    parser = None
    if platform_hint:
        parser = get_parser(platform_hint)
    if not parser:
        parser = detect_parser(file_path)
    if not parser:
        return 0, 0, ["Could not detect parser for this file"]

    try:
        parsed = parser.parse(file_path)
    except Exception as e:
        return 0, 0, [f"Parse error: {e}"]

    imported = 0
    skipped = 0
    errors = []

    for pc in parsed:
        try:
            existing = await session.execute(
                select(Conversation).where(
                    Conversation.external_id == pc.external_id,
                    Conversation.platform == pc.platform,
                )
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue

            created_at = _parse_dt(pc.created_at)
            updated_at = _parse_dt(pc.updated_at)

            conv = Conversation(
                external_id=pc.external_id,
                platform=pc.platform,
                title=pc.title,
                created_at=created_at,
                updated_at=updated_at,
                message_count=len(pc.messages),
                source_file=source_filename,
                metadata_json=json.dumps(pc.metadata) if pc.metadata else None,
                imported_at=datetime.datetime.utcnow(),
            )
            session.add(conv)
            await session.flush()

            for i, pm in enumerate(pc.messages):
                session.add(Message(
                    conversation_id=conv.id,
                    role=pm.role,
                    content=pm.content,
                    seq=i,
                    created_at=_parse_dt(pm.created_at),
                    metadata_json=json.dumps(pm.metadata) if pm.metadata else None,
                ))

            full_text = " ".join(pm.content for pm in pc.messages if pm.content)
            await session.execute(
                text("INSERT INTO search_index(conversation_id, title, content) VALUES (:cid, :title, :content)"),
                {"cid": conv.id, "title": pc.title, "content": full_text},
            )

            imported += 1
        except Exception as e:
            errors.append(f"Error importing '{pc.title}': {e}")

    await session.commit()
    return imported, skipped, errors


async def import_url(
    url: str,
    platform_hint: Optional[str],
    session: AsyncSession,
) -> tuple:
    parser = None
    if platform_hint:
        parser = get_parser(platform_hint)
    if not parser:
        parser = detect_parser_for_url(url)
    if not parser:
        return 0, 0, ["Could not detect parser for this URL. Supported: DeepSeek share links, 豆包 thread links."]

    try:
        parsed = parser.parse_url(url)
    except Exception as e:
        return 0, 0, [f"Parse error: {e}"]

    imported = 0
    skipped = 0
    errors = []

    for pc in parsed:
        try:
            existing = await session.execute(
                select(Conversation).where(
                    Conversation.external_id == pc.external_id,
                    Conversation.platform == pc.platform,
                )
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue

            created_at = _parse_dt(pc.created_at)
            updated_at = _parse_dt(pc.updated_at)

            conv = Conversation(
                external_id=pc.external_id,
                platform=pc.platform,
                title=pc.title,
                created_at=created_at,
                updated_at=updated_at,
                message_count=len(pc.messages),
                source_file=url,
                metadata_json=json.dumps(pc.metadata) if pc.metadata else None,
                imported_at=datetime.datetime.utcnow(),
            )
            session.add(conv)
            await session.flush()

            for i, pm in enumerate(pc.messages):
                session.add(Message(
                    conversation_id=conv.id,
                    role=pm.role,
                    content=pm.content,
                    seq=i,
                    created_at=_parse_dt(pm.created_at),
                    metadata_json=json.dumps(pm.metadata) if pm.metadata else None,
                ))

            full_text = " ".join(pm.content for pm in pc.messages if pm.content)
            await session.execute(
                text("INSERT INTO search_index(conversation_id, title, content) VALUES (:cid, :title, :content)"),
                {"cid": conv.id, "title": pc.title, "content": full_text},
            )

            imported += 1
        except Exception as e:
            errors.append(f"Error importing '{pc.title}': {e}")

    await session.commit()
    return imported, skipped, errors


def _parse_dt(val: Optional[str]) -> Optional[datetime.datetime]:
    if not val:
        return None
    try:
        return datetime.datetime.fromisoformat(val.replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None


async def get_conversations(
    session: AsyncSession,
    platform: Optional[str] = None,
    tag_id: Optional[int] = None,
    is_archived: Optional[bool] = None,
    is_favorite: Optional[bool] = None,
    sort_by: str = "imported_at",
    order: str = "desc",
    page: int = 1,
    limit: int = 20,
):
    conditions = []
    if platform:
        conditions.append(Conversation.platform == platform)
    if is_archived is not None:
        conditions.append(Conversation.is_archived == int(is_archived))
    if is_favorite is not None:
        conditions.append(Conversation.is_favorite == int(is_favorite))

    if tag_id is not None:
        from ..models import ConversationTag
        conditions.append(
            Conversation.id.in_(
                select(ConversationTag.conversation_id).where(ConversationTag.tag_id == tag_id)
            )
        )

    count_q = select(func.count(Conversation.id))
    if conditions:
        count_q = count_q.where(*conditions)
    total = (await session.execute(count_q)).scalar()

    q = select(Conversation).options(selectinload(Conversation.tags))
    if conditions:
        q = q.where(*conditions)
    sort_col = getattr(Conversation, sort_by, Conversation.imported_at)
    if order == "asc":
        q = q.order_by(sort_col.asc())
    else:
        q = q.order_by(sort_col.desc())
    q = q.offset((page - 1) * limit).limit(limit)

    rows = (await session.execute(q)).scalars().all()
    return rows, total


async def get_conversation_detail(conv_id: int, session: AsyncSession):
    q = select(Conversation).options(
        selectinload(Conversation.tags),
        selectinload(Conversation.messages),
    ).where(Conversation.id == conv_id)
    result = await session.execute(q)
    return result.scalar_one_or_none()


async def update_conversation(conv_id: int, data: dict, session: AsyncSession):
    q = update(Conversation).where(Conversation.id == conv_id).values(**data)
    await session.execute(q)
    await session.commit()


async def delete_conversation(conv_id: int, session: AsyncSession):
    await session.execute(text("DELETE FROM search_index WHERE conversation_id = :cid"), {"cid": conv_id})
    q = delete(Conversation).where(Conversation.id == conv_id)
    await session.execute(q)
    await session.commit()
