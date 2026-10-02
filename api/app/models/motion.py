from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import MotionClassification, MotionRequirement, MotionResult, MotionWorkflowStatus
from app.models.validators import validate_optional_date


class MotionBase(SQLModel):
    organization_id: str = Field(min_length=1, max_length=100)
    legislative_session_id: Optional[str] = Field(default=None, max_length=100)
    creator_id: Optional[str] = Field(default=None, max_length=100)
    text: str = Field(min_length=1, max_length=10000)
    identifier: Optional[str] = Field(default=None, max_length=100)
    classification: Optional[MotionClassification] = None
    date: Optional[str] = None
    requirement: Optional[MotionRequirement] = None
    result: Optional[MotionResult] = None
    workflow_status: Optional[MotionWorkflowStatus] = None
    slug: Optional[str] = Field(default=None, max_length=255)

    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v)


class Motion(MotionBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    organization_id: str = Field(foreign_key="organization.id")
    creator_id: Optional[str] = Field(default=None, foreign_key="person.id")


class MotionCreate(MotionBase):
    id: Optional[str] = None


class MotionRead(MotionBase):
    id: str

class MotionPatch(SQLModel):
    organization_id: Optional[str] = None
    legislative_session_id: Optional[str] = None
    creator_id: Optional[str] = None
    text: Optional[str] = None
    identifier: Optional[str] = None
    classification: Optional[MotionClassification] = None
    date: Optional[str] = None
    requirement: Optional[MotionRequirement] = None
    result: Optional[MotionResult] = None
    workflow_status: Optional[MotionWorkflowStatus] = None
    slug: Optional[str] = Field(default=None, max_length=255)
    sources: Optional[List[Dict[str, Any]]] = None
