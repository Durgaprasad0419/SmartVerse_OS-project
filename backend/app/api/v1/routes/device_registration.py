from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.device import (
    DeviceBootstrapRequest,
    DeviceBootstrapResponse,
    DeviceClaimRequest,
    DeviceClaimResponse,
)
from app.services.mqtt_topics import MqttTopicBuilder
from app.services.provisioning import bootstrap_device, claim_device

router = APIRouter(prefix="/device-registration", tags=["device-registration"])


@router.post("/bootstrap", response_model=DeviceBootstrapResponse, status_code=status.HTTP_201_CREATED)
def bootstrap(payload: DeviceBootstrapRequest, db: Session = Depends(get_db)) -> DeviceBootstrapResponse:
    device, secrets = bootstrap_device(db, payload)
    return DeviceBootstrapResponse(
        device_id=device.id,
        device_uid=device.device_uid,
        status=device.status,
        claim_token=secrets.claim_token,
        mqtt_username=secrets.mqtt_username,
        mqtt_password=secrets.mqtt_password,
        mqtt_client_id=secrets.mqtt_client_id,
        topic_prefix=secrets.topic_prefix,
    )


@router.post("/claim", response_model=DeviceClaimResponse)
def claim(
    payload: DeviceClaimRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> DeviceClaimResponse:
    device = claim_device(db, organization_id=current_user.organization_id, payload=payload)
    topic_prefix = MqttTopicBuilder().base(device.organization_id, device.project_id, device.id)
    return DeviceClaimResponse(device=device, topic_prefix=topic_prefix)
