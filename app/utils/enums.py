"""Enumeracje używane w aplikacji."""
from enum import Enum


class ShiftStatus(str, Enum):
    """Status zmiany kierowcy."""
    NOT_STARTED = "not_started"
    ACTIVE = "active"
    PAUSED = "paused"
    ENDED = "ended"


class TripStatus(str, Enum):
    """Status przejazdu."""
    PLANNED = "planned"
    LOADING = "loading"
    IN_TRANSIT = "in_transit"
    UNLOADING = "unloading"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ActivityType(str, Enum):
    """Typ aktywności (czas pracy / jazdy / przerwy)."""
    DRIVING = "driving"
    WORK = "work"       # np. załadunek, rozładunek
    BREAK = "break"
    REST = "rest"       # odpoczynek dobowy


class AlertSeverity(str, Enum):
    """Poziom ważności alertu."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlertType(str, Enum):
    """Typ alertu."""
    SHIFT_LIMIT = "shift_limit"
    DRIVING_LIMIT = "driving_limit"
    BREAK_REQUIRED = "break_required"
    REST_REQUIRED = "rest_required"
    ETA_UPDATE = "eta_update"
    TRIP_DELAY = "trip_delay"
    CUSTOM = "custom"
