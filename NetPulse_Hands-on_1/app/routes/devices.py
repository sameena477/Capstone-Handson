from fastapi import APIRouter, HTTPException, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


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
def register_device(payload: DeviceCreate) -> DeviceResponse:
    try:
        return DeviceResponse.model_validate(service.register(payload.model_dump()))
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail="Device already exists") from exc


@router.get("/devices", response_model=list[DeviceResponse], tags=["Devices"])
def list_devices() -> list[DeviceResponse]:
    return [DeviceResponse.model_validate(device) for device in service.list()]


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
def get_device(device_id: str) -> DeviceResponse:
    try:
        return DeviceResponse.model_validate(service.get(device_id))
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Device not found") from exc


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
def update_status(device_id: str, payload: StatusUpdate) -> DeviceResponse:
    try:
        updated = service.update_status(device_id, payload.status)
        return DeviceResponse.model_validate(updated)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Device not found") from exc


@router.get("/alerts", response_model=list[AlertResponse], tags=["Alerts"])
def list_alerts() -> list[AlertResponse]:
    return [AlertResponse.model_validate(alert) for alert in repository.list_alerts()]
