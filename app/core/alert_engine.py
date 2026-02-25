"""Silnik alertów - decyzje kiedy tworzyć alerty."""
from __future__ import annotations

from app.core.shift_engine import (
    should_warn_shift_limit,
    should_warn_driving_limit,
    total_shift_minutes,
    continuous_driving_minutes,
)
from app.core.eta_engine import is_delayed, remaining_minutes
from app.utils.enums import AlertType, AlertSeverity


def check_shift_alert(
    started_at,
    ended_at,
) -> list[dict]:
    """Sprawdza czy należy wygenerować alerty związane ze zmianą."""
    alerts = []
    exceeded, minutes_left = should_warn_shift_limit(started_at, ended_at)
    if exceeded:
        alerts.append({
            "alert_type": AlertType.SHIFT_LIMIT,
            "severity": AlertSeverity.CRITICAL,
            "title": "Przekroczony limit czasu zmiany",
            "message": f"Zmiana trwa dłużej niż dozwolone {total_shift_minutes(started_at, ended_at)} min. Zakończ zmianę.",
        })
    elif minutes_left <= 30 and minutes_left > 0:
        alerts.append({
            "alert_type": AlertType.SHIFT_LIMIT,
            "severity": AlertSeverity.WARNING,
            "title": "Zbliża się limit zmiany",
            "message": f"Pozostało ok. {minutes_left} min do limitu czasu zmiany.",
        })
    return alerts


def check_driving_alert(activities: list[dict]) -> list[dict]:
    """Sprawdza czy należy wygenerować alert o jeździe bez przerwy."""
    alerts = []
    exceeded, minutes_left = should_warn_driving_limit(activities)
    if exceeded:
        alerts.append({
            "alert_type": AlertType.DRIVING_LIMIT,
            "severity": AlertSeverity.CRITICAL,
            "title": "Wymagana przerwa",
            "message": "Przekroczono limit ciągłej jazdy. Zrób obowiązkową przerwę (min. 45 min).",
        })
    elif minutes_left <= 30 and minutes_left > 0:
        alerts.append({
            "alert_type": AlertType.BREAK_REQUIRED,
            "severity": AlertSeverity.WARNING,
            "title": "Zbliża się limit jazdy",
            "message": f"Za ok. {minutes_left} min będziesz musiał zrobić przerwę.",
        })
    return alerts


def check_trip_delay_alert(
    driving_started_at,
    eta_minutes: int,
    trip_id: int,
) -> list[dict]:
    """Sprawdza czy przejazd jest opóźniony."""
    alerts = []
    if not driving_started_at or eta_minutes is None:
        return alerts
    if is_delayed(driving_started_at, eta_minutes):
        rem = remaining_minutes(driving_started_at, eta_minutes)
        alerts.append({
            "alert_type": AlertType.TRIP_DELAY,
            "severity": AlertSeverity.WARNING,
            "title": "Opóźnienie przejazdu",
            "message": f"Przejazd opóźniony o ok. {-rem} min względem planu.",
            "related_trip_id": trip_id,
        })
    return alerts
