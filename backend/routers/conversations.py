import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from .. import schemas
from ..services import conversation_service as svc

router = APIRouter(prefix="/api", tags=["conversations"])


@router.get("/conversations")
async def list_conversations(
    platform: Optional[str] = Query(None),
    tag_id: Optional[int] = Query(None),
    is_archived: Optional[bool] = Query(None),
    is_favorite: Optional[bool] = Query(None),
    sort_by: str = "imported_at",
    order: str = "desc",
    page: int = 1,
    limit: int = 20,
    session: AsyncSession = Depends(get_session),
):
    rows, total = await svc.get_conversations(
        session, platform, tag_id, is_archived, is_favorite, sort_by, order, page, limit
    )
    data = [schemas.ConversationOut.from_orm_with_tags(r) for r in rows]
    return {
        "data": data,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": math.ceil(total / limit) if total > 0 else 0,
    }


@router.get("/conversations/{conv_id}")
async def get_conversation(conv_id: int, session: AsyncSession = Depends(get_session)):
    conv = await svc.get_conversation_detail(conv_id, session)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return schemas.APIResponse.ok(schemas.ConversationDetailOut.from_orm_with_messages(conv))


@router.patch("/conversations/{conv_id}")
async def update_conversation(
    conv_id: int,
    body: schemas.ConversationUpdateIn,
    session: AsyncSession = Depends(get_session),
):
    updates = {}
    if body.title is not None:
        updates["title"] = body.title
    if body.is_archived is not None:
        updates["is_archived"] = int(body.is_archived)
    if body.is_favorite is not None:
        updates["is_favorite"] = int(body.is_favorite)
    if not updates:
        return schemas.APIResponse.ok(None)
    await svc.update_conversation(conv_id, updates, session)
    return schemas.APIResponse.ok(None)


@router.delete("/conversations/{conv_id}")
async def delete_conversation(conv_id: int, session: AsyncSession = Depends(get_session)):
    await svc.delete_conversation(conv_id, session)
    return schemas.APIResponse.ok(None)
