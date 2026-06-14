from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.device import DeviceConnectivityStatus, DeviceStatus


class DeviceCreateRequest(BaseModel):
    device_uid: str = Field(min_length=3, max_length=80)
    serial_number: str = Field(min_length=3, max_length=120)
    name: str | None = Field(default=None, max_length=160)
    board_type: str = Field(default="esp32", max_length=80)
    firmware_version: str | None = Field(default=None, max_length=40)
    hardware_revision: str | None = Field(default=None, max_length=40)
    metadata_json: dict = Field(default_factory=dict)


class DeviceUpdateRequest(BaseModel):
    name: str | None = Field(default=None, max_length=160)
    project_id: UUID | None = None
    status: DeviceStatus | None = None
    metadata_json: dict | None = None


class DeviceResponse(BaseModel):
    id: UUID
    organization_id: UUID | None
    project_id: UUID | None
    device_uid: str
    serial_number: str
    name: str | None
    board_type: str
    firmware_version: str | None
    hardware_revision: str | None
    status: DeviceStatus
    connectivity_status: DeviceConnectivityStatus
    config_version: int
    metadata_json: dict
    last_seen_at: datetime | None

    model_config = {"from_attributes": True}


class DeviceBootstrapRequest(BaseModel):
    device_uid: str = Field(min_length=3, max_length=80)
    serial_number: str = Field(min_length=3, max_length=120)
    board_type: str = Field(default="esp32", max_length=80)
    firmware_version: str | None = Field(default=None, max_length=40)
    hardware_revision: str | None = Field(default=None, max_length=40)


class DeviceBootstrapResponse(BaseModel):
    device_id: UUID
    device_uid: str
    status: DeviceStatus
    claim_token: str
    mqtt_username: str
    mqtt_password: str
    mqtt_client_id: str
    topic_prefix: str


class DeviceClaimRequest(BaseModel):
    device_uid: str = Field(min_length=3, max_length=80)
    claim_token: str = Field(min_length=20, max_length=256)
    project_id: UUID
    name: str = Field(min_length=2, max_length=160)


class DeviceClaimResponse(BaseModel):
    device: DeviceResponse
    topic_prefix: str
