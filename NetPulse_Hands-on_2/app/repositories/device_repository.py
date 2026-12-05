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

    def list_devices(self) -> list[dict]:
        return deepcopy(list(self.devices.values()))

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
