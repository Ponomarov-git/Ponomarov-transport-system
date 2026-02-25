"""Aplikacja FastAPI - uruchom: uvicorn app.api.app:app --reload."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import drivers, trips, activities, alerts
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Transport Bot API",
    lifespan=lifespan,
    docs_url="/docs",   # Swagger UI – http://localhost:8000/docs
    redoc_url="/redoc", # ReDoc – http://localhost:8000/redoc
    openapi_url="/openapi.json",
)
app.include_router(drivers.router)
app.include_router(trips.router)
app.include_router(activities.router)
app.include_router(alerts.router)


@app.get("/health")
def health():
    return {"status": "ok"}
