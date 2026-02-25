"""Handler /start i główne menu."""
from telegram import Update
from telegram.ext import ContextTypes

from app.utils.constants import TXT_WELCOME
from app.bot.keyboards import main_menu_keyboard
from app.services.shift_service import get_or_create_driver, get_active_shift
from app.database import AsyncSessionLocal
from app.utils.logger import logger


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Komenda /start - rejestracja kierowcy i wyświetlenie menu."""
    if not update.effective_user:
        return
    user = update.effective_user
    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db,
            telegram_user_id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            username=user.username,
        )
        await db.commit()
    await update.message.reply_text(
        TXT_WELCOME,
        reply_markup=main_menu_keyboard(),
    )
    logger.info("Driver %s started bot", driver.telegram_user_id)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Komenda /help."""
    text = (
        "Dostępne akcje:\n"
        "• **Zmiana** – rozpocznij/zakończ/wstrzymaj zmianę\n"
        "• **Jazda / Przejazd** – zarządzaj przejazdami i rejestruj jazdę\n"
        "• **Załadunek / Rozładunek** – rejestruj załadunek i rozładunek\n"
        "• **Alerty** – lista niepotwierdzonych alertów\n\n"
        "Komendy: /start, /help"
    )
    await update.message.reply_text(text)
