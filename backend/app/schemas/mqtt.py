from pydantic import BaseModel, Field


class EmqxAuthRequest(BaseModel):
    username: str
    password: str | None = None
    clientid: str = Field(alias="clientid")


class EmqxAclRequest(BaseModel):
    username: str
    clientid: str
    topic: str
    action: str


class DeviceConfigAckRequest(BaseModel):
    device_uid: str
    config_version: int
    success: bool
    message: str | None = None
