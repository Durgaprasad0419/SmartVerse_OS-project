from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.mqtt import DeviceConfigAckRequest, EmqxAclRequest, EmqxAuthRequest
from app.services.device_config_service import record_config_ack
from app.services.realtime_gateway import realtime_manager
from app.services.mqtt_auth import authenticate_device_mqtt, authorize_device_topic

router = APIRouter(prefix="/mqtt", tags=["mqtt"])


@router.post("/auth")
def emqx_auth(payload: EmqxAuthRequest, db: Session = Depends(get_db)) -> dict[str, str | bool]:
    if authenticate_device_mqtt(db, username=payload.username, password=payload.password):
        return {"result": "allow", "is_superuser": False}
    return {"result": "deny"}


@router.post("/acl")
def emqx_acl(payload: EmqxAclRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    if authorize_device_topic(db, username=payload.username, topic=payload.topic, action=payload.action):
        return {"result": "allow"}
    return {"result": "deny"}


@router.post("/config/ack")
async def device_config_ack(payload: DeviceConfigAckRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    config = record_config_ack(db, payload.device_uid, payload.config_version, payload.success)
    if config is not None:
        await realtime_manager.broadcast_device_event(
            config.device_id,
            {
                "event_type": "config_ack",
                "payload": {
                    "config_version": payload.config_version,
                    "success": payload.success,
                    "message": payload.message,
                },
            },
        )
    return {"status": "accepted"}
