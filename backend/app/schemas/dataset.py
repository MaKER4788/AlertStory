"""Dataset schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DatasetBase(BaseModel):
    filename: str
    status: Optional[str] = None
    total_records: Optional[int] = None
    valid_records: Optional[int] = None
    invalid_records: Optional[int] = None


class DatasetCreate(DatasetBase):
    pass


class DatasetRead(DatasetBase):
    id: UUID
    file_path: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DatasetStatus(BaseModel):
    dataset_id: UUID
    status: str
    total_records: int
    valid_records: int
    invalid_records: int
