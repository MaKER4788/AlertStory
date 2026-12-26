"""Dashboard schemas."""

from typing import List
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from .incident import IncidentRead


class DashboardStats(BaseModel):
    total_alerts: int
    total_incidents: int
    critical_incidents: int
    high_incidents: int
    medium_incidents: int
    low_incidents: int


class IncidentListItem(BaseModel):
    id: UUID
    title: str
    risk_score: float
    severity: str
    status: str
    event_count: int
    first_seen: str
    last_seen: str

    model_config = ConfigDict(from_attributes=True)


class EvidenceItem(BaseModel):
    id: UUID
    evidence_type: str
    description: str
    evidence_data: dict | None = None

    model_config = ConfigDict(from_attributes=True)


class TimelineEvent(BaseModel):
    timestamp: str
    event_description: str
    alert_id: UUID
    evidence: List[EvidenceItem] = []
