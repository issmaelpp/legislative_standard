from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from app.models.mixins import TimestampsMixin
from app.models.enums import VoteOption


class VoteBase(SQLModel):
    voter_id: Optional[str] = Field(default=None, max_length=100)
    option: VoteOption
    group: Optional[str] = Field(default=None, max_length=200)
    role: Optional[str] = Field(default=None, max_length=200)
    pair_id: Optional[str] = Field(default=None, max_length=100)
    weight: Optional[int] = Field(default=None, ge=0)

    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))


class Vote(VoteBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    vote_event_id: str = Field(foreign_key="voteevent.id")
    voter_id: Optional[str] = Field(default=None, foreign_key="person.id")
    pair_id: Optional[str] = Field(default=None, foreign_key="person.id")


class VoteCreate(VoteBase):
    id: Optional[str] = None


class VoteRead(VoteBase):
    id: str
    vote_event_id: str
