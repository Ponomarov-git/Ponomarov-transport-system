"""Serwis zmiany - CRUD i logika zmiany."""
from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Shift, Driver, Activity
from app.utils.enums import ShiftStatus, ActivityType
from app.core.shift_engine import (
    total_driving_minutes_in_shift,
    total_work_minutes_in_shift,
    total_break_minutes_in_shift,
)


async def get_or_create_driver(
    db: AsyncSession,
    telegram_user_id: int,
    first_name: str | None = None,
    last_name: str | None = None,
    username: str | None = None,
) -> Driver:
    """Pobiera lub tworzy kierowcę po telegram_user_id."""
    result = await db.execute(
        select(Driver).where(Driver.telegram_user_id == telegram_user_id)
    )
    driver = result.scalar_one_or_none()
    if driver:
        if first_name is not None:
            driver.first_name = first_name
        if last_name is not None:
            driver.last_name = last_name
        if username is not None:
            driver.username = username
        await db.flush()
        return driver
    driver = Driver(
        telegram_user_id=telegram_user_id,
        first_name=first_name,
        last_name=last_name,
        username=username,
    )
    db.add(driver)
    await db.flush()
    return driver


async def get_active_shift(db: AsyncSession, driver_id: int) -> Shift | None:
    """Zwraca aktywną zmianę kierowcy (ACTIVE lub PAUSED)."""
    result = await db.execute(
        select(Shift)
        .where(Shift.driver_id == driver_id)
        .where(Shift.status.in_([ShiftStatus.ACTIVE, ShiftStatus.PAUSED]))
        .order_by(Shift.started_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def start_shift(db: AsyncSession, driver_id: int) -> Shift:
    """Rozpoczyna nową zmianę."""
    now = datetime.now(timezone.utc)
    shift = Shift(
        driver_id=driver_id,
        status=ShiftStatus.ACTIVE,
        started_at=now,
    )
    db.add(shift)
    await db.flush()
    return shift


async def end_shift(db: AsyncSession, shift: Shift) -> Shift:
    """Kończy zmianę i przelicza sumy."""
    now = datetime.now(timezone.utc)
    shift.status = ShiftStatus.ENDED
    shift.ended_at = now
    activities = [
        {
            "activity_type": a.activity_type,
            "duration_minutes": a.duration_minutes,
            "started_at": a.started_at,
            "ended_at": a.ended_at,
        }
        for a in shift.activities
    ]
    shift.total_driving_minutes = total_driving_minutes_in_shift(activities)
    shift.total_work_minutes = total_work_minutes_in_shift(activities)
    shift.total_break_minutes = total_break_minutes_in_shift(activities)
    await db.flush()
    return shift


async def pause_shift(db: AsyncSession, shift: Shift) -> Shift:
    """Wstrzymuje zmianę."""
    shift.status = ShiftStatus.PAUSED
    await db.flush()
    return shift


async def resume_shift(db: AsyncSession, shift: Shift) -> Shift:
    """Wznawia zmianę."""
    shift.status = ShiftStatus.ACTIVE
    await db.flush()
    return shift
