"""Endpointy API - kierowcy."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.models import Driver
from app.schemas import DriverRead, DriverCreate, DriverUpdate

router = APIRouter(prefix="/drivers", tags=["drivers"])


@router.get("/", response_model=list[DriverRead])
async def list_drivers(db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(select(Driver).order_by(Driver.id))
    return list(result.scalars().all())


@router.get("/{driver_id}", response_model=DriverRead)
async def get_driver(driver_id: int, db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(select(Driver).where(Driver.id == driver_id))
    driver = result.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=404, detail="Kierowca nie znaleziony")
    return driver


@router.post("/", response_model=DriverRead)
async def create_driver(
    payload: DriverCreate,
    db: AsyncSession = Depends(get_db_session),
):
    driver = Driver(
        telegram_user_id=payload.telegram_user_id,
        first_name=payload.first_name,
        last_name=payload.last_name,
        username=payload.username,
        is_active=payload.is_active,
    )
    db.add(driver)
    await db.flush()
    await db.refresh(driver)
    return driver


@router.patch("/{driver_id}", response_model=DriverRead)
async def update_driver(
    driver_id: int,
    payload: DriverUpdate,
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(select(Driver).where(Driver.id == driver_id))
    driver = result.scalar_one_or_none()
    if not driver:
        raise HTTPException(status_code=404, detail="Kierowca nie znaleziony")
    if payload.first_name is not None:
        driver.first_name = payload.first_name
    if payload.last_name is not None:
        driver.last_name = payload.last_name
    if payload.username is not None:
        driver.username = payload.username
    if payload.is_active is not None:
        driver.is_active = payload.is_active
    await db.flush()
    await db.refresh(driver)
    return driver
