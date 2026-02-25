"""Model zmiany kierowcy."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.base import TimestampMixin
from app.utils.enums import ShiftStatus


class Shift(Base, TimestampMixin):
    """Zmiana robocza kierowcy."""

    __tablename__ = "shifts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    driver_id: Mapped[int] = mapped_column(ForeignKey("drivers.id"), index=True)
    status: Mapped[ShiftStatus] = mapped_column(
        SQLEnum(ShiftStatus), default=ShiftStatus.NOT_STARTED
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    total_driving_minutes: Mapped[int] = mapped_column(Integer, default=0)
    total_work_minutes: Mapped[int] = mapped_column(Integer, default=0)
    total_break_minutes: Mapped[int] = mapped_column(Integer, default=0)

    driver = relationship("Driver", back_populates="shifts")
    activities = relationship("Activity", back_populates="shift", lazy="selectin")
