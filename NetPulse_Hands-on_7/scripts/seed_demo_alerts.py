import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from datetime import datetime, timezone

from sqlalchemy import select

from app.db.database import Base, SessionLocal, engine
from app.db.models import AlertRow, DeviceRow

DEMO_MESSAGES = {
    "RTR-103": "DEMO alert: device reachability degraded",
    "RTR-103-LATEST": "DEMO alert: device connectivity recovered",
}


def main() -> None:
    Base.metadata.create_all(bind=engine)
    inserted = 0
    skipped = 0

    with SessionLocal() as session:
        candidates = [
            row.device_id for row in session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()
        ]
        target = next((device_id for device_id in candidates if "RTR-103" in device_id), None)
        if target is None:
            target = candidates[0] if candidates else None

        if target:
            seed_rows = [
                (target, "DEMO alert: device reachability degraded", datetime.now(timezone.utc)),
                (target, "DEMO alert: device connectivity recovered", datetime.now(timezone.utc)),
            ]
            for device_id, message, timestamp in seed_rows:
                exists = session.scalar(select(AlertRow).where(
                    AlertRow.device_id == device_id,
                    AlertRow.message == message,
                ))
                if exists:
                    skipped += 1
                    continue
                session.add(AlertRow(device_id=device_id, message=message, timestamp=timestamp))
                inserted += 1
        session.commit()

    print(f"Demo alert inserted: {inserted}")
    print(f"Demo alert skipped: {skipped}")


if __name__ == "__main__":
    main()
