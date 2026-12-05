from copy import deepcopy

from app.repositories.contracts import DeviceRepository


class InMemoryDeviceRepository(DeviceRepository):
    def __init__(self) -> None:
        self.devices: dict[str, dict] = {}
        self.alerts: list[dict] = []

    def add_device(self, device: dict) -> dict:
        device_id = device["device_id"]
        self.devices[device_id] = deepcopy(device)
        return deepcopy(self.devices[device_id])

    def list_devices(
        self,
        status: str | None = None,
        device_type: str | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]:
        devices = list(self.devices.values())
        if status:
            devices = [device for device in devices if device["status"] == status]
        if device_type:
            devices = [device for device in devices if device["device_type"] == device_type]
        if search:
            needle = search.lower()
            devices = [
                device for device in devices
                if needle in str(device["device_id"]).lower()
                or needle in str(device["name"]).lower()
                or needle in str(device["ip_address"]).lower()
            ]
        devices = sorted(devices, key=lambda device: device["device_id"])
        if limit is not None:
            return deepcopy(devices[offset:offset + limit])
        if offset:
            return deepcopy(devices[offset:offset + 50])
        return deepcopy(devices)

    def get_device(self, device_id: str) -> dict | None:
        device = self.devices.get(device_id)
        return deepcopy(device) if device is not None else None

    def update_status(self, device_id: str, status: str) -> dict:
        self.devices[device_id]["status"] = status
        return deepcopy(self.devices[device_id])

    def save_alert(self, alert: dict) -> dict:
        saved = deepcopy(alert)
        self.alerts.append(saved)
        return deepcopy(saved)

    def list_alerts(self) -> list[dict]:
        return deepcopy(self.alerts)
