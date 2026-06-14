from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.component import ComponentCategory, ComponentProtocol, ComponentType
from app.schemas.component import ComponentTypeCreateRequest


def list_component_types(db: Session) -> list[ComponentType]:
    return list(db.scalars(select(ComponentType).where(ComponentType.enabled.is_(True)).order_by(ComponentType.display_name)))


def list_component_categories(db: Session) -> list[ComponentCategory]:
    return list(db.scalars(select(ComponentCategory).order_by(ComponentCategory.name)))


def list_component_protocols(db: Session) -> list[ComponentProtocol]:
    return list(db.scalars(select(ComponentProtocol).order_by(ComponentProtocol.name)))


def get_component_type_by_key(db: Session, key: str) -> ComponentType | None:
    return db.scalar(select(ComponentType).where(ComponentType.key == key, ComponentType.enabled.is_(True)))


def create_component_type(db: Session, payload: ComponentTypeCreateRequest) -> ComponentType:
    component = ComponentType(**payload.model_dump())
    db.add(component)
    db.commit()
    db.refresh(component)
    return component
