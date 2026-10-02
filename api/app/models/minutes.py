from __future__ import annotations
from sqlmodel import SQLModel, Field
from sqlalchemy import UniqueConstraint
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import MinutesApprovalStatus, SignatureStatus


class MinutesBase(SQLModel):
    event_id: str = Field(min_length=1, max_length=100)
    text: Optional[str] = Field(default=None, max_length=100000)
    approval_status: MinutesApprovalStatus = MinutesApprovalStatus.PENDING
    approved_at_event_id: Optional[str] = Field(default=None, max_length=100)
    recorded_by_id: Optional[str] = Field(default=None, max_length=100)
    content_hash: Optional[str] = Field(default=None, max_length=64)
    signature_status: SignatureStatus = SignatureStatus.UNSIGNED
    signed_by_id: Optional[str] = Field(default=None, max_length=100)
    signed_at: Optional[str] = None
    countersigned_by_id: Optional[str] = Field(default=None, max_length=100)
    countersigned_at: Optional[str] = None


class Minutes(MinutesBase, TimestampsMixin, table=True):
    __table_args__ = (
        UniqueConstraint("event_id"),
    )
    id: Optional[str] = Field(default=None, primary_key=True)
    event_id: str = Field(foreign_key="event.id")
    approved_at_event_id: Optional[str] = Field(default=None, foreign_key="event.id")
    recorded_by_id: Optional[str] = Field(default=None, foreign_key="person.id")
    signed_by_id: Optional[str] = Field(default=None, foreign_key="user.id")
    countersigned_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class MinutesCreate(MinutesBase):
    id: Optional[str] = None


class MinutesRead(MinutesBase):
    id: str
    created_at: datetime
    updated_at: datetime


class MinutesPatch(SQLModel):
    text: Optional[str] = Field(default=None, max_length=100000)
    approval_status: Optional[MinutesApprovalStatus] = None