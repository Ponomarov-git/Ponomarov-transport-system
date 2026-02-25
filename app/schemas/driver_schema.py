"""Schematy Pydantic dla kierowcy."""
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DriverBase(BaseModel):
    telegram_user_id: int
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None
    is_active: bool = True


class DriverCreate(DriverBase):
    pass


class DriverUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None
    is_active: Optional[bool] = None


class DriverRead(DriverBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
