from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
from app.models.mixins import TimestampsMixin
from app.models.enums import CommunicationType, CommunicationStatus


class OfficialCommunicationBase(SQLModel):
    identifier: Optional[str] = Field(default=None, max_length=50)
    comm_type: CommunicationType = CommunicationType.OTHER
    motion_id: Optional[str] = Field(default=None, max_length=100)
    citizen_note_id: Optional[str] = Field(default=None, max_length=100)
    content: str = Field(min_length=1, max_length=50000)
    status: CommunicationStatus = CommunicationStatus.DRAFT
    issued_at: Optional[str] = None
    issued_by_id: Optional[str] = Field(default=None, max_length=100)
    sent_at: Optional[str] = None
    recipient: Optional[str] = Field(default=None, max_length=200)
    received_at: Optional[str] = None
    received_by_name: Optional[str] = Field(default=None, max_length=200)
    receipt_reference: Optional[str] = Field(default=None, max_length=200)
    notes: Optional[str] = Field(default=None, max_length=5000)


class OfficialCommunication(OfficialCommunicationBase, TimestampsMixin, table=True):
    __tablename__ = "official_communication"
    id: Optional[str] = Field(default=None, primary_key=True)
    identifier: Optional[str] = Field(default=None, max_length=50, unique=True)
    motion_id: Optional[str] = Field(default=None, foreign_key="motion.id")
    citizen_note_id: Optional[str] = Field(default=None, foreign_key="citizennote.id")
    issued_by_id: Optional[str] = Field(default=None, foreign_key="user.id")


class OfficialCommunicationCreate(OfficialCommunicationBase):
    id: Optional[str] = None


class OfficialCommunicationRead(OfficialCommunicationBase):
    id: str
    created_at: datetime
    updated_at: datetime


class OfficialCommunicationPatch(SQLModel):
    content: Optional[str] = None
    recipient: Optional[str] = None
    notes: Optional[str] = None
    comm_type: Optional[CommunicationType] = None
