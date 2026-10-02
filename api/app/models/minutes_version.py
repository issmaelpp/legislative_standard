from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import MinutesApprovalStatus


class MinutesVersionBase(SQLModel):
    minutes_id: str = Field(min_length=1, max_length=100)
    text: Optional[str] = Field(default=None, max_length=100000)
    approval_status_snapshot: MinutesApprovalStatus = MinutesApprovalStatus.PENDING
    edited_by_id: Optional[str] = Field(default=None, max_length=100)
    change_summary: Optional[str] = Field(default=None, max_length=500)


class MinutesVersion(MinutesVersionBase, TimestampsMixin, table=True):
    __tablename__ = "minutes_version"
    id: Optional[str] = Field(default=None, primary_key=True)
    minutes_id: str = Field(foreign_key="minutes.id")
    edited_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class MinutesVersionRead(MinutesVersionBase):
    id: str
    created_at: datetime
    updated_at: datetime
