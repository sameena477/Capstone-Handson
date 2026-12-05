from sqlalchemy import func, select, and_, case
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow


class DeviceAnalyticsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_device_analytics(self) -> dict:
        total, online, offline = self.session.execute(
            select(
                func.count(DeviceRow.device_id),
                func.sum(case((DeviceRow.status == "online", 1), else_=0)),
                func.sum(case((DeviceRow.status == "offline", 1), else_=0)),
            )
        ).one()

        grouped_rows = self.session.execute(
            select(
                DeviceRow.device_type,
                func.sum(case((DeviceRow.status == "online", 1), else_=0)).label("online"),
                func.sum(case((DeviceRow.status == "offline", 1), else_=0)).label("offline"),
            )
            .group_by(DeviceRow.device_type)
            .order_by(DeviceRow.device_type)
        ).all()

        counts_by_type = {
            row.device_type: {
                "online": int(row.online or 0),
                "offline": int(row.offline or 0),
            }
            for row in grouped_rows
        }

        total_alerts = int(self.session.scalar(select(func.count(AlertRow.id))) or 0)

        alert_counts = self.session.execute(
            select(
                AlertRow.device_id,
                DeviceRow.name,
                func.count(AlertRow.id).label("alert_count"),
            )
            .join(DeviceRow, and_(AlertRow.device_id == DeviceRow.device_id), isouter=True)
            .group_by(AlertRow.device_id, DeviceRow.name)
            .having(func.count(AlertRow.id) > 1)
            .order_by(func.count(AlertRow.id).desc(), AlertRow.device_id)
        ).all()

        repeated = [
            {"device_id": row.device_id, "name": row.name, "alert_count": int(row.alert_count)}
            for row in alert_counts
        ]

        latest_ids = (
            select(
                AlertRow.device_id,
                func.max(AlertRow.timestamp).label("latest_timestamp"),
            )
            .group_by(AlertRow.device_id)
            .subquery()
        )
        latest_rows = self.session.execute(
            select(AlertRow)
            .join(
                latest_ids,
                and_(
                    AlertRow.device_id == latest_ids.c.device_id,
                    AlertRow.timestamp == latest_ids.c.latest_timestamp,
                ),
            )
            .join(DeviceRow, AlertRow.device_id == DeviceRow.device_id, isouter=True)
            .order_by(AlertRow.timestamp.desc(), AlertRow.device_id)
        ).all()

        latest_alerts = []
        for (alert,) in latest_rows:
            latest_alerts.append({
                "device_id": alert.device_id,
                "message": alert.message,
                "timestamp": alert.timestamp.isoformat(),
            })

        return {
            "devices": {
                "total": int(total or 0),
                "online": int(online or 0),
                "offline": int(offline or 0),
            },
            "counts_by_device_type": counts_by_type,
            "alerts": {
                "total": total_alerts,
                "repeated_device_count": len(repeated),
                "repeated_devices": repeated,
                "latest_alerts": latest_alerts,
            },
        }
