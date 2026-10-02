from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import (
    CommitteeReportClassification,
    CommitteeReportRecommendation,
)


class CommitteeReportBase(SQLModel):
    organization_id: str = Field(min_length=1, max_length=100)
    motion_id: str = Field(min_length=1, max_length=100)
    text: Optional[str] = Field(default=None, max_length=50000)
    classification: CommitteeReportClassification
    recommendation: CommitteeReportRecommendation
    rapporteur_id: Optional[str] = Field(default=None, max_length=100)
    date_submitted: Optional[str] = None
    deadline_date: Optional[str] = None
    notification_date: Optional[str] = None
    extension_granted: bool = False


class CommitteeReport(CommitteeReportBase, TimestampsMixin, table=True):
    __tablename__ = "committee_report"
    id: Optional[str] = Field(default=None, primary_key=True)
    organization_id: str = Field(foreign_key="organization.id")
    motion_id: str = Field(foreign_key="motion.id")
    rapporteur_id: Optional[str] = Field(default=None, foreign_key="person.id")


class CommitteeReportCreate(CommitteeReportBase):
    id: Optional[str] = None


class CommitteeReportRead(CommitteeReportBase):
    id: str
    created_at: datetime
    updated_at: datetime
