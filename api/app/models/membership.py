from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import MembershipRole
from app.models.validators import validate_optional_date

class MembershipBase(SQLModel):
    label: Optional[str] = Field(default=None, max_length=500)
    role: Optional[MembershipRole] = None
    person_id: str = Field(min_length=1, max_length=100)
    organization_id: str = Field(min_length=1, max_length=100)
    post_id: Optional[str] = Field(default=None, max_length=100)
    on_behalf_of_id: Optional[str] = Field(default=None, max_length=100)
    area_id: Optional[str] = Field(default=None, max_length=100)
    start_date: Optional[str] = None
    end_date: Optional[str] = None

    contact_details: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    links: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("start_date", "end_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v)

class Membership(MembershipBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    person_id: str = Field(foreign_key="person.id")
    organization_id: str = Field(foreign_key="organization.id")
    post_id: Optional[str] = Field(default=None, foreign_key="post.id")
    on_behalf_of_id: Optional[str] = Field(default=None, foreign_key="organization.id")
    area_id: Optional[str] = Field(default=None, foreign_key="area.id")

class MembershipCreate(MembershipBase):
    id: Optional[str] = None

class MembershipRead(MembershipBase):
    id: str
