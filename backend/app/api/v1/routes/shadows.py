from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.device_config import DeviceShadow
from app.models.user import User
from app.schemas.shadow import DeviceShadowResponse, ShadowUpdateRequest
from app.services.shadow_service import get_or_create_shadow, update_shadow

router = APIRouter(tags=["device-shadows"])


def _response(shadow: DeviceShadow) -> DeviceShadowResponse:
    return DeviceShadowResponse(
        device_id=shadow.device_id,
        version=shadow.version,
        desired=shadow.desired_state_json,
        reported=shadow.reported_state_json,
        delta=shadow.delta_state_json,
        updated_at=shadow.updated_at,
    )


@router.get("/devices/{device_id}/shadow", response_model=DeviceShadowResponse)
def get_device_shadow(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeviceShadowResponse:
    return _response(get_or_create_shadow(db, device_id, current_user.organization_id))


@router.patch("/devices/{device_id}/shadow", response_model=DeviceShadowResponse)
def patch_device_shadow(
    device_id: UUID,
    payload: ShadowUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DeviceShadowResponse:
    return _response(update_shadow(db, device_id, current_user.organization_id, payload.desired, payload.reported))
