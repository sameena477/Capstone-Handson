import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from app.repositories.analytics_repository import DeviceAnalyticsRepository


@pytest.fixture
def session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'analytics.db'}")
    Base.metadata.create_all(bind=engine)
    Sessions = sessionmaker(bind=engine)
    with Sessions() as database:
        yield database
    engine.dispose()


def test_empty_analytics(session):
    analytics = DeviceAnalyticsRepository(session).get_device_analytics()

    assert analytics["devices"] == {"total": 0, "online": 0, "offline": 0}
    assert analytics["alerts"] == {
        "total": 0,
        "repeated_device_count": 0,
        "repeated_devices": [],
        "latest_alerts": [],
    }


def test_grouped_repeated_and_latest_analytics(session):
    session.add_all([
        DeviceRow(device_id="RTR-103", name="Test Router", device_type="router", ip_address="10.0.0.103", status="offline"),
        DeviceRow(device_id="SW-104", name="Test Switch", device_type="switch", ip_address="10.0.0.104", status="online"),
    ])
    now = datetime.now(timezone.utc)
    session.add_all([
        AlertRow(device_id="RTR-103", message="DEMO first", timestamp=now),
        AlertRow(device_id="RTR-103", message="DEMO latest", timestamp=now),
        AlertRow(device_id="SW-104", message="DEMO switch", timestamp=now),
    ])
    session.commit()

    analytics = DeviceAnalyticsRepository(session).get_device_analytics()

    assert analytics["devices"] == {"total": 2, "online": 1, "offline": 1}
    assert analytics["counts_by_device_type"] == {
        "router": {"online": 0, "offline": 1},
        "switch": {"online": 1, "offline": 0},
    }
    assert analytics["alerts"]["total"] == 3
    assert analytics["alerts"]["repeated_device_count"] == 1
    assert analytics["alerts"]["repeated_devices"][0]["device_id"] == "RTR-103"
    assert analytics["alerts"]["repeated_devices"][0]["alert_count"] == 2
