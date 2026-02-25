"""Endpointy API - przejazdy."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.models import Trip
from app.schemas import TripRead, TripCreate, TripUpdate
from app.services.trip_service import update_trip_status
from app.utils.enums import TripStatus

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("/", response_model=list[TripRead])
async def list_trips(
    driver_id: Optional[int] = None,
    status: Optional[TripStatus] = None,
    db: AsyncSession = Depends(get_db_session),
):
    q = select(Trip)
    if driver_id is not None:
        q = q.where(Trip.driver_id == driver_id)
    if status is not None:
        q = q.where(Trip.status == status)
    q = q.order_by(Trip.created_at.desc())
    result = await db.execute(q)
    return list(result.scalars().all())


@router.get("/{trip_id}", response_model=TripRead)
async def get_trip(
    trip_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Przejazd nie znaleziony")
    return trip


@router.post("/", response_model=TripRead)
async def create_trip(
    payload: TripCreate,
    db: AsyncSession = Depends(get_db_session),
):
    trip = Trip(
        driver_id=payload.driver_id,
        vehicle_id=payload.vehicle_id,
        shift_id=payload.shift_id,
        status=payload.status,
        origin=payload.origin,
        destination=payload.destination,
        notes=payload.notes,
        eta_minutes=payload.eta_minutes,
    )
    db.add(trip)
    await db.flush()
    await db.refresh(trip)
    return trip


@router.patch("/{trip_id}", response_model=TripRead)
async def update_trip(
    trip_id: int,
    payload: TripUpdate,
    db: AsyncSession = Depends(get_db_session),
):
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Przejazd nie znaleziony")
    if payload.status is not None:
        updated = await update_trip_status(db, trip, payload.status)
        if not updated:
            raise HTTPException(status_code=400, detail="Niedozwolona zmiana statusu")
        trip = updated
    if payload.origin is not None:
        trip.origin = payload.origin
    if payload.destination is not None:
        trip.destination = payload.destination
    if payload.notes is not None:
        trip.notes = payload.notes
    if payload.eta_minutes is not None:
        trip.eta_minutes = payload.eta_minutes
    await db.flush()
    await db.refresh(trip)
    return trip
