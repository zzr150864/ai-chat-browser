from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from .config import DATABASE_URL
from . import models

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
        # Create FTS5 virtual table if not exists
        await conn.execute(text("""
            CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(
                conversation_id UNINDEXED,
                title,
                content
            )
        """))
    # Create FTS triggers if they don't exist (for auto-sync)
    async with engine.begin() as conn:
        # We manage FTS manually in the service layer for simplicity
        pass


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
