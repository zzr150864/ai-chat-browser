from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_session
from .. import schemas
from ..services import stats_service

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats/overview")
async def overview(session: AsyncSession = Depends(get_session)):
    data = await stats_service.overview(session)
    return schemas.APIResponse.ok(data)


@router.get("/stats/timeline")
async def timeline(
    granularity: str = Query("month"),
    session: AsyncSession = Depends(get_session),
):
    data = await stats_service.timeline(session, granularity)
    return schemas.APIResponse.ok(data)


@router.get("/stats/platforms")
async def platform_stats(session: AsyncSession = Depends(get_session)):
    data = await stats_service.platform_stats(session)
    return schemas.APIResponse.ok(data)
