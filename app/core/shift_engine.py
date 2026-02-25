"""Silnik zmiany - obliczenia czasu pracy w ramach zmiany."""
from __future__ import annotations

from datetime import datetime, timezone

from app.core.rules import (
    get_max_shift_minutes,
    get_max_driving_without_break_minutes,
    shift_limit_exceeded,
    driving_limit_exceeded,
)
from app.utils.enums import ActivityType, ShiftStatus


def total_shift_minutes(started_at: datetime | None, ended_at: datetime | None) -> int:
    """Łączny czas zmiany w minutach (od startu do końca lub do teraz)."""
    if not started_at:
        return 0
    end = ended_at or datetime.now(timezone.utc)
    delta = end - started_at
    return max(0, int(delta.total_seconds() / 60))


def total_driving_minutes_in_shift(
    activities: list[dict],
) -> int:
    """Suma minut jazdy w ramach zmiany (z listy aktywności)."""
    return sum(
        a.get("duration_minutes", 0) or 0
        for a in activities
        if a.get("activity_type") == ActivityType.DRIVING
    )


def total_work_minutes_in_shift(activities: list[dict]) -> int:
    """Suma minut pracy (załadunek/rozładunek) w ramach zmiany."""
    return sum(
        a.get("duration_minutes", 0) or 0
        for a in activities
        if a.get("activity_type") == ActivityType.WORK
    )


def total_break_minutes_in_shift(activities: list[dict]) -> int:
    """Suma minut przerw w ramach zmiany."""
    return sum(
        a.get("duration_minutes", 0) or 0
        for a in activities
        if a.get("activity_type") == ActivityType.BREAK
    )


def continuous_driving_minutes(activities: list[dict]) -> int:
    """Minuty ciągłej jazdy (od ostatniej przerwy do teraz)."""
    minutes = 0
    for a in reversed(activities):
        if a.get("activity_type") == ActivityType.BREAK:
            break
        if a.get("activity_type") == ActivityType.DRIVING:
            minutes += a.get("duration_minutes", 0) or 0
        else:
            break
    return minutes


def should_warn_shift_limit(
    started_at: datetime | None,
    ended_at: datetime | None,
) -> tuple[bool, int]:
    """Czy zbliża się / przekroczony limit zmiany. Zwraca (przekroczony, minut_do_limitu)."""
    total = total_shift_minutes(started_at, ended_at)
    limit = get_max_shift_minutes()
    return shift_limit_exceeded(total), limit - total


def should_warn_driving_limit(activities: list[dict]) -> tuple[bool, int]:
    """Czy zbliża się / przekroczony limit jazdy bez przerwy."""
    continuous = continuous_driving_minutes(activities)
    limit = get_max_driving_without_break_minutes()
    return driving_limit_exceeded(continuous), limit - continuous
