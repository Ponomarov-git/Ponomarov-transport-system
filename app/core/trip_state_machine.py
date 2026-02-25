"""Maszyna stanów przejazdu - dozwolone przejścia."""
from app.utils.enums import TripStatus

# Dozwolone przejścia: from -> [to, ...]
TRIP_TRANSITIONS: dict[TripStatus, list[TripStatus]] = {
    TripStatus.PLANNED: [TripStatus.LOADING, TripStatus.CANCELLED],
    TripStatus.LOADING: [TripStatus.IN_TRANSIT, TripStatus.CANCELLED],
    TripStatus.IN_TRANSIT: [TripStatus.UNLOADING],
    TripStatus.UNLOADING: [TripStatus.COMPLETED],
    TripStatus.COMPLETED: [],
    TripStatus.CANCELLED: [],
}


def can_transition(current: TripStatus, next_status: TripStatus) -> bool:
    """Czy dozwolone jest przejście z current na next_status."""
    return next_status in TRIP_TRANSITIONS.get(current, [])


def allowed_next_states(current: TripStatus) -> list[TripStatus]:
    """Lista dozwolonych następnych stanów."""
    return list(TRIP_TRANSITIONS.get(current, []))
