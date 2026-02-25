"""Reguły czasu pracy (AETR / tachograf)."""
from app.config import get_settings


def get_max_shift_minutes() -> int:
    """Maks. czas zmiany w minutach (np. 9h)."""
    return get_settings().MAX_SHIFT_DURATION_MINUTES


def get_max_driving_without_break_minutes() -> int:
    """Maks. jazda bez przerwy (np. 4.5h)."""
    return get_settings().MAX_DRIVING_WITHOUT_BREAK_MINUTES


def get_min_break_minutes() -> int:
    """Minimalna przerwa (np. 45 min)."""
    return get_settings().MIN_BREAK_MINUTES


def get_min_daily_rest_minutes() -> int:
    """Minimalny odpoczynek dobowy (np. 11h)."""
    return get_settings().MIN_DAILY_REST_MINUTES


def driving_limit_exceeded(driving_minutes: int) -> bool:
    """Czy przekroczono limit jazdy bez przerwy."""
    return driving_minutes >= get_max_driving_without_break_minutes()


def shift_limit_exceeded(total_shift_minutes: int) -> bool:
    """Czy przekroczono limit czasu zmiany."""
    return total_shift_minutes >= get_max_shift_minutes()
