"""Klawiatury dla przejazdu (jazda / załadunek)."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.utils.constants import (
    CB_TRIP_START,
    CB_TRIP_LOADING,
    CB_TRIP_DRIVING,
    CB_TRIP_UNLOADING,
    CB_TRIP_END,
)


def trip_actions_keyboard(trip_id: int) -> InlineKeyboardMarkup:
    """Akcje dla przejazdu: Załadunek / Jazda / Rozładunek / Zakończ."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📦 Załadunek", callback_data=f"{CB_TRIP_LOADING}:{trip_id}"),
            InlineKeyboardButton("🚛 Jazda", callback_data=f"{CB_TRIP_DRIVING}:{trip_id}"),
        ],
        [
            InlineKeyboardButton("📤 Rozładunek", callback_data=f"{CB_TRIP_UNLOADING}:{trip_id}"),
            InlineKeyboardButton("✅ Zakończ kurs", callback_data=f"{CB_TRIP_END}:{trip_id}"),
        ],
    ])


def trip_select_keyboard(trips: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    """Lista przejazdów do wyboru (id, opis)."""
    buttons = [
        [InlineKeyboardButton(label, callback_data=f"{CB_TRIP_START}:{tid}")]
        for tid, label in trips
    ]
    return InlineKeyboardMarkup(buttons)
