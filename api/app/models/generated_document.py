from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import SignatureStatus


class GeneratedDocumentBase(SQLModel):
    template_id: str = Field(min_length=1, max_length=100)
    citizen_note_id: Optional[str] = Field(default=None, max_length=100)
    motion_id: Optional[str] = Field(default=None, max_length=100)
    document_identifier: Optional[str] = Field(default=None, max_length=100)
    rendered_text: str = Field(min_length=1, max_length=100000)
    content_hash: Optional[str] = Field(default=None, max_length=64)
    signature_status: SignatureStatus = SignatureStatus.UNSIGNED
    signed_by_id: Optional[str] = Field(default=None, max_length=100)
    signed_at: Optional[str] = None
    countersigned_by_id: Optional[str] = Field(default=None, max_length=100)
    countersigned_at: Optional[str] = None
    rendered_by_id: Optional[str] = Field(default=None, max_length=100)


class GeneratedDocument(GeneratedDocumentBase, TimestampsMixin, table=True):
    __tablename__ = "generated_document"
    id: Optional[str] = Field(default=None, primary_key=True)
    template_id: str = Field(foreign_key="documenttemplate.id")
    citizen_note_id: Optional[str] = Field(default=None, foreign_key="citizennote.id")
    motion_id: Optional[str] = Field(default=None, foreign_key="motion.id")
    signed_by_id: Optional[str] = Field(default=None, foreign_key="user.id")
    countersigned_by_id: Optional[str] = Field(default=None, foreign_key="user.id")
    rendered_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class GeneratedDocumentCreate(GeneratedDocumentBase):
    id: Optional[str] = None


class GeneratedDocumentRead(GeneratedDocumentBase):
    id: str
    created_at: datetime
    updated_at: datetime
