from sqlalchemy import select, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import Conversation, Message, Tag


async def overview(session: AsyncSession):
    total_conv = (await session.execute(select(func.count(Conversation.id)))).scalar()
    total_msg = (await session.execute(select(func.count(Message.id)))).scalar()
    tag_count = (await session.execute(select(func.count(Tag.id)))).scalar()

    platform_rows = await session.execute(
        select(Conversation.platform, func.count(Conversation.id))
        .group_by(Conversation.platform)
    )
    platform_counts = {row[0]: row[1] for row in platform_rows}

    date_range = await session.execute(
        select(func.min(Conversation.created_at), func.max(Conversation.created_at))
    )
    earliest, latest = date_range.first()
    date_range_dict = {
        "earliest": earliest.isoformat() if earliest else None,
        "latest": latest.isoformat() if latest else None,
    }

    return {
        "total_conversations": total_conv,
        "total_messages": total_msg,
        "platform_counts": platform_counts,
        "tag_count": tag_count,
        "date_range": date_range_dict,
    }


async def timeline(session: AsyncSession, granularity: str = "month"):
    if granularity == "week":
        fmt = "%Y-%W"
    else:
        fmt = "%Y-%m"

    rows = await session.execute(
        select(
            func.strftime(fmt, Conversation.created_at).label("period"),
            Conversation.platform,
            func.count(Conversation.id).label("count"),
        )
        .where(Conversation.created_at.isnot(None))
        .group_by("period", Conversation.platform)
        .order_by("period")
    )
    result = {}
    for period, platform, count in rows:
        if period not in result:
            result[period] = {"period": period, "count": 0, "platform_breakdown": {}}
        result[period]["count"] += count
        result[period]["platform_breakdown"][platform] = count

    return list(result.values())


async def platform_stats(session: AsyncSession):
    rows = await session.execute(
        select(
            Conversation.platform,
            func.count(Conversation.id).label("count"),
            func.avg(Conversation.message_count).label("avg_msgs"),
            func.min(Conversation.imported_at).label("first"),
            func.max(Conversation.imported_at).label("last"),
        ).group_by(Conversation.platform)
    )
    return [
        {
            "platform": row[0],
            "count": row[1],
            "avg_messages_per_conv": round(float(row[2] or 0), 1),
            "first_imported": row[3],
            "last_imported": row[4],
        }
        for row in rows
    ]
