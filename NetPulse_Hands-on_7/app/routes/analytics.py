from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.repositories.analytics_repository import DeviceAnalyticsRepository


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/devices")
def get_device_analytics(session: Session = Depends(get_session, scope="function")):
    return DeviceAnalyticsRepository(session).get_device_analytics()
