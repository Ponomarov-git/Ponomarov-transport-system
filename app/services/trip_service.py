"""Serwis przejazdu - CRUD i zmiana statusu."""
from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Trip, Activity
from app.utils.enums import TripStatus, ActivityType
from app.core.trip_state_machine import can_transition


async def get_trip_by_id(db: AsyncSession, trip_id: int) -> Trip | None:
    """Pobiera przejazd po ID."""
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    return result.scalar_one_or_none()


async def get_active_trips_for_driver(
    db: AsyncSession,
    driver_id: int,
) -> list[Trip]:
    """Aktywne przejazdy kierowcy (nie zakończone, nie anulowane)."""
    result = await db.execute(
        select(Trip)
        .where(Trip.driver_id == driver_id)
        .where(
            Trip.status.in_([
                TripStatus.PLANNED,
                TripStatus.LOADING,
                TripStatus.IN_TRANSIT,
                TripStatus.UNLOADING,
            ])
        )
        .order_by(Trip.created_at.desc())
    )
    return list(result.scalars().all())


async def update_trip_status(
    db: AsyncSession,
    trip: Trip,
    new_status: TripStatus,
) -> Trip | None:
    """Aktualizuje status przejazdu z walidacją maszyny stanów."""
    if not can_transition(trip.status, new_status):
        return None
    now = datetime.now(timezone.utc)
    trip.status = new_status
    if new_status == TripStatus.LOADING:
        trip.loading_started_at = now
    elif new_status == TripStatus.IN_TRANSIT:
        trip.driving_started_at = now
    elif new_status == TripStatus.UNLOADING:
        trip.unloading_started_at = now
    elif new_status == TripStatus.COMPLETED:
        trip.completed_at = now
    await db.flush()
    return trip


async def create_activity_for_trip(
    db: AsyncSession,
    driver_id: int,
    shift_id: int | None,
    trip_id: int | None,
    activity_type: ActivityType,
    started_at: datetime | None = None,
    ended_at: datetime | None = None,
    duration_minutes: int | None = None,
) -> Activity:
    """Tworzy wpis aktywności (jazda/praca/przerwa)."""
    started_at = started_at or datetime.now(timezone.utc)
    activity = Activity(
        driver_id=driver_id,
        shift_id=shift_id,
        trip_id=trip_id,
        activity_type=activity_type,
        started_at=started_at,
        ended_at=ended_at,
        duration_minutes=duration_minutes,
    )
    db.add(activity)
    await db.flush()
    return activity
