"""Schematy Pydantic dla przejazdu."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import TripStatus


class TripBase(BaseModel):
    driver_id: int
    vehicle_id: Optional[int] = None
    shift_id: Optional[int] = None
    status: TripStatus = TripStatus.PLANNED
    origin: str
    destination: str
    notes: Optional[str] = None
    eta_minutes: Optional[int] = None


class TripCreate(TripBase):
    pass


class TripUpdate(BaseModel):
    status: Optional[TripStatus] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    notes: Optional[str] = None
    eta_minutes: Optional[int] = None
    loading_started_at: Optional[datetime] = None
    driving_started_at: Optional[datetime] = None
    unloading_started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TripRead(TripBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    loading_started_at: Optional[datetime] = None
    driving_started_at: Optional[datetime] = None
    unloading_started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
