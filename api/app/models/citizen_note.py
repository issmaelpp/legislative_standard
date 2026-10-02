from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import CitizenNoteStatus


class CitizenNoteBase(SQLModel):
    tracking_number: str = Field(min_length=1, max_length=20, unique=True)
    citizen_name: str = Field(min_length=1, max_length=200)
    citizen_phone: Optional[str] = Field(default=None, max_length=50)
    citizen_document: Optional[str] = Field(default=None, max_length=30)
    delivered_by_name: Optional[str] = Field(default=None, max_length=200)
    text: str = Field(min_length=1, max_length=10000)
    status: CitizenNoteStatus = CitizenNoteStatus.RECEIVED
    is_urgent: bool = False
    received_at: Optional[str] = None
    received_by_id: Optional[str] = Field(default=None, max_length=100)
    organization_id: str = Field(min_length=1, max_length=100)
    motion_id: Optional[str] = Field(default=None, max_length=100)
    event_id: Optional[str] = Field(default=None, max_length=100)
    agenda_item_id: Optional[str] = Field(default=None, max_length=100)
    committee_organization_id: Optional[str] = Field(default=None, max_length=100)
    resolution_text: Optional[str] = Field(default=None, max_length=5000)
    resolution_date: Optional[str] = None
    derived_to_dem: bool = False
    derived_date: Optional[str] = None
    derived_area: Optional[str] = Field(default=None, max_length=200)
    internal_notes: Optional[str] = Field(default=None, max_length=5000)


class CitizenNote(CitizenNoteBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    organization_id: str = Field(foreign_key="organization.id")
    received_by_id: Optional[str] = Field(default=None, foreign_key="person.id")
    motion_id: Optional[str] = Field(default=None, foreign_key="motion.id")
    event_id: Optional[str] = Field(default=None, foreign_key="event.id")
    agenda_item_id: Optional[str] = Field(default=None, foreign_key="agenda_item.id")
    committee_organization_id: Optional[str] = Field(default=None, foreign_key="organization.id")


class CitizenNoteCreate(CitizenNoteBase):
    tracking_number: Optional[str] = None
    id: Optional[str] = None


class CitizenNoteRead(CitizenNoteBase):
    id: str
    created_at: datetime
    updated_at: datetime


class CitizenNotePatch(SQLModel):
    citizen_name: Optional[str] = None
    citizen_phone: Optional[str] = None
    citizen_document: Optional[str] = None
    delivered_by_name: Optional[str] = None
    text: Optional[str] = None
    status: Optional[CitizenNoteStatus] = None
    is_urgent: Optional[bool] = None
    received_at: Optional[str] = None
    received_by_id: Optional[str] = None
    motion_id: Optional[str] = None
    event_id: Optional[str] = None
    agenda_item_id: Optional[str] = None
    committee_organization_id: Optional[str] = None
    resolution_text: Optional[str] = None
    resolution_date: Optional[str] = None
    derived_to_dem: Optional[bool] = None
    derived_date: Optional[str] = None
    derived_area: Optional[str] = None
    internal_notes: Optional[str] = None


class CitizenNoteTrackingRead(SQLModel):
    tracking_number: str
    status: CitizenNoteStatus
    text: str
    is_urgent: bool
    received_at: Optional[str] = None
    resolution_text: Optional[str] = None
    resolution_date: Optional[str] = None
    derived_to_dem: bool
    timeline: list
