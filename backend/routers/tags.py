from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from .. import schemas
from ..services import tag_service

router = APIRouter(prefix="/api", tags=["tags"])


@router.get("/tags")
async def list_tags(session: AsyncSession = Depends(get_session)):
    tags = await tag_service.list_tags(session)
    return [schemas.TagOut.model_validate(t) for t in tags]


@router.post("/tags")
async def create_tag(body: schemas.TagCreateIn, session: AsyncSession = Depends(get_session)):
    tag = await tag_service.create_tag(body.name, body.color, session)
    return schemas.TagOut.model_validate(tag)


@router.patch("/tags/{tag_id}")
async def update_tag(tag_id: int, body: schemas.TagUpdateIn, session: AsyncSession = Depends(get_session)):
    updates = {}
    if body.name is not None:
        updates["name"] = body.name
    if body.color is not None:
        updates["color"] = body.color
    if updates:
        await tag_service.update_tag(tag_id, updates, session)
    return schemas.APIResponse.ok(None)


@router.delete("/tags/{tag_id}")
async def delete_tag(tag_id: int, session: AsyncSession = Depends(get_session)):
    await tag_service.delete_tag(tag_id, session)
    return schemas.APIResponse.ok(None)


@router.post("/conversations/{conv_id}/tags")
async def add_tag(conv_id: int, body: dict, session: AsyncSession = Depends(get_session)):
    tag_id = body.get("tag_id")
    if not tag_id:
        raise HTTPException(status_code=400, detail="tag_id required")
    await tag_service.add_tag_to_conversation(conv_id, tag_id, session)
    return schemas.APIResponse.ok(None)


@router.delete("/conversations/{conv_id}/tags/{tag_id}")
async def remove_tag(conv_id: int, tag_id: int, session: AsyncSession = Depends(get_session)):
    await tag_service.remove_tag_from_conversation(conv_id, tag_id, session)
    return schemas.APIResponse.ok(None)
