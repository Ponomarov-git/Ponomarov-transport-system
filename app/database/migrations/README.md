# Migracje bazy danych

Dla projektu można użyć Alembic:

```bash
pip install alembic
alembic init alembic
# W alembic.ini ustaw sqlalchemy.url lub używaj zmiennej env.
# W env.py zaimportuj Base i target_metadata z app.database.base i app.models.
alembic revision --autogenerate -m "Initial"
alembic upgrade head
```

Na razie tabele tworzone są przy starcie przez `init_db()` (patrz `app.database.session`).
