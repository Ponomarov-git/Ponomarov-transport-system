"""Handlery alertów."""
from telegram import Update
from telegram.ext import ContextTypes

from app.database import AsyncSessionLocal
from app.services.shift_service import get_or_create_driver
from app.services.alert_service import get_unacknowledged_alerts, acknowledge_alert
from app.utils.constants import CB_ALERT_ACK, TXT_ALERT_ACK
from app.utils.enums import AlertSeverity
from app.utils.logger import logger


def _severity_emoji(severity: AlertSeverity) -> str:
    if severity == AlertSeverity.CRITICAL:
        return "🔴"
    if severity == AlertSeverity.WARNING:
        return "🟠"
    return "🔵"


async def alerts_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Menu 'Alerty' - lista niepotwierdzonych alertów."""
    if not update.effective_user:
        return
    user = update.effective_user
    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        alerts = await get_unacknowledged_alerts(db, driver.id)
        await db.commit()

    if not alerts:
        await update.message.reply_text("Brak niepotwierdzonych alertów.")
        return
    lines = []
    for a in alerts:
        emoji = _severity_emoji(a.severity)
        line = f"{emoji} [{a.id}] {a.title}"
        if a.message:
            line += f"\n   {a.message}"
        lines.append(line)
    text = "Niepotwierdzone alerty:\n\n" + "\n\n".join(lines)
    if len(text) > 4000:
        text = text[:3970] + "\n\n..."
    await update.message.reply_text(text)


async def alert_ack_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Callback potwierdzenia alertu (np. inline przycisk)."""
    query = update.callback_query
    if not query or not query.data or not update.effective_user:
        return
    await query.answer()
    if not query.data.startswith(CB_ALERT_ACK + ":"):
        return
    try:
        alert_id = int(query.data.split(":", 1)[1])
    except (ValueError, IndexError):
        return
    user = update.effective_user
    async with AsyncSessionLocal() as db:
        driver = await get_or_create_driver(
            db, user.id, user.first_name, user.last_name, user.username
        )
        await db.commit()
        ok = await acknowledge_alert(db, alert_id, driver.id)
        await db.commit()
    if ok:
        await query.edit_message_text(TXT_ALERT_ACK)
    else:
        await query.edit_message_text("Alert nie znaleziony lub już potwierdzony.")
