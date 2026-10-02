from __future__ import annotations
from sqlmodel import SQLModel, Field
from sqlalchemy import UniqueConstraint
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import AgendaItemClassification


class AgendaItemBase(SQLModel):
    event_id: str = Field(min_length=1, max_length=100)
    order: int = Field(ge=0)
    classification: AgendaItemClassification
    motion_id: Optional[str] = Field(default=None, max_length=100)
    has_committee_report: bool = False
    note: Optional[str] = Field(default=None, max_length=2000)


class AgendaItem(AgendaItemBase, TimestampsMixin, table=True):
    __tablename__ = "agenda_item"
    __table_args__ = (
        UniqueConstraint("event_id", "order"),
        {"sqlite_autoincrement": True}
    )
    id: Optional[str] = Field(default=None, primary_key=True)
    event_id: str = Field(foreign_key="event.id")
    motion_id: Optional[str] = Field(default=None, foreign_key="motion.id")


class AgendaItemCreate(AgendaItemBase):
    id: Optional[str] = None


class AgendaItemRead(AgendaItemBase):
    id: str
    created_at: datetime
    updated_at: datetime
