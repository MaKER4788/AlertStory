"""Incident schemas."""

from datetime import datetime
from typing import Any, List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class IncidentBase(BaseModel):
    title: str
    description: Optional[str] = None
    risk_score: float
    severity: str
    first_seen: datetime
    last_seen: datetime
    status: Optional[str] = "open"
    event_count: Optional[int] = 0


class IncidentCreate(IncidentBase):
    pass


class IncidentRead(IncidentBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IncidentAlertLink(BaseModel):
    alert_id: UUID
    relationship_reason: Optional[str] = None
    correlation_score: Optional[float] = None


class IncidentDetail(IncidentRead):
    alert_links: List[IncidentAlertLink] = []
