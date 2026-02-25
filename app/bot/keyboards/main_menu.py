"""Klawiatura głównego menu."""
from telegram import KeyboardButton, ReplyKeyboardMarkup

from app.utils.constants import CMD_SHIFT, CMD_DRIVING, CMD_LOADING, CMD_ALERTS


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Główne menu (Reply)."""
    keyboard = [
        [KeyboardButton("🔄 Zmiana"), KeyboardButton("🚛 Jazda / Przejazd")],
        [KeyboardButton("📦 Załadunek / Rozładunek"), KeyboardButton("⚠️ Alerty")],
    ]
    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        is_persistent=True,
    )
