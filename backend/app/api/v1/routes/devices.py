from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.device import Device
from app.models.user import User, UserRole
from app.schemas.device import DeviceCreateRequest, DeviceResponse, DeviceUpdateRequest
from app.services.device_registry import create_device, get_device_for_org, list_devices, update_device

router = APIRouter(tags=["devices"])


@router.get("/projects/{project_id}/devices", response_model=list[DeviceResponse])
def get_project_devices(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Device]:
    return list_devices(db, organization_id=current_user.organization_id, project_id=project_id)


@router.post("/projects/{project_id}/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_project_device(
    project_id: UUID,
    payload: DeviceCreateRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> Device:
    return create_device(db, organization_id=current_user.organization_id, project_id=project_id, payload=payload)


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Device:
    return get_device_for_org(db, device_id=device_id, organization_id=current_user.organization_id)


@router.patch("/devices/{device_id}", response_model=DeviceResponse)
def patch_device(
    device_id: UUID,
    payload: DeviceUpdateRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> Device:
    device = get_device_for_org(db, device_id=device_id, organization_id=current_user.organization_id)
    return update_device(db, device=device, payload=payload)
