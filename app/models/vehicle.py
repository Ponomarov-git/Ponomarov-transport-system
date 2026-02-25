"""Model pojazdu."""
from __future__ import annotations

from typing import Optional
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.base import TimestampMixin


class Vehicle(Base, TimestampMixin):
    """Pojazd przypisany do firmy."""

    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    registration_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    brand: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    capacity_kg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    trips = relationship("Trip", back_populates="vehicle", lazy="selectin")
