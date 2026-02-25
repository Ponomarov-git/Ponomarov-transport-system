"""Klawiatury dla modułu zmiany."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.utils.constants import (
    CB_SHIFT_START,
    CB_SHIFT_END,
    CB_SHIFT_PAUSE,
    CB_SHIFT_RESUME,
)


def shift_start_keyboard() -> InlineKeyboardMarkup:
    """Przycisk: Rozpocznij zmianę."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("▶️ Rozpocznij zmianę", callback_data=CB_SHIFT_START)],
    ])


def shift_active_keyboard() -> InlineKeyboardMarkup:
    """Przyciski gdy zmiana aktywna: Wstrzymaj / Zakończ."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⏸ Wstrzymaj", callback_data=CB_SHIFT_PAUSE),
            InlineKeyboardButton("⏹ Zakończ zmianę", callback_data=CB_SHIFT_END),
        ],
    ])


def shift_paused_keyboard() -> InlineKeyboardMarkup:
    """Gdy zmiana wstrzymana: Wznów / Zakończ."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("▶️ Wznów", callback_data=CB_SHIFT_RESUME),
            InlineKeyboardButton("⏹ Zakończ zmianę", callback_data=CB_SHIFT_END),
        ],
    ])
