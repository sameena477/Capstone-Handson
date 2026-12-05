from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _device_dict(row: DeviceRow) -> dict:
        return {
            "device_id": row.device_id,
            "name": row.name,
            "device_type": row.device_type,
            "ip_address": row.ip_address,
            "status": row.status,
        }

    @staticmethod
    def _alert_dict(row: AlertRow) -> dict:
        return {
            "device_id": row.device_id,
            "message": row.message,
            "timestamp": row.timestamp,
        }

    def add_device(self, device: dict) -> dict:
        row = DeviceRow(**device)
        self.session.add(row)
        self.session.flush()
        return self._device_dict(row)

    def list_devices(
        self,
        status: str | None = None,
        device_type: str | None = None,
        search: str | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]:
        statement = select(DeviceRow)
        if status:
            statement = statement.where(DeviceRow.status == status)
        if device_type:
            statement = statement.where(DeviceRow.device_type == device_type)
        if search:
            needle = f"%{search}%"
            statement = statement.where(
                DeviceRow.name.ilike(needle)
                | DeviceRow.device_id.ilike(needle)
                | DeviceRow.ip_address.ilike(needle)
            )
        statement = statement.order_by(DeviceRow.device_id)
        if limit is not None:
            statement = statement.limit(limit).offset(offset)
        elif offset:
            statement = statement.limit(50).offset(offset)
        rows = self.session.scalars(statement).all()
        return [self._device_dict(row) for row in rows]

    def get_device(self, device_id: str) -> dict | None:
        row = self.session.get(DeviceRow, device_id)
        return self._device_dict(row) if row is not None else None

    def update_status(self, device_id: str, status: str) -> dict:
        row = self.session.get(DeviceRow, device_id)
        if row is None:
            return None
        row.status = status
        self.session.flush()
        return self._device_dict(row)

    def save_alert(self, alert: dict) -> dict:
        row = AlertRow(**alert)
        self.session.add(row)
        self.session.flush()
        return self._alert_dict(row)

    def list_alerts(self) -> list[dict]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [self._alert_dict(row) for row in rows]
