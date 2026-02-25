"""Konfiguracja SQLAlchemy - model bazowy i metadata."""
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime, func


class Base(DeclarativeBase):
    """Bazowa klasa dla wszystkich modeli."""

    pass


class TimestampMixin:
    """Mixin z polami created_at / updated_at."""

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
