from fastapi import APIRouter, status

from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    ProbeResponse,
    StatusUpdate,
)
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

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
    return DeviceResponse.model_validate(service.register(payload.model_dump()))


@router.get("/devices/summary", response_model=DeviceSummary, tags=["Devices"])
def get_device_summary() -> DeviceSummary:
    return DeviceSummary.model_validate(service.get_device_summary())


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
    return DeviceResponse.model_validate(service.get(device_id))


@router.get(
    "/devices/{device_id}/probe",
    response_model=ProbeResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
async def probe_device(device_id: str) -> ProbeResponse:
    service.get(device_id)
    result = await simulate_device_probe(device_id)
    return ProbeResponse.model_validate(result)


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
    tags=["Devices"],
)
def update_status(device_id: str, payload: StatusUpdate) -> DeviceResponse:
    updated = service.update_status(device_id, payload.status)
    return DeviceResponse.model_validate(updated)


@router.get("/alerts", response_model=list[AlertResponse], tags=["Alerts"])
def list_alerts() -> list[AlertResponse]:
    return [AlertResponse.model_validate(alert) for alert in repository.list_alerts()]
