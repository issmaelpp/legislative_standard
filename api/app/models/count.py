from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from app.models.mixins import TimestampsMixin


class CountBase(SQLModel):
    vote_event_id: str = Field(min_length=1, max_length=100)
    option: str = Field(min_length=1, max_length=100)
    value: int = Field(ge=0)
    group_id: Optional[str] = Field(default=None, max_length=100)
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))


class Count(CountBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    vote_event_id: str = Field(foreign_key="voteevent.id")


class CountCreate(CountBase):
    id: Optional[str] = None


class CountRead(CountBase):
    id: str
