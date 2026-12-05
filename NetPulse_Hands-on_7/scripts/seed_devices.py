import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import select

from app.db.database import Base, SessionLocal, engine
from app.db.models import DeviceRow


SEED_DEVICES = [
    ("Cisco-Core-Router-01", "router", "192.168.60.11", "online"),
    ("Branch-Router-02", "router", "192.168.60.12", "offline"),
    ("Office-Router-03", "router", "192.168.60.13", "online"),
    ("Edge-Router-04", "router", "192.168.60.14", "online"),
    ("Lab-Router-05", "router", "192.168.60.15", "offline"),
    ("Cisco-Edge-Switch-01", "switch", "10.20.60.21", "online"),
    ("Floor-Switch-02", "switch", "10.20.60.22", "online"),
    ("Branch-Switch-03", "switch", "10.20.60.23", "offline"),
    ("Lab-Switch-04", "switch", "10.20.60.24", "online"),
    ("Access-Switch-05", "switch", "10.20.60.25", "online"),
    ("App-Server-01", "server", "172.16.60.31", "online"),
    ("Database-Server-02", "server", "172.16.60.32", "online"),
    ("Backup-Server-03", "server", "172.16.60.33", "offline"),
    ("File-Server-04", "server", "172.16.60.34", "online"),
    ("Monitoring-Server-05", "server", "172.16.60.35", "online"),
]


def device_id_for_name(name: str) -> str:
    return name.upper().replace("-", "-").replace(" ", "-")


def main() -> None:
    Base.metadata.create_all(bind=engine)
    inserted = 0
    skipped = 0

    with SessionLocal() as session:
        for name, device_type, ip_address, status in SEED_DEVICES:
            existing = session.scalar(
                select(DeviceRow).where(
                    (DeviceRow.name == name) | (DeviceRow.ip_address == ip_address)
                )
            )
            if existing is not None:
                skipped += 1
                continue

            session.add(DeviceRow(
                device_id=device_id_for_name(name),
                name=name,
                device_type=device_type,
                ip_address=ip_address,
                status=status,
            ))
            inserted += 1

        session.commit()

    print(f"Inserted: {inserted}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    main()
