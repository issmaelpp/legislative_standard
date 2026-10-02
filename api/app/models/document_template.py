from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import DocumentTemplateType


class DocumentTemplateBase(SQLModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    template_type: DocumentTemplateType
    content: str = Field(min_length=1, max_length=50000)
    is_active: bool = True
    created_by_id: Optional[str] = Field(default=None, max_length=100)


class DocumentTemplate(DocumentTemplateBase, TimestampsMixin, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    created_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class DocumentTemplateCreate(DocumentTemplateBase):
    id: Optional[str] = None


class DocumentTemplateRead(DocumentTemplateBase):
    id: str
    created_at: datetime
    updated_at: datetime


class DocumentTemplatePatch(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    template_type: Optional[DocumentTemplateType] = None
    content: Optional[str] = None
    is_active: Optional[bool] = None


class TemplateRenderRequest(SQLModel):
    citizen_note_id: Optional[str] = None
    motion_id: Optional[str] = None


class TemplateRenderResponse(SQLModel):
    rendered_content: str
    template_name: str
    citizen_note_tracking: Optional[str] = None
    motion_identifier: Optional[str] = None
    unresolved_placeholders: list[str] = []
    source_type: Optional[str] = None
    source_id: Optional[str] = None
