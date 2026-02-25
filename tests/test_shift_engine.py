"""Testy silnika zmiany."""
from datetime import datetime, timezone, timedelta
import pytest

from app.core.shift_engine import (
    total_shift_minutes,
    total_driving_minutes_in_shift,
    continuous_driving_minutes,
    should_warn_shift_limit,
    should_warn_driving_limit,
)
from app.utils.enums import ActivityType


def test_total_shift_minutes():
    now = datetime.now(timezone.utc)
    start = now - timedelta(hours=2)
    assert total_shift_minutes(start, None) >= 119
    assert total_shift_minutes(start, now) >= 119
    assert total_shift_minutes(None, now) == 0


def test_total_driving_minutes_in_shift():
    activities = [
        {"activity_type": ActivityType.DRIVING, "duration_minutes": 120},
        {"activity_type": ActivityType.WORK, "duration_minutes": 30},
        {"activity_type": ActivityType.DRIVING, "duration_minutes": 60},
    ]
    assert total_driving_minutes_in_shift(activities) == 180


def test_continuous_driving_minutes():
    activities = [
        {"activity_type": ActivityType.DRIVING, "duration_minutes": 60},
        {"activity_type": ActivityType.DRIVING, "duration_minutes": 90},
        {"activity_type": ActivityType.BREAK, "duration_minutes": 45},
        {"activity_type": ActivityType.DRIVING, "duration_minutes": 30},
    ]
    assert continuous_driving_minutes(activities) == 30


def test_should_warn_driving_limit():
    # Limit domyślnie 270 min (4.5h)
    under = [{"activity_type": ActivityType.DRIVING, "duration_minutes": 200}]
    over = [{"activity_type": ActivityType.DRIVING, "duration_minutes": 280}]
    exceeded_under, _ = should_warn_driving_limit(under)
    exceeded_over, _ = should_warn_driving_limit(over)
    assert not exceeded_under
    assert exceeded_over
