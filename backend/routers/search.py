import math
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from ..services import search_service

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search")
async def search(
    q: str = Query(..., min_length=1),
    platform: Optional[str] = Query(None),
    tag_id: Optional[int] = Query(None),
    page: int = 1,
    limit: int = 20,
    session: AsyncSession = Depends(get_session),
):
    rows, total = await search_service.search(session, q, platform, tag_id, page, limit)
    data = [
        {
            "conversation_id": row[0],
            "title": row[1],
            "platform": row[2],
            "snippet": row[3],
            "created_at": row[4],
            "message_count": row[5],
        }
        for row in rows
    ]
    return {
        "data": data,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": math.ceil(total / limit) if total > 0 else 0,
    }
