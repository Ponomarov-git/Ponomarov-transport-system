"""Stałe aplikacji."""
from app.utils.enums import ActivityType, TripStatus

# Komendy bota
CMD_START = "start"
CMD_SHIFT = "shift"
CMD_DRIVING = "driving"
CMD_LOADING = "loading"
CMD_ALERTS = "alerts"
CMD_HELP = "help"

# Callback data prefixes (dla inline keyboard)
CB_SHIFT_START = "shift_start"
CB_SHIFT_END = "shift_end"
CB_SHIFT_PAUSE = "shift_pause"
CB_SHIFT_RESUME = "shift_resume"
CB_TRIP_START = "trip_start"
CB_TRIP_LOADING = "trip_loading"
CB_TRIP_DRIVING = "trip_driving"
CB_TRIP_UNLOADING = "trip_unloading"
CB_TRIP_END = "trip_end"
CB_ALERT_ACK = "alert_ack"

# Mapowanie statusu przejazdu -> typ aktywności
TRIP_STATUS_TO_ACTIVITY: dict[TripStatus, ActivityType] = {
    TripStatus.LOADING: ActivityType.WORK,
    TripStatus.IN_TRANSIT: ActivityType.DRIVING,
    TripStatus.UNLOADING: ActivityType.WORK,
}

# Teksty
TXT_WELCOME = (
    "Witaj w systemie Transport Bot.\n\n"
    "Użyj menu poniżej, aby:\n"
    "• Rozpocząć/zakończyć zmianę\n"
    "• Rejestrować jazdę i załadunek\n"
    "• Przeglądać alerty"
)
TXT_SHIFT_STARTED = "Zmiana rozpoczęta."
TXT_SHIFT_ENDED = "Zmiana zakończona."
TXT_NO_ACTIVE_SHIFT = "Nie masz aktywnej zmiany. Rozpocznij zmianę."
TXT_ALERT_ACK = "Alert potwierdzony."
