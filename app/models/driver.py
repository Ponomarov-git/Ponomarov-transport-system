"""Model kierowcy."""
from __future__ import annotations

from typing import Optional
from sqlalchemy import String, BigInteger, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.database.base import TimestampMixin


class Driver(Base, TimestampMixin):
    """Kierowca - powiązany z telegram user_id."""

    __tablename__ = "drivers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    last_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    username: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    shifts = relationship("Shift", back_populates="driver", lazy="selectin")
    trips = relationship("Trip", back_populates="driver", lazy="selectin")
    activities = relationship("Activity", back_populates="driver", lazy="selectin")
    alerts = relationship("Alert", back_populates="driver", lazy="selectin")
