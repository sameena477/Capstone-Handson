import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def database(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    Sessions = sessionmaker(bind=engine)
    yield Sessions
    engine.dispose()


def make_device(device_id="RTR-101", status="online", device_type="router"):
    return {
        "device_id": device_id,
        "name": "Branch Router",
        "device_type": device_type,
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_create_read_update_and_persist_across_sessions(database):
    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(make_device())
        session.commit()

    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        device = service.get("RTR-101")
        updated = service.update_status("RTR-101", "offline")

        assert device["status"] == "online"
        assert updated["status"] == "offline"
        assert len(service.repository.list_alerts()) == 1
        session.commit()

    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        assert service.get("RTR-101")["status"] == "offline"
        assert len(service.repository.list_alerts()) == 1


def test_summary(database):
    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(make_device())
        service.register(make_device("SW-102", device_type="switch"))
        session.commit()

        assert service.get_device_summary() == {
            "total_devices": 2,
            "online_count": 2,
            "offline_count": 0,
            "device_types": ["router", "switch"],
        }


def test_duplicate_and_missing_errors(database):
    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(make_device())

        with pytest.raises(DeviceAlreadyExistsError):
            service.register(make_device())
        with pytest.raises(DeviceNotFoundError):
            service.get("RTR-404")


def test_repeated_offline_creates_no_second_alert(database):
    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(make_device())
        service.update_status("RTR-101", "offline")
        service.update_status("RTR-101", "offline")

        assert len(service.repository.list_alerts()) == 1


def test_rollback_prevents_status_and_alert(database):
    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(make_device())
        session.commit()

    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.update_status("RTR-101", "offline")
        session.rollback()

    with database() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        assert service.get("RTR-101")["status"] == "online"
        assert service.repository.list_alerts() == []
