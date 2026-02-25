"""Punkt wejścia aplikacji - uruchamia bota."""
import asyncio
import sys

from app.config import get_settings
from app.utils.logger import logger
from app.database import init_db
from app import models  # noqa: F401 – rejestruje tabele w Base.metadata
from app.bot.bot import setup_application


def main() -> None:
    settings = get_settings()
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("Ustaw TELEGRAM_BOT_TOKEN w .env lub zmiennych środowiskowych.")
        sys.exit(1)

    logger.info("Uruchamianie Transport Bot...")
    asyncio.run(init_db())
    # Po asyncio.run() pętla jest zamknięta; w Python 3.9 Application.builder() tworzy
    # asyncio.Queue(), które wywołuje get_event_loop() – musi istnieć bieżąca pętla.
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    application = setup_application()
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
