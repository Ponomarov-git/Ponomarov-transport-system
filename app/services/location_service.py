"""Serwis lokalizacji - placeholder pod przyszłą integrację GPS/map."""
# Można dodać integrację z zewnętrznym API (np. śledzenie floty)
# lub zapisywanie współrzędnych z wiadomości Telegram (location).


def format_address_for_display(address: str, max_length: int = 50) -> str:
    """Skraca adres do wyświetlenia w bocie."""
    if len(address) <= max_length:
        return address
    return address[: max_length - 3] + "..."


def validate_coordinates(lat: float, lon: float) -> bool:
    """Sprawdza czy współrzędne są w prawidłowym zakresie."""
    return -90 <= lat <= 90 and -180 <= lon <= 180
