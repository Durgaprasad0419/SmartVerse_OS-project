from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class GpioConfigurationCreateRequest(BaseModel):
    pin: int = Field(ge=0, le=39)
    component_key: str = Field(min_length=2, max_length=80)
    mode: str | None = Field(default=None, max_length=40)
    name: str | None = Field(default=None, max_length=120)
    enabled: bool = True
    config_json: dict = Field(default_factory=dict)


class GpioConfigurationUpdateRequest(BaseModel):
    component_key: str | None = Field(default=None, min_length=2, max_length=80)
    mode: str | None = Field(default=None, max_length=40)
    name: str | None = Field(default=None, max_length=120)
    enabled: bool | None = None
    config_json: dict | None = None


class GpioConfigurationResponse(BaseModel):
    id: UUID
    device_id: UUID
    component_type_id: UUID
    pin: int
    mode: str
    name: str | None
    enabled: bool
    config_json: dict
    created_at: datetime
    updated_at: datetime
    component_key: str
    component_name: str


class RuntimeConfigurationResponse(BaseModel):
    device_id: UUID
    config_version: int
    checksum: str
    created_at: datetime
    updated_at: datetime
    runtime_config: dict


class DeviceConfigPutRequest(BaseModel):
    gpio_configs: list[GpioConfigurationCreateRequest]


class PublishConfigResponse(BaseModel):
    device_id: UUID
    config_version: int
    checksum: str
    topic: str
    published: bool
