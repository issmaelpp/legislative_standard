from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import PostRole
from app.models.validators import validate_optional_date

class PostBase(SQLModel):
    label: str = Field(min_length=1, max_length=500)
    other_label: Optional[str] = Field(default=None, max_length=500)
    role: Optional[PostRole] = None
    organization_id: str = Field(min_length=1, max_length=100)
    area_id: Optional[str] = Field(default=None, max_length=100)
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    contact_details: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    links: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("start_date", "end_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v, allow_time=False)

class Post(PostBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    organization_id: str = Field(foreign_key="organization.id")
    area_id: Optional[str] = Field(default=None, foreign_key="area.id")

class PostCreate(PostBase):
    id: Optional[str] = None

class PostRead(PostBase):
    id: str
