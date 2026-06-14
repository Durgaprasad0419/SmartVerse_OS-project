from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.device_config import GpioConfiguration
from app.models.user import User, UserRole
from app.schemas.gpio_config import (
    GpioConfigurationCreateRequest,
    GpioConfigurationResponse,
    GpioConfigurationUpdateRequest,
)
from app.services.device_config_service import create_gpio_config, delete_gpio_config, list_gpio_configs, update_gpio_config

router = APIRouter(tags=["gpio-configurations"])


def _response(row: GpioConfiguration) -> GpioConfigurationResponse:
    return GpioConfigurationResponse(
        id=row.id,
        device_id=row.device_id,
        component_type_id=row.component_type_id,
        pin=row.pin,
        mode=row.mode,
        name=row.name,
        enabled=row.enabled,
        config_json=row.config_json,
        created_at=row.created_at,
        updated_at=row.updated_at,
        component_key=row.component_type.key,
        component_name=row.component_type.display_name,
    )


@router.get("/devices/{device_id}/gpio", response_model=list[GpioConfigurationResponse])
def get_gpio_configurations(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[GpioConfigurationResponse]:
    return [_response(row) for row in list_gpio_configs(db, device_id, current_user.organization_id)]


@router.post("/devices/{device_id}/gpio", response_model=GpioConfigurationResponse, status_code=status.HTTP_201_CREATED)
def post_gpio_configuration(
    device_id: UUID,
    payload: GpioConfigurationCreateRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> GpioConfigurationResponse:
    return _response(create_gpio_config(db, device_id, current_user.organization_id, payload))


@router.patch("/devices/{device_id}/gpio/{pin}", response_model=GpioConfigurationResponse)
def patch_gpio_configuration(
    device_id: UUID,
    pin: int,
    payload: GpioConfigurationUpdateRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> GpioConfigurationResponse:
    return _response(update_gpio_config(db, device_id, pin, current_user.organization_id, payload))


@router.delete("/devices/{device_id}/gpio/{pin}", status_code=status.HTTP_204_NO_CONTENT)
def delete_gpio_configuration(
    device_id: UUID,
    pin: int,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> None:
    delete_gpio_config(db, device_id, pin, current_user.organization_id)
