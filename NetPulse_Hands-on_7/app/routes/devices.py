import structlog
from fastapi import APIRouter, Depends, Query, status
from typing import Literal

from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    ProbeResponse,
    StatusUpdate,
)
from app.db.database import get_session
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter()
logger = structlog.get_logger("netpulse.routes")


def get_device_service(session=Depends(get_session, scope="function")) -> DeviceService:
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


@router.get("/health", tags=["System"])
def health() -> dict:
    return {"status": "ok"}


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Device ID already exists"}},
    tags=["Devices"],
)
def register_device(
    payload: DeviceCreate,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    device = payload.model_dump()
    logger.info("device_registration_requested", device_id=device["device_id"])
    registered = service.register(device)
    logger.info("device_registered", device_id=registered["device_id"])
    return DeviceResponse.model_validate(registered)


@router.get("/devices/summary", response_model=DeviceSummary, tags=["Devices"])
def get_device_summary(
    service: DeviceService = Depends(get_device_service),
) -> DeviceSummary:
    return DeviceSummary.model_validate(service.get_device_summary())


@router.get("/devices", response_model=list[DeviceResponse], tags=["Devices"])
def list_devices(
    status_filter: Literal["online", "offline"] | None = Query(None, alias="status"),
    device_type: Literal["router", "switch", "server"] | None = None,
    search: str | None = None,
    limit: int | None = Query(None, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: DeviceService = Depends(get_device_service),
) -> list[DeviceResponse]:
    devices = service.list(
        status=status_filter,
        device_type=device_type,
        search=search,
        limit=limit,
        offset=offset,
    )
    return [DeviceResponse.model_validate(device) for device in devices]


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
def get_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    return DeviceResponse.model_validate(service.get(device_id))


@router.get(
    "/devices/{device_id}/probe",
    response_model=ProbeResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
async def probe_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service),
) -> ProbeResponse:
    service.get(device_id)
    result = await simulate_device_probe(device_id)
    return ProbeResponse.model_validate(result)


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
def update_status(
    device_id: str,
    payload: StatusUpdate,
    service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
    updated = service.update_status(device_id, payload.status)
    return DeviceResponse.model_validate(updated)


@router.get("/alerts", response_model=list[AlertResponse], tags=["Alerts"])
def list_alerts(
    service: DeviceService = Depends(get_device_service),
) -> list[AlertResponse]:
    alerts = service.repository.list_alerts()
    return [AlertResponse.model_validate(alert) for alert in alerts]
