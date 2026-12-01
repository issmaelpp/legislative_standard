"""Bloques documentales de órdenes, separados de las mociones y sus resultados."""
from __future__ import annotations

from typing import Any

from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, SQLModel

from app.models.mixins import TimestampsMixin


class SessionOrderItemBase(SQLModel):
    event_id: str = Field(foreign_key="event.id", index=True)
    position: int
    order_kind: str  # session_order, agenda, unclassified
    section: str
    text: str
    committee: str | None = None
    expediente: str | None = None
    despacho: str | None = None
    item_type: str | None = None
    is_fragment: bool = False
    review_status: str
    source: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))


class SessionOrderItem(SessionOrderItemBase, TimestampsMixin, table=True):
    __tablename__ = "session_order_item"
    __table_args__ = (UniqueConstraint("event_id", "position"),)
    id: str = Field(primary_key=True)


class SessionOrderItemRead(SessionOrderItemBase):
    id: str
