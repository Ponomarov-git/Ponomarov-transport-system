"""Endpointy API - aktywności."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.models import Activity
from app.schemas import ActivityRead, ActivityCreate

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("/", response_model=list[ActivityRead])
async def list_activities(
    driver_id: Optional[int] = None,
    shift_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db_session),
):
    q = select(Activity)
    if driver_id is not None:
        q = q.where(Activity.driver_id == driver_id)
    if shift_id is not None:
        q = q.where(Activity.shift_id == shift_id)
    q = q.order_by(Activity.started_at.desc())
    result = await db.execute(q)
    return list(result.scalars().all())


@router.post("/", response_model=ActivityRead)
async def create_activity(
    payload: ActivityCreate,
    db: AsyncSession = Depends(get_db_session),
):
    activity = Activity(
        driver_id=payload.driver_id,
        shift_id=payload.shift_id,
        trip_id=payload.trip_id,
        activity_type=payload.activity_type,
        started_at=payload.started_at,
        ended_at=payload.ended_at,
        duration_minutes=payload.duration_minutes,
    )
    db.add(activity)
    await db.flush()
    await db.refresh(activity)
    return activity
