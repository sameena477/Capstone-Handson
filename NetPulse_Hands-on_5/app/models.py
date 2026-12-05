from datetime import datetime
from ipaddress import IPv4Address
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DeviceCreate(BaseModel):
    device_id: str = Field(..., json_schema_extra={"example": "RTR-101"})
    name: str = Field(..., json_schema_extra={"example": "Branch Router"})
    device_type: Literal["router", "switch", "server"] = Field(
        ..., json_schema_extra={"example": "router"}
    )
    ip_address: str = Field(..., json_schema_extra={"example": "192.168.10.1"})
    status: Literal["online", "offline"] = Field(
        "online", json_schema_extra={"example": "online"}
    )

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        try:
            IPv4Address(value)
        except ValueError as exc:
            raise ValueError("ip_address must be a valid IPv4 address") from exc
        return value


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: Literal["router", "switch", "server"]
    ip_address: str
    status: Literal["online", "offline"]


class StatusUpdate(BaseModel):
    status: Literal["online", "offline"] = Field(
        ..., json_schema_extra={"example": "offline"}
    )


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]


class ProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool
