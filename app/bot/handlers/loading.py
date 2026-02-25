"""Handlery załadunku / rozładunku (rejestracja pracy)."""
from telegram import Update
from telegram.ext import ContextTypes

from app.database import AsyncSessionLocal
from app.services.shift_service import get_or_create_driver, get_active_shift
from app.services.trip_service import create_activity_for_trip
from app.utils.enums import ActivityType
from app.utils.logger import logger


async def loading_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Menu 'Załadunek / Rozładunek' - informacja i ewentualna rejestracja."""
    if not update.effective_user:
        return
    await update.message.reply_text(
        "Aby zarejestrować załadunek lub rozładunek, użyj menu **Jazda / Przejazd**, "
        "wybierz przejazd i przyciski „Załadunek” / „Rozładunek”.\n\n"
        "Jeśli nie masz jeszcze przejazdu, przejazdy można dodać przez API (endpoint POST /trips)."
    )
