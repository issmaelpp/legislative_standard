from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin, _utcnow
from app.models.enums import CitizenNoteStatus


class CitizenNoteStatusHistoryBase(SQLModel):
    note_id: str = Field(min_length=1, max_length=100)
    status: CitizenNoteStatus
    changed_at: datetime = Field(default_factory=_utcnow)
    changed_by_id: Optional[str] = Field(default=None, max_length=100)
    comment: Optional[str] = Field(default=None, max_length=500)


class CitizenNoteStatusHistory(CitizenNoteStatusHistoryBase, TimestampsMixin, table=True):
    __tablename__ = "citizen_note_status_history"
    id: Optional[str] = Field(default=None, primary_key=True)
    note_id: str = Field(foreign_key="citizennote.id", index=True)
    changed_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class CitizenNoteStatusHistoryCreate(CitizenNoteStatusHistoryBase):
    id: Optional[str] = None


class CitizenNoteStatusHistoryRead(CitizenNoteStatusHistoryBase):
    id: str
    created_at: datetime
    updated_at: datetime


class CitizenNoteTimelineEntry(SQLModel):
    status: CitizenNoteStatus
    changed_at: datetime