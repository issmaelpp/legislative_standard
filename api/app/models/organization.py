from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import OrganizationClassification
from app.models.validators import validate_optional_date

class OrganizationBase(SQLModel):
    name: str = Field(min_length=1, max_length=500)
    classification: Optional[OrganizationClassification] = None
    parent_id: Optional[str] = Field(default=None, max_length=100)
    area_id: Optional[str] = Field(default=None, max_length=100)
    founding_date: Optional[str] = None
    dissolution_date: Optional[str] = None
    image: Optional[str] = Field(default=None, max_length=2048)
    abstract: Optional[str] = Field(default=None, max_length=2000)
    description: Optional[str] = Field(default=None, max_length=10000)
    quorum_threshold: Optional[int] = None
    slug: Optional[str] = Field(default=None, max_length=255)

    other_names: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    identifiers: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    contact_details: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    links: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("founding_date", "dissolution_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v, allow_time=False)

class Organization(OrganizationBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    parent_id: Optional[str] = Field(default=None, foreign_key="organization.id")
    area_id: Optional[str] = Field(default=None, foreign_key="area.id")

class OrganizationCreate(OrganizationBase):
    id: Optional[str] = None

class OrganizationRead(OrganizationBase):
    id: str
