"""Schematy Pydantic dla aktywności."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.utils.enums import ActivityType


class ActivityBase(BaseModel):
    driver_id: int
    shift_id: Optional[int] = None
    trip_id: Optional[int] = None
    activity_type: ActivityType
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None


class ActivityCreate(ActivityBase):
    pass


class ActivityRead(ActivityBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
