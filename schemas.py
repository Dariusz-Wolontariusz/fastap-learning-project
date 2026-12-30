import uuid
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

Styles = Literal["rumba", "salsa", "bachata"]


class DanceStyles(StrEnum):
    salsa = "salsa"
    bachata = "bachata"
    rumba = "rumba"


class Tags(StrEnum):
    dancers = "dancers"
    classes = "classes"
    auth = "auth"


class DancerBase(BaseModel):
    name: str = Field(min_length=2, max_length=30)
    style: Styles
    city: str = Field(min_length=1, max_length=50)

    model_config = {
        "json_schema_extra": {
            "examples": [{"name": "Dariusz", "style": "rumba", "city": "Oslo"}]
        }
    }


class DancerUpdate(BaseModel):
    name: str | None = Field(min_length=2, max_length=30, default=None)
    style: Styles | None = None
    city: str | None = Field(min_length=1, max_length=35, default=None)


class DancerCreate(DancerBase):
    pass


class DancerOut(DancerBase):
    id: int


class DancerInDB(DancerOut):
    hashed_password: str


class DanceFilters(BaseModel):
    style: DanceStyles | None = None
    city: str | None = None
    skip: int = Field(0, ge=0)
    limit: int = Field(10, gt=0, le=50)


class DanceClassIn(BaseModel):
    name: str
    teacher: DancerBase
    students: list[DancerBase] = Field(min_length=2)
    starts_at: datetime
    duration: timedelta = timedelta(hours=1)


class DanceClassOut(DanceClassIn):
    ends_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str


"""Remove after doing tutorial"""


class HeroBase(BaseModel):
    name: str
    age: int | None = None


class HeroCreate(HeroBase):
    secret_name: str


class HeroPublic(HeroBase):
    id: uuid.UUID


class HeroUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    secret_name: str | None = None
