"""Model alertu."""
from __future__ import annotations

from typing import Optional
from sqlalchemy import String, ForeignKey, Enum as SQLEnum, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.base import TimestampMixin
from app.utils.enums import AlertSeverity, AlertType


class Alert(Base, TimestampMixin):
    """Alert dla kierowcy (limit czasu, ETA, opóźnienie itp.)."""

    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    driver_id: Mapped[int] = mapped_column(ForeignKey("drivers.id"), index=True)
    alert_type: Mapped[AlertType] = mapped_column(SQLEnum(AlertType))
    severity: Mapped[AlertSeverity] = mapped_column(SQLEnum(AlertSeverity))
    title: Mapped[str] = mapped_column(String(256))
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    acknowledged: Mapped[bool] = mapped_column(default=False)
    related_trip_id: Mapped[Optional[int]] = mapped_column(ForeignKey("trips.id"), nullable=True)
    related_shift_id: Mapped[Optional[int]] = mapped_column(ForeignKey("shifts.id"), nullable=True)

    driver = relationship("Driver", back_populates="alerts")
