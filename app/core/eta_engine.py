"""Silnik ETA - szacowanie czasu przyjazdu."""
from __future__ import annotations

from datetime import datetime, timezone, timedelta


def estimate_arrival(
    started_at: datetime,
    eta_minutes: int,
    now: datetime | None = None,
) -> datetime:
    """Szacowana godzina przyjazdu na podstawie startu i ETA w minutach."""
    now = now or datetime.now(timezone.utc)
    return started_at + timedelta(minutes=eta_minutes)


def remaining_minutes(
    started_at: datetime,
    eta_minutes: int,
    now: datetime | None = None,
) -> int:
    """Pozostałe minuty do przyjazdu (może być ujemne przy opóźnieniu)."""
    arrival = estimate_arrival(started_at, eta_minutes, now)
    now = now or datetime.now(timezone.utc)
    delta = arrival - now
    return int(delta.total_seconds() / 60)


def is_delayed(
    started_at: datetime,
    eta_minutes: int,
    now: datetime | None = None,
    tolerance_minutes: int = 15,
) -> bool:
    """Czy przejazd jest opóźniony (po planowanym przyjeździe + tolerancja)."""
    remaining = remaining_minutes(started_at, eta_minutes, now)
    return remaining < -tolerance_minutes
