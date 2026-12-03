from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from pydantic import EmailStr, field_validator
from app.models.mixins import TimestampsMixin
from app.models.enums import PersonGender
from app.models.validators import validate_optional_date

class PersonBase(SQLModel):
    name: str = Field(min_length=1, max_length=500)
    family_name: Optional[str] = Field(default=None, max_length=200)
    given_name: Optional[str] = Field(default=None, max_length=200)
    additional_name: Optional[str] = Field(default=None, max_length=200)
    honorific_prefix: Optional[str] = Field(default=None, max_length=50)
    honorific_suffix: Optional[str] = Field(default=None, max_length=50)
    patronymic_name: Optional[str] = Field(default=None, max_length=200)
    sort_name: Optional[str] = Field(default=None, max_length=200)
    email: Optional[EmailStr] = None
    gender: Optional[PersonGender] = None
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    image: Optional[str] = Field(default=None, max_length=2048)
    summary: Optional[str] = Field(default=None, max_length=1000)
    biography: Optional[str] = Field(default=None, max_length=10000)
    national_identity: Optional[str] = Field(default=None, max_length=100)
    pronouns: Optional[str] = Field(default=None, max_length=100)
    slug: Optional[str] = Field(default=None, max_length=255)

    other_names: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    identifiers: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    contact_details: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    links: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    images: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

    @field_validator("birth_date", "death_date")
    @classmethod
    def _check_date(cls, v: str | None) -> str | None:
        return validate_optional_date(v, allow_time=False)

class Person(PersonBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)

class PersonCreate(PersonBase):
    id: Optional[str] = None

class PersonRead(PersonBase):
    id: str

class PersonPatch(SQLModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=500)
    family_name: Optional[str] = Field(default=None, max_length=200)
    given_name: Optional[str] = Field(default=None, max_length=200)
    additional_name: Optional[str] = Field(default=None, max_length=200)
    honorific_prefix: Optional[str] = Field(default=None, max_length=50)
    honorific_suffix: Optional[str] = Field(default=None, max_length=50)
    patronymic_name: Optional[str] = Field(default=None, max_length=200)
    sort_name: Optional[str] = Field(default=None, max_length=200)
    email: Optional[EmailStr] = None
    gender: Optional[PersonGender] = None
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    image: Optional[str] = Field(default=None, max_length=2048)
    summary: Optional[str] = Field(default=None, max_length=1000)
    biography: Optional[str] = Field(default=None, max_length=10000)
    national_identity: Optional[str] = Field(default=None, max_length=100)
    pronouns: Optional[str] = Field(default=None, max_length=100)
    slug: Optional[str] = Field(default=None, max_length=255)
    other_names: Optional[List[Dict[str, Any]]] = None
    identifiers: Optional[List[Dict[str, Any]]] = None
    contact_details: Optional[List[Dict[str, Any]]] = None
    links: Optional[List[Dict[str, Any]]] = None
    images: Optional[List[Dict[str, Any]]] = None
    sources: Optional[List[Dict[str, Any]]] = None
