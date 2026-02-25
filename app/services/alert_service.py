"""Serwis alertów - tworzenie i odczytywanie."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert, Shift, Trip
from app.utils.enums import AlertType, AlertSeverity
from app.core.alert_engine import (
    check_shift_alert,
    check_driving_alert,
    check_trip_delay_alert,
)


async def create_alert(
    db: AsyncSession,
    driver_id: int,
    alert_type: AlertType,
    severity: AlertSeverity,
    title: str,
    message: str | None = None,
    related_trip_id: int | None = None,
    related_shift_id: int | None = None,
) -> Alert:
    """Tworzy nowy alert."""
    alert = Alert(
        driver_id=driver_id,
        alert_type=alert_type,
        severity=severity,
        title=title,
        message=message,
        related_trip_id=related_trip_id,
        related_shift_id=related_shift_id,
    )
    db.add(alert)
    await db.flush()
    return alert


async def get_unacknowledged_alerts(
    db: AsyncSession,
    driver_id: int,
    limit: int = 20,
) -> list[Alert]:
    """Niepotwierdzone alerty kierowcy."""
    result = await db.execute(
        select(Alert)
        .where(Alert.driver_id == driver_id)
        .where(Alert.acknowledged == False)
        .order_by(Alert.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


async def acknowledge_alert(db: AsyncSession, alert_id: int, driver_id: int) -> bool:
    """Oznacza alert jako potwierdzony."""
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id).where(Alert.driver_id == driver_id)
    )
    alert = result.scalar_one_or_none()
    if not alert:
        return False
    alert.acknowledged = True
    await db.flush()
    return True


def build_activities_for_engine(shift: Shift) -> list[dict]:
    """Konwertuje aktywności zmiany do formatu dla alert_engine."""
    return [
        {
            "activity_type": a.activity_type,
            "duration_minutes": a.duration_minutes,
            "started_at": getattr(a, "started_at", None),
            "ended_at": getattr(a, "ended_at", None),
        }
        for a in (shift.activities or [])
    ]


async def check_and_create_shift_alerts(
    db: AsyncSession,
    shift: Shift,
) -> list[Alert]:
    """Sprawdza reguły zmiany i tworzy alerty jeśli potrzeba."""
    alerts_data = check_shift_alert(shift.started_at, shift.ended_at)
    created = []
    for data in alerts_data:
        alert = await create_alert(
            db,
            driver_id=shift.driver_id,
            alert_type=data["alert_type"],
            severity=data["severity"],
            title=data["title"],
            message=data.get("message"),
            related_shift_id=shift.id,
        )
        created.append(alert)
    return created


async def check_and_create_driving_alerts(
    db: AsyncSession,
    shift: Shift,
) -> list[Alert]:
    """Sprawdza limit jazdy i tworzy alerty."""
    activities = build_activities_for_engine(shift)
    alerts_data = check_driving_alert(activities)
    created = []
    for data in alerts_data:
        alert = await create_alert(
            db,
            driver_id=shift.driver_id,
            alert_type=data["alert_type"],
            severity=data["severity"],
            title=data["title"],
            message=data.get("message"),
            related_shift_id=shift.id,
        )
        created.append(alert)
    return created


async def check_and_create_trip_delay_alerts(
    db: AsyncSession,
    trip: Trip,
) -> list[Alert]:
    """Sprawdza opóźnienie przejazdu i tworzy alert."""
    alerts_data = check_trip_delay_alert(
        trip.driving_started_at,
        trip.eta_minutes or 0,
        trip.id,
    )
    created = []
    for data in alerts_data:
        alert = await create_alert(
            db,
            driver_id=trip.driver_id,
            alert_type=data["alert_type"],
            severity=data["severity"],
            title=data["title"],
            message=data.get("message"),
            related_trip_id=data.get("related_trip_id"),
        )
        created.append(alert)
    return created
