FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Uruchom z katalogu nadrzędnego (transport_bot), żeby app był w PYTHONPATH
ENV PYTHONPATH=/app

# Domyślnie uruchamiamy bota; do API: CMD ["uvicorn", "app.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["python", "-m", "app.main"]
