from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import VoteEventClassification, MotionResult
from app.models.validators import validate_optional_date


class VoteEventBase(SQLModel):
    identifier: Optional[str] = Field(default=None, max_length=100)
    motion_id: Optional[str] = Field(default=None, max_length=100)
    organization_id: Optional[str] = Field(default=None, max_length=100)
    legislative_session_id: Optional[str] = Field(default=None, max_length=100)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    classification: Optional[VoteEventClassification] = None
    result: Optional[MotionResult] = None
    group_results: Optional[List[Dict[str, Any]]] = Field(default=[], sa_column=Column(JSON))

    counts: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("start_date", "end_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v)


class VoteEvent(VoteEventBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    motion_id: Optional[str] = Field(default=None, foreign_key="motion.id")
    organization_id: Optional[str] = Field(default=None, foreign_key="organization.id")


class VoteEventCreate(VoteEventBase):
    id: Optional[str] = None


class VoteEventRead(VoteEventBase):
    id: str
