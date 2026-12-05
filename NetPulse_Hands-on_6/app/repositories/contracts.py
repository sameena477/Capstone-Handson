from typing import Protocol


class DeviceRepository(Protocol):
    def add_device(self, device: dict) -> dict: ...

    def list_devices(
        self,
        status: str | None = None,
        device_type: str | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]: ...

    def get_device(self, device_id: str) -> dict | None: ...

    def update_status(self, device_id: str, status: str) -> dict: ...

    def save_alert(self, alert: dict) -> dict: ...

    def list_alerts(self) -> list[dict]: ...
