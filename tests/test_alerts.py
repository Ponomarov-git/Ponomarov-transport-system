"""Testy silnika alertów."""
from datetime import datetime, timezone, timedelta
import pytest

from app.core.alert_engine import (
    check_shift_alert,
    check_driving_alert,
    check_trip_delay_alert,
)
from app.core.rules import get_max_shift_minutes


def test_check_shift_alert_under_limit():
    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=1)
    alerts = check_shift_alert(start, None)
    assert len(alerts) == 0


def test_check_shift_alert_over_limit():
    now = datetime.now(timezone.utc)
    minutes_over = get_max_shift_minutes() + 60
    start = now - timedelta(minutes=minutes_over)
    alerts = check_shift_alert(start, None)
    assert len(alerts) >= 1
    assert any(a["severity"].value == "critical" for a in alerts)


def test_check_driving_alert_under_limit():
    activities = [{"activity_type": "driving", "duration_minutes": 60}]
    # engine expects activity_type as enum in comparison; our engine uses dict with string from DB
    from app.utils.enums import ActivityType
    activities_enum = [{"activity_type": ActivityType.DRIVING, "duration_minutes": 60}]
    alerts = check_driving_alert(activities_enum)
    assert len(alerts) == 0


def test_check_trip_delay_alert_not_delayed():
    now = datetime.now(timezone.utc)
    start = now - timedelta(minutes=30)
    alerts = check_trip_delay_alert(start, 60, trip_id=1)
    assert len(alerts) == 0


def test_check_trip_delay_alert_delayed():
    now = datetime.now(timezone.utc)
    start = now - timedelta(minutes=120)
    alerts = check_trip_delay_alert(start, 60, trip_id=1)
    assert len(alerts) >= 1
