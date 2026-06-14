from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ShadowUpdateRequest(BaseModel):
    desired: dict | None = Field(default=None)
    reported: dict | None = Field(default=None)


class DeviceShadowResponse(BaseModel):
    device_id: UUID
    version: int
    desired: dict
    reported: dict
    delta: dict
    updated_at: datetime


class DashboardSchemaResponse(BaseModel):
    device_id: UUID
    schema: dict
