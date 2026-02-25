"""Endpointy API - alerty."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.api.dependencies import get_db_session
from app.models import Alert
from app.services.alert_service import acknowledge_alert

router = APIRouter(prefix="/alerts", tags=["alerts"])


class AlertRead(BaseModel):
    id: int
    driver_id: int
    alert_type: str
    severity: str
    title: str
    message: Optional[str] = None
    acknowledged: bool
    related_trip_id: Optional[int] = None
    related_shift_id: Optional[int] = None

    class Config:
        from_attributes = True


@router.get("/", response_model=list[AlertRead])
async def list_alerts(
    driver_id: Optional[int] = None,
    acknowledged: Optional[bool] = None,
    db: AsyncSession = Depends(get_db_session),
):
    q = select(Alert)
    if driver_id is not None:
        q = q.where(Alert.driver_id == driver_id)
    if acknowledged is not None:
        q = q.where(Alert.acknowledged == acknowledged)
    q = q.order_by(Alert.created_at.desc())
    result = await db.execute(q)
    return list(result.scalars().all())


@router.post("/{alert_id}/acknowledge")
async def acknowledge(
    alert_id: int,
    driver_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    ok = await acknowledge_alert(db, alert_id, driver_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Alert nie znaleziony lub już potwierdzony")
    return {"status": "ok"}
