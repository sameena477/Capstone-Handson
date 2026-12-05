from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import DeviceRow


DATABASE_URL = "sqlite:///./netpulse_crud_demo.db"
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(bind=engine)

with Session(engine) as session:
    sample = DeviceRow(
        device_id="DEMO-001",
        name="Demo Device",
        device_type="router",
        ip_address="10.0.0.1",
        status="online",
    )

    session.add(sample)
    session.commit()
    print("Create: added DEMO-001")

    found = session.get(DeviceRow, "DEMO-001")
    print("Read:", found.name if found else None)

    found.status = "offline"
    session.commit()
    print("Update: DEMO-001 status is offline")

    found = session.get(DeviceRow, "DEMO-001")
    session.delete(found)
    session.commit()
    print("Delete: removed DEMO-001")

    remaining = list(session.scalars(select(DeviceRow)))
    print("Remaining devices:", len(remaining))
