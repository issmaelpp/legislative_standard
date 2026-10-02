from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import SpeechType, SpeechRole
from app.models.validators import validate_optional_date


class SpeechBase(SQLModel):
    text: Optional[str] = Field(default=None, max_length=50000)
    event_id: Optional[str] = Field(default=None, max_length=100)
    speaker_id: Optional[str] = Field(default=None, max_length=100)
    role: Optional[SpeechRole] = None
    attribution_text: Optional[str] = Field(default=None, max_length=500)
    audience_id: Optional[str] = Field(default=None, max_length=100)
    audio: Optional[str] = Field(default=None, max_length=2048)
    video: Optional[str] = Field(default=None, max_length=2048)
    title: Optional[str] = Field(default=None, max_length=500)
    type: Optional[SpeechType] = None
    position: Optional[int] = Field(default=None, ge=0)
    date: Optional[str] = None

    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v)


class Speech(SpeechBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    event_id: Optional[str] = Field(default=None, foreign_key="event.id")
    speaker_id: Optional[str] = Field(default=None, foreign_key="person.id")
    audience_id: Optional[str] = Field(default=None, foreign_key="person.id")


class SpeechCreate(SpeechBase):
    id: Optional[str] = None


class SpeechRead(SpeechBase):
    id: str
