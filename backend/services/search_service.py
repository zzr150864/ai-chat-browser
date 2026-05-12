from typing import Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def search(
    session: AsyncSession,
    query: str,
    platform: Optional[str] = None,
    tag_id: Optional[int] = None,
    page: int = 1,
    limit: int = 20,
):
    conditions = ["search_index MATCH :query"]
    params = {"query": f'"{query}"', "limit": limit, "offset": (page - 1) * limit}

    if platform:
        conditions.append("c.platform = :platform")
        params["platform"] = platform

    join_clause = ""
    if tag_id is not None:
        join_clause = "JOIN conversation_tags ct ON c.id = ct.conversation_id"
        conditions.append("ct.tag_id = :tag_id")
        params["tag_id"] = tag_id

    where = " AND ".join(conditions)

    count_sql = f"""
        SELECT COUNT(*) FROM search_index
        JOIN conversations c ON search_index.conversation_id = c.id
        {join_clause}
        WHERE {where}
    """
    total = (await session.execute(text(count_sql), params)).scalar()

    sql = f"""
        SELECT
            search_index.conversation_id,
            c.title,
            c.platform,
            snippet(search_index, 1, '<mark>', '</mark>', '...', 40) AS snippet,
            c.created_at,
            c.message_count
        FROM search_index
        JOIN conversations c ON search_index.conversation_id = c.id
        {join_clause}
        WHERE {where}
        ORDER BY rank
        LIMIT :limit OFFSET :offset
    """
    rows = (await session.execute(text(sql), params)).all()
    return rows, total
