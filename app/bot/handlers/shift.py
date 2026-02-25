"""Handlery zmiany (rozpocznij / zakończ / wstrzymaj / wznów)."""
from telegram import Update
from telegram.ext import ContextTypes

from app.database import AsyncSessionLocal
from app.services.shift_service import (
    get_or_create_driver,
    get_active_shift,
    start_shift,
    end_shift,
    pause_shift,
    resume_shift,
)
from app.bot.keyboards import (
    shift_start_keyboard,
    shift_active_keyboard,
    shift_paused_keyboard,
)
from app.utils.constants import (
    TXT_SHIFT_STARTED,
    TXT_SHIFT_ENDED,
    TXT_NO_ACTIVE_SHIFT,
    CB_SHIFT_START,
    CB_SHIFT_END,
    CB_SHIFT_PAUSE,
    CB_SHIFT_RESUME,
)
from app.utils.enums import ShiftStatus
from app.utils.logger import logger


async def shift_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Odpowiedź na przycisk 'Zmiana' - pokazuje stan i przyciski."""
    if not update.effective_user:
        return
    user = update.effective_user
    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        shift = await get_active_shift(db, driver.id)
        await db.commit()

    if not shift:
        await update.message.reply_text(
            "Nie masz aktywnej zmiany. Kliknij, aby rozpocząć:",
            reply_markup=shift_start_keyboard(),
        )
        return
    if shift.status == ShiftStatus.PAUSED:
        await update.message.reply_text(
            "Zmiana jest wstrzymana. Wznów lub zakończ:",
            reply_markup=shift_paused_keyboard(),
        )
        return
    await update.message.reply_text(
        "Zmiana jest aktywna. Możesz wstrzymać lub zakończyć:",
        reply_markup=shift_active_keyboard(),
    )


async def shift_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Callback z inline przycisków zmiany."""
    query = update.callback_query
    if not query or not query.data or not update.effective_user:
        return
    await query.answer()
    data = query.data
    user = update.effective_user

    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        shift = await get_active_shift(db, driver.id)

        if data == CB_SHIFT_START:
            if shift:
                await query.edit_message_text("Masz już aktywną lub wstrzymaną zmianę.")
                return
            shift = await start_shift(db, driver.id)
            await db.commit()
            await query.edit_message_text(TXT_SHIFT_STARTED, reply_markup=shift_active_keyboard())
            logger.info("Shift started for driver %s", driver.id)

        elif data == CB_SHIFT_END:
            if not shift:
                await query.edit_message_text(TXT_NO_ACTIVE_SHIFT)
                return
            await end_shift(db, shift)
            await db.commit()
            await query.edit_message_text(TXT_SHIFT_ENDED)
            logger.info("Shift ended for driver %s", driver.id)

        elif data == CB_SHIFT_PAUSE:
            if not shift or shift.status != ShiftStatus.ACTIVE:
                await query.edit_message_text(TXT_NO_ACTIVE_SHIFT)
                return
            await pause_shift(db, shift)
            await db.commit()
            await query.edit_message_text(
                "Zmiana wstrzymana.",
                reply_markup=shift_paused_keyboard(),
            )

        elif data == CB_SHIFT_RESUME:
            if not shift or shift.status != ShiftStatus.PAUSED:
                await query.edit_message_text("Brak wstrzymanej zmiany.")
                return
            await resume_shift(db, shift)
            await db.commit()
            await query.edit_message_text(
                TXT_SHIFT_STARTED,
                reply_markup=shift_active_keyboard(),
            )
