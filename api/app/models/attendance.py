from __future__ import annotations
from sqlmodel import SQLModel, Field
from sqlalchemy import UniqueConstraint
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import AttendanceStatus


class AttendanceRecordBase(SQLModel):
    event_id: str = Field(min_length=1, max_length=100)
    person_id: str = Field(min_length=1, max_length=100)
    status: AttendanceStatus
    justification: Optional[str] = Field(default=None, max_length=2000)
    arrived_at: Optional[str] = None
    left_at: Optional[str] = None


class AttendanceRecord(AttendanceRecordBase, TimestampsMixin, table=True):
    __tablename__ = "attendance_record"
    __table_args__ = (
        UniqueConstraint("event_id", "person_id"),
    )
    id: Optional[str] = Field(default=None, primary_key=True)
    event_id: str = Field(foreign_key="event.id")
    person_id: str = Field(foreign_key="person.id")


class AttendanceRecordCreate(AttendanceRecordBase):
    id: Optional[str] = None


class AttendanceRecordRead(AttendanceRecordBase):
    id: str
    created_at: datetime
    updated_at: datetime
