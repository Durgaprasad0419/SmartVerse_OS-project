from uuid import UUID

from pydantic import BaseModel, Field


class RealtimeDeviceEvent(BaseModel):
    device_id: UUID
    event_type: str = Field(pattern=r"^(device_status|telemetry|gpio_state|config_ack|shadow_delta)$")
    payload: dict = Field(default_factory=dict)
