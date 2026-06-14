from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.shadow import DashboardSchemaResponse
from app.services.dashboard_schema import generate_dashboard_schema
from app.services.device_config_service import _device_for_org

router = APIRouter(tags=["dashboards"])


@router.get("/devices/{device_id}/dashboard-schema", response_model=DashboardSchemaResponse)
def get_device_dashboard_schema(
    device_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSchemaResponse:
    _device_for_org(db, device_id, current_user.organization_id)
    return DashboardSchemaResponse(device_id=device_id, schema=generate_dashboard_schema(db, device_id))
