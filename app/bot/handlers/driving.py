"""Handlery jazdy i przejazdu."""
from telegram import Update
from telegram.ext import ContextTypes

from app.database import AsyncSessionLocal
from app.services.shift_service import get_or_create_driver, get_active_shift
from app.services.trip_service import (
    get_active_trips_for_driver,
    update_trip_status,
    create_activity_for_trip,
)
from app.bot.keyboards import trip_actions_keyboard, trip_select_keyboard
from app.utils.constants import CB_TRIP_START, CB_TRIP_LOADING, CB_TRIP_DRIVING, CB_TRIP_UNLOADING, CB_TRIP_END
from app.utils.enums import TripStatus, ActivityType
from app.utils.logger import logger


async def driving_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Menu 'Jazda / Przejazd' - lista aktywnych przejazdów lub brak."""
    if not update.effective_user:
        return
    user = update.effective_user
    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        trips = await get_active_trips_for_driver(db, driver.id)
        await db.commit()

    if not trips:
        await update.message.reply_text(
            "Brak aktywnych przejazdów. Dodaj przejazd przez API lub wybierz opcję załadunku, aby zarejestrować pracę."
        )
        return
    choices = [(t.id, f"{t.origin} → {t.destination} ({t.status.value})") for t in trips]
    await update.message.reply_text(
        "Wybierz przejazd:",
        reply_markup=trip_select_keyboard(choices),
    )


async def trip_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Callback dla akcji przejazdu (załadunek / jazda / rozładunek / koniec)."""
    query = update.callback_query
    if not query or not query.data or not update.effective_user:
        return
    await query.answer()
    parts = query.data.split(":", 1)
    if len(parts) != 2:
        return
    action, trip_id_str = parts[0], parts[1]
    try:
        trip_id = int(trip_id_str)
    except ValueError:
        return
    user = update.effective_user

    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        shift = await get_active_shift(db, driver.id)
        await db.commit()

        from app.services.trip_service import get_trip_by_id
        trip = await get_trip_by_id(db, trip_id)
        if not trip or trip.driver_id != driver.id:
            await query.edit_message_text("Przejazd nie znaleziony.")
            return

        if action == CB_TRIP_LOADING:
            updated = await update_trip_status(db, trip, TripStatus.LOADING)
            if updated:
                await create_activity_for_trip(
                    db, driver.id, shift.id if shift else None, trip.id,
                    ActivityType.WORK,
                )
                await db.commit()
                await query.edit_message_text(
                    f"Załadunek rozpoczęty: {trip.origin} → {trip.destination}",
                    reply_markup=trip_actions_keyboard(trip_id),
                )
            else:
                await query.edit_message_text("Nie można ustawić statusu Załadunek dla tego przejazdu.")

        elif action == CB_TRIP_DRIVING:
            updated = await update_trip_status(db, trip, TripStatus.IN_TRANSIT)
            if updated:
                await create_activity_for_trip(
                    db, driver.id, shift.id if shift else None, trip.id,
                    ActivityType.DRIVING,
                )
                await db.commit()
                await query.edit_message_text(
                    f"Jazda rozpoczęta: {trip.origin} → {trip.destination}",
                    reply_markup=trip_actions_keyboard(trip_id),
                )
            else:
                await query.edit_message_text("Nie można ustawić statusu Jazda.")

        elif action == CB_TRIP_UNLOADING:
            updated = await update_trip_status(db, trip, TripStatus.UNLOADING)
            if updated:
                await create_activity_for_trip(
                    db, driver.id, shift.id if shift else None, trip.id,
                    ActivityType.WORK,
                )
                await db.commit()
                await query.edit_message_text(
                    f"Rozładunek rozpoczęty: {trip.destination}",
                    reply_markup=trip_actions_keyboard(trip_id),
                )
            else:
                await query.edit_message_text("Nie można ustawić statusu Rozładunek.")

        elif action == CB_TRIP_END:
            updated = await update_trip_status(db, trip, TripStatus.COMPLETED)
            if updated:
                await db.commit()
                await query.edit_message_text(f"Kurs zakończony: {trip.origin} → {trip.destination}.")
            else:
                await query.edit_message_text("Nie można zakończyć przejazdu w tym stanie.")

        elif action == CB_TRIP_START:
            await query.edit_message_text(
                f"Przejazd: {trip.origin} → {trip.destination}. Wybierz akcję:",
                reply_markup=trip_actions_keyboard(trip_id),
            )
