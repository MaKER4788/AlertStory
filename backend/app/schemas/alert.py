"""Alert schemas."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AlertBase(BaseModel):
    timestamp: datetime
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None
    source_port: Optional[int] = None
    destination_port: Optional[int] = None
    protocol: Optional[str] = None
    label: Optional[str] = None
    features: Optional[dict[str, Any]] = None


class AlertCreate(AlertBase):
    dataset_id: UUID


class AlertRead(AlertBase):
    id: UUID
    dataset_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
