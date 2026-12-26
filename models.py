import uuid

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

class Hero(Base):
    __tablename__ = 'heroes'

    name: Mapped[str] = mapped_column(index=True)
    age: Mapped[int | None] = mapped_column(default= None, index=True)
    secret_name: Mapped[str] = mapped_column()
