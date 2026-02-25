"""Model aktywności (jazda / praca / przerwa)."""
from __future__ import annotations

from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.base import TimestampMixin
from app.utils.enums import ActivityType


class Activity(Base, TimestampMixin):
    """Fragment czasu: jazda, praca (załadunek/rozładunek), przerwa."""

    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    driver_id: Mapped[int] = mapped_column(ForeignKey("drivers.id"), index=True)
    shift_id: Mapped[Optional[int]] = mapped_column(ForeignKey("shifts.id"), nullable=True, index=True)
    trip_id: Mapped[Optional[int]] = mapped_column(ForeignKey("trips.id"), nullable=True, index=True)

    activity_type: Mapped[ActivityType] = mapped_column(SQLEnum(ActivityType))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    driver = relationship("Driver", back_populates="activities")
    shift = relationship("Shift", back_populates="activities")
    trip = relationship("Trip", back_populates="activities")
