"""Inicjalizacja bota Telegram i rejestracja handlerów."""
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from telegram.request import HTTPXRequest

from app.config import get_settings
from app.utils.logger import logger
from app.bot.handlers import start, shift, driving, loading, alerts
from app.utils.constants import CMD_HELP

# Jawnie wyłączamy proxy (nadpisuje HTTP_PROXY/HTTPS_PROXY z systemu)
_request_no_proxy = HTTPXRequest(proxy=None)


def _text_filter_shift(msg: str) -> bool:
    return msg and ("zmiana" in msg.lower() or "shift" in msg.lower())


def _text_filter_driving(msg: str) -> bool:
    return msg and ("jazda" in msg.lower() or "przejazd" in msg.lower() or "driving" in msg.lower())


def _text_filter_loading(msg: str) -> bool:
    return msg and ("załadunek" in msg.lower() or "rozładunek" in msg.lower() or "loading" in msg.lower())


def _text_filter_alerts(msg: str) -> bool:
    return msg and ("alert" in msg.lower())


def setup_application() -> Application:
    """Buduje Application z tokenem i handlerami."""
    settings = get_settings()
    app = (
        Application.builder()
        .token(settings.TELEGRAM_BOT_TOKEN)
        .request(_request_no_proxy)
        .get_updates_request(_request_no_proxy)
        .post_init(_post_init)
        .build()
    )

    # Komendy
    app.add_handler(CommandHandler("start", start.start_command))
    app.add_handler(CommandHandler("help", help_command))

    # Przyciski z głównego menu (tekst wiadomości)
    app.add_handler(
        MessageHandler(
            filters.Regex("^🔄 Zmiana$") | filters.Regex("^Zmiana$"),
            shift.shift_menu,
        )
    )
    app.add_handler(
        MessageHandler(
            filters.Regex("^🚛 Jazda / Przejazd$") | filters.Regex("^Jazda") | filters.Regex("^Przejazd$"),
            driving.driving_menu,
        )
    )
    app.add_handler(
        MessageHandler(
            filters.Regex("^📦 Załadunek / Rozładunek$") | filters.Regex("^Załadunek") | filters.Regex("^Rozładunek$"),
            loading.loading_menu,
        )
    )
    app.add_handler(
        MessageHandler(
            filters.Regex("^⚠️ Alerty$") | filters.Regex("^Alerty$"),
            alerts.alerts_menu,
        )
    )

    # Callback z inline keyboard (zmiana) – callback_data: shift_start, shift_end, ...
    app.add_handler(
        CallbackQueryHandler(
            shift.shift_callback,
            pattern="^(shift_start|shift_end|shift_pause|shift_resume)$",
        )
    )
    # Callback przejazd – trip_loading:1, trip_driving:1, trip_start:1, ...
    app.add_handler(
        CallbackQueryHandler(
            driving.trip_callback,
            pattern="^trip_(start|loading|driving|unloading|end)(:[0-9]+)?$",
        )
    )
    # Callback alert ack
    app.add_handler(
        CallbackQueryHandler(
            alerts.alert_ack_callback,
            pattern="^alert_ack:",
        )
    )

    return app


async def help_command(update: Update, context) -> None:
    await start.help_command(update, context)


async def _post_init(app: Application) -> None:
    """Wywołane po inicjalizacji bota."""
    await app.bot.set_my_commands([
        ("start", "Uruchom bota i pokaż menu"),
        ("help", "Pomoc"),
    ])
    logger.info("Bot started")
