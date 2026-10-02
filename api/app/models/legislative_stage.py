from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import LegislativeStageEnum


class LegislativeStageBase(SQLModel):
    motion_id: str = Field(min_length=1, max_length=100)
    stage: LegislativeStageEnum
    article_number: Optional[int] = None
    vote_event_id: Optional[str] = Field(default=None, max_length=100)
    result: Optional[str] = Field(default=None, max_length=100)
    date: Optional[str] = None

    class Config:
        indexes = [("motion_id", "stage")]


class LegislativeStage(LegislativeStageBase, TimestampsMixin, table=True):
    __tablename__ = "legislative_stage"
    id: Optional[str] = Field(default=None, primary_key=True)
    motion_id: str = Field(foreign_key="motion.id")
    vote_event_id: Optional[str] = Field(default=None, foreign_key="voteevent.id")


class LegislativeStageCreate(LegislativeStageBase):
    id: Optional[str] = None


class LegislativeStageRead(LegislativeStageBase):
    id: str
    created_at: datetime
    updated_at: datetime
