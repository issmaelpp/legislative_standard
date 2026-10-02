from __future__ import annotations
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
from typing import Optional, List, Dict, Any
from app.models.mixins import TimestampsMixin
from app.models.enums import AreaClassification

class AreaBase(SQLModel):
    name: str = Field(min_length=1, max_length=500)
    identifier: Optional[str] = Field(default=None, max_length=100)
    classification: Optional[AreaClassification] = None
    parent_id: Optional[str] = Field(default=None, max_length=100)
    geometry: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    sources: List[Dict[str, Any]] = Field(default=[], sa_column=Column(JSON))

class Area(AreaBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    parent_id: Optional[str] = Field(default=None, foreign_key="area.id")

class AreaCreate(AreaBase):
    id: Optional[str] = None

class AreaRead(AreaBase):
    id: str
