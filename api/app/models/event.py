from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import EventClassification, EventStatus
from app.models.validators import validate_optional_date


class EventBase(SQLModel):
    name: str = Field(min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=10000)
    classification: Optional[EventClassification] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    status: Optional[EventStatus] = None
    location: Optional[str] = Field(default=None, max_length=500)
    organization_id: Optional[str] = Field(default=None, max_length=100)
    parent_id: Optional[str] = Field(default=None, max_length=100)
    quorum_achieved: Optional[bool] = None
    members_present_at_opening: Optional[int] = None
    slug: Optional[str] = Field(default=None, max_length=255)
    stream_url: Optional[str] = Field(default=None, max_length=500)
    recording_url: Optional[str] = Field(default=None, max_length=500)

    identifiers: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    attendees: List[str] = Field(default=[], sa_column=Column(JSON))
    links: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("start_date", "end_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v)


class Event(EventBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    organization_id: Optional[str] = Field(default=None, foreign_key="organization.id")
    parent_id: Optional[str] = Field(default=None, foreign_key="event.id")


class EventCreate(EventBase):
    id: Optional[str] = None


class EventRead(EventBase):
    id: str

class EventPatch(SQLModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=10000)
    classification: Optional[EventClassification] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    status: Optional[EventStatus] = None
    location: Optional[str] = Field(default=None, max_length=500)
    organization_id: Optional[str] = Field(default=None, max_length=100)
    parent_id: Optional[str] = Field(default=None, max_length=100)
    quorum_achieved: Optional[bool] = None
    members_present_at_opening: Optional[int] = None
    slug: Optional[str] = Field(default=None, max_length=255)
    stream_url: Optional[str] = Field(default=None, max_length=500)
    recording_url: Optional[str] = Field(default=None, max_length=500)
    identifiers: Optional[List[Dict[str, Any]]] = None
    attendees: Optional[List[str]] = None
    links: Optional[List[Dict[str, Any]]] = None
    sources: Optional[List[Dict[str, Any]]] = None
