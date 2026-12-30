import uuid

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Hero
from schemas import HeroCreate


class HeroRepository:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def get_hero(self, hero_id: uuid.UUID) -> Hero | None:
        result = await self.db.execute(select(Hero).where(Hero.id == hero_id))
        hero = result.scalar_one_or_none()
        return hero

    async def remove_hero(self, hero: Hero):
        await self.db.delete(hero)
        await self.db.commit()

    async def create_hero(self, hero: HeroCreate):
        db_hero = Hero(**hero.model_dump())
        self.db.add(db_hero)
        await self.db.commit()
        await self.db.refresh(db_hero)
        return db_hero


def get_hero_repository(db: AsyncSession = Depends(get_db)):
    return HeroRepository(db)
