import structlog

from app.events import create_offline_alert
from app.repositories.contracts import DeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


logger = structlog.get_logger("netpulse.service")


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, device: dict) -> dict:
        if self.repository.get_device(device["device_id"] ) is not None:
            raise DeviceAlreadyExistsError(device["device_id"])
        return self.repository.add_device(device)

    def list(
        self,
        status: str | None = None,
        device_type: str | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]:
        return self.repository.list_devices(
            status=status,
            device_type=device_type,
            search=search,
            limit=limit,
            offset=offset,
        )

    def get(self, device_id: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)

        previous_status = device["status"]
        updated = self.repository.update_status(device_id, status)

        if previous_status != status:
            logger.info(
                "device_status_changed",
                device_id=device_id,
                status=status,
            )

        if previous_status == "online" and status == "offline":
            create_offline_alert(self.repository, device_id)

        return updated

    def get_device_summary(self) -> dict:
        devices = self.repository.list_devices()
        device_types = sorted({device["device_type"] for device in devices})
        return {
            "total_devices": len(devices),
            "online_count": sum(device["status"] == "online" for device in devices),
            "offline_count": sum(device["status"] == "offline" for device in devices),
            "device_types": device_types,
        }
