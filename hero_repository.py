from sqlalchemy.ext.asyncio import AsyncSession

class HeroRepository:
  def __init__(self, db: AsyncSession):
    self.db = db
    