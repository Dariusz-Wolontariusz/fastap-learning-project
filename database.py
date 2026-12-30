from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from models import Base

database_url = "postgresql+asyncpg://hero_user:hero_pass@localhost:5434/heroes_db"

engine = create_async_engine(database_url)


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    
async def get_db():    
    async with AsyncSessionLocal() as session:
        yield session