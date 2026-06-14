from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.component import ComponentCategory, ComponentProtocol, ComponentType
from app.models.user import User, UserRole
from app.schemas.component import (
    ComponentCategoryResponse,
    ComponentProtocolResponse,
    ComponentTypeCreateRequest,
    ComponentTypeResponse,
)
from app.services.component_catalog import (
    create_component_type,
    list_component_categories,
    list_component_protocols,
    list_component_types,
)

router = APIRouter(prefix="/components", tags=["components"])


@router.get("", response_model=list[ComponentTypeResponse])
def get_components(db: Session = Depends(get_db)) -> list[ComponentType]:
    return list_component_types(db)


@router.get("/categories", response_model=list[ComponentCategoryResponse])
def get_component_categories(db: Session = Depends(get_db)) -> list[ComponentCategory]:
    return list_component_categories(db)


@router.get("/types", response_model=list[ComponentTypeResponse])
def get_component_types(db: Session = Depends(get_db)) -> list[ComponentType]:
    return list_component_types(db)


@router.get("/protocols", response_model=list[ComponentProtocolResponse])
def get_component_protocols(db: Session = Depends(get_db)) -> list[ComponentProtocol]:
    return list_component_protocols(db)


@router.post("", response_model=ComponentTypeResponse, status_code=status.HTTP_201_CREATED)
def post_component(
    payload: ComponentTypeCreateRequest,
    _: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> ComponentType:
    return create_component_type(db, payload)
