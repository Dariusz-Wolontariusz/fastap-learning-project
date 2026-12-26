from sqlalchemy.ext.asyncio import create_async_engine

from models import Base

database_url = "postgresql+asyncpg://hero_user:hero_pass@localhost:5434/heroes_db"

engine = create_async_engine(database_url)


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
