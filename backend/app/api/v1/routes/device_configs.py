from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.gpio_config import DeviceConfigPutRequest, PublishConfigResponse, RuntimeConfigurationResponse
from app.services.device_config_service import get_current_runtime_config, publish_runtime_config, replace_device_config
from app.services.runtime_config_schema import RUNTIME_CONFIG_JSON_SCHEMA

router = APIRouter(tags=["device-configurations"])


@router.get("/devices/{device_id}/config", response_model=RuntimeConfigurationResponse)
def get_device_config(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RuntimeConfigurationResponse:
    config = get_current_runtime_config(db, device_id, current_user.organization_id)
    return RuntimeConfigurationResponse(
        device_id=config.device_id,
        config_version=config.config_version,
        checksum=config.checksum,
        created_at=config.created_at,
        updated_at=config.updated_at,
        runtime_config=config.runtime_config_json,
    )


@router.put("/devices/{device_id}/config", response_model=RuntimeConfigurationResponse)
def put_device_config(
    device_id: UUID,
    payload: DeviceConfigPutRequest,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> RuntimeConfigurationResponse:
    config = replace_device_config(db, device_id, current_user.organization_id, payload)
    return RuntimeConfigurationResponse(
        device_id=config.device_id,
        config_version=config.config_version,
        checksum=config.checksum,
        created_at=config.created_at,
        updated_at=config.updated_at,
        runtime_config=config.runtime_config_json,
    )


@router.post("/devices/{device_id}/config/publish", response_model=PublishConfigResponse)
def publish_device_config(
    device_id: UUID,
    current_user: User = Depends(require_role(UserRole.ENGINEER)),
    db: Session = Depends(get_db),
) -> PublishConfigResponse:
    config, result = publish_runtime_config(db, device_id, current_user.organization_id)
    return PublishConfigResponse(
        device_id=config.device_id,
        config_version=config.config_version,
        checksum=config.checksum,
        topic=result.topic,
        published=result.published,
    )


@router.get("/device-config-schema")
def get_runtime_config_schema() -> dict:
    return RUNTIME_CONFIG_JSON_SCHEMA
