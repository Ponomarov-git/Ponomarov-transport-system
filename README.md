# Transport Bot

Bot Telegram dla firmy transportowej: rejestracja zmiany, jazdy, załadunku/rozładunku oraz alerty (limity czasu pracy, ETA, opóźnienia).

## Wymagania

- Python 3.11+
- Token bota z [@BotFather](https://t.me/BotFather)

## Instalacja

```bash
cd transport_bot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Konfiguracja

Utwórz plik `.env` w katalogu głównym projektu:

```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
DATABASE_URL=sqlite:///./transport_bot.db
LOG_LEVEL=INFO
```

Opcjonalnie (reguły czasu pracy, domyślnie AETR):

```env
MAX_SHIFT_DURATION_MINUTES=540
MAX_DRIVING_WITHOUT_BREAK_MINUTES=270
MIN_BREAK_MINUTES=45
MIN_DAILY_REST_MINUTES=660
```

## Uruchomienie

**Bot (polling):**

```bash
# Z katalogu transport_bot
export PYTHONPATH=.
python -m app.main
```

**Albo skrypt (wyłącza proxy z systemu – gdy jest błąd 403):**

```bash
chmod +x run_bot.sh
./run_bot.sh
```

**API (FastAPI):**

```bash
uvicorn app.api.app:app --reload --host 0.0.0.0 --port 8000
```

**Docker:**

```bash
cd docker
docker compose up -d
```

## Struktura projektu

- `app/main.py` – wejście, uruchamia bota
- `app/config.py` – ustawienia z env
- `app/bot/` – handlery, klawiatury, logika bota
- `app/core/` – silniki: zmiana, ETA, alerty, maszyna stanów przejazdu, reguły
- `app/models/` – modele SQLAlchemy (kierowca, pojazd, przejazd, zmiana, aktywność, alert)
- `app/schemas/` – schematy Pydantic (API)
- `app/services/` – logika biznesowa (zmiana, przejazd, alerty, lokalizacja)
- `app/api/` – FastAPI (drivers, trips, activities, alerts)
- `app/database/` – sesja, base, migracje

## Funkcje bota

- **Zmiana** – rozpoczęcie/zakończenie/wstrzymanie zmiany
- **Jazda / Przejazd** – wybór przejazdu, rejestracja: załadunek → jazda → rozładunek → zakończenie
- **Załadunek / Rozładunek** – skrót do rejestracji (przejazd wybierany w menu Jazda)
- **Alerty** – lista niepotwierdzonych alertów (limity czasu, opóźnienia)

Przejazdy można dodawać przez API (`POST /trips`) z `driver_id`, `origin`, `destination`, opcjonalnie `eta_minutes`, `vehicle_id`, `shift_id`.

## API (skrót)

- `GET/POST /drivers` – kierowcy
- `GET/POST/PATCH /trips` – przejazdy (filtr `driver_id`, `status`)
- `GET/POST /activities` – aktywności (jazda/praca/przerwa)
- `GET /alerts`, `POST /alerts/{id}/acknowledge` – alerty

## Gdy bot „nie działa”

1. **403 Forbidden / ProxyError** – system używa proxy. Uruchom: `./run_bot.sh` albo w terminalu:
   ```bash
   unset http_proxy HTTPS_PROXY; PYTHONPATH=. python -m app.main
   ```
2. **Token** – sprawdź w `.env` czy `TELEGRAM_BOT_TOKEN` jest poprawny (z @BotFather).
3. **Sieć** – bot musi mieć dostęp do `api.telegram.org` (np. bez blokady firewall).

## Testy

```bash
pytest tests/ -v
```
