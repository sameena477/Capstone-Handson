import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_session
from app.db.models import DeviceRow, AlertRow
from app.logging_config import redact_sensitive_fields
from app.main import app


@pytest.fixture
def test_client(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'tracing.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    Sessions = sessionmaker(bind=engine)

    def override_get_session():
        session = Sessions()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()


def test_supplied_request_id_is_returned(test_client):
    response = test_client.get("/health", headers={"X-Request-ID": "lab-trace-401"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "lab-trace-401"


def test_generated_request_id_is_safe(test_client):
    response = test_client.get("/health")

    request_id = response.headers["X-Request-ID"]
    assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}", request_id)


def test_invalid_request_id_is_replaced(test_client):
    response = test_client.get("/health", headers={"X-Request-ID": "bad id with spaces"})

    assert response.headers["X-Request-ID"] != "bad id with spaces"


def test_missing_device_returns_404(test_client):
    response = test_client.get(
        "/devices/RTR-404",
        headers={"X-Request-ID": "lab-trace-404"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Device not found"}


def test_transition_creates_one_alert(test_client):
    registered = test_client.post("/devices", json={
        "device_id": "RTR-401",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.41",
        "status": "online",
    })
    assert registered.status_code == 201

    first = test_client.patch(
        "/devices/RTR-401/status",
        json={"status": "offline"},
        headers={"X-Request-ID": "lab-trace-401"},
    )
    second = test_client.patch(
        "/devices/RTR-401/status",
        json={"status": "offline"},
        headers={"X-Request-ID": "lab-trace-401"},
    )

    assert first.status_code == 200
    assert second.status_code == 200
    alerts = test_client.get("/alerts").json()
    assert len([alert for alert in alerts if alert["device_id"] == "RTR-401"]) == 1


def test_list_filters_search_pagination_and_limit_validation(test_client):
    devices = [
        ("RTR-60-01", "Cisco-Core-Router-01", "router", "192.168.60.11", "online"),
        ("RTR-60-02", "Branch-Router-02", "router", "192.168.60.12", "offline"),
        ("SW-60-01", "Cisco-Edge-Switch-01", "switch", "10.20.60.21", "online"),
    ]
    for device_id, name, device_type, ip_address, status in devices:
        response = test_client.post("/devices", json={
            "device_id": device_id,
            "name": name,
            "device_type": device_type,
            "ip_address": ip_address,
            "status": status,
        })
        assert response.status_code == 201

    offline = test_client.get("/devices?status=offline").json()
    routers = test_client.get("/devices?device_type=router").json()
    cisco = test_client.get("/devices?search=Cisco").json()
    page = test_client.get("/devices?limit=2&offset=1").json()

    assert len(offline) == 1
    assert len(routers) == 2
    assert len(cisco) == 2
    assert len(page) == 2
    assert test_client.get("/devices?limit=0").status_code == 422
    assert test_client.get("/devices?limit=101").status_code == 422
    assert test_client.get("/devices?offset=-1").status_code == 422


def test_redaction_masks_sensitive_fields():
    event = {
        "event": "login_test",
        "device_id": "RTR-TEST",
        "token": "DEMO-DO-NOT-USE",
        "Authorization": "Bearer DEMO-DO-NOT-USE",
    }

    redacted = redact_sensitive_fields(None, None, event)

    assert redacted["token"] == "***"
    assert redacted["Authorization"] == "***"
    assert redacted["device_id"] == "RTR-TEST"
    assert "DEMO-DO-NOT-USE" not in str(redacted)
