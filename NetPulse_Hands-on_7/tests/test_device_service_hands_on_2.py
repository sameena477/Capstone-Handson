import asyncio

import pytest

from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


def make_device(device_id, name, device_type, ip_address, status="online"):
    return {
        "device_id": device_id,
        "name": name,
        "device_type": device_type,
        "ip_address": ip_address,
        "status": status,
    }


def test_empty_device_summary(service):
    assert service.get_device_summary() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_device_summary(service):
    service.register(make_device("RTR-101", "Branch Router", "router", "192.168.10.1"))
    service.register(make_device("SW-102", "Floor Switch", "switch", "192.168.10.2", "offline"))

    assert service.get_device_summary() == {
        "total_devices": 2,
        "online_count": 1,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_device_types_are_sorted_and_unique(service):
    service.register(make_device("RTR-101", "Router One", "router", "192.168.10.1"))
    service.register(make_device("RTR-102", "Router Two", "router", "192.168.10.3"))
    service.register(make_device("SW-102", "Floor Switch", "switch", "192.168.10.2"))

    assert service.get_device_summary()["device_types"] == ["router", "switch"]


def test_duplicate_device_domain_exception(service):
    device = make_device("RTR-101", "Branch Router", "router", "192.168.10.1")
    service.register(device)

    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device)


def test_missing_device_domain_exception(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("RTR-404")


def test_simulated_probe():
    result = asyncio.run(simulate_device_probe("RTR-101"))

    assert result == {
        "device_id": "RTR-101",
        "reachable": True,
        "simulated": True,
    }
