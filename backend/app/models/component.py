from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class ComponentCategory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "component_categories"
    __table_args__ = (UniqueConstraint("slug", name="uq_component_categories_slug"),)

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    icon: Mapped[str | None] = mapped_column(String(80), nullable=True)

    component_types = relationship("ComponentType", back_populates="category")


class ComponentProtocol(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "component_protocols"
    __table_args__ = (UniqueConstraint("slug", name="uq_component_protocols_slug"),)

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    component_types = relationship("ComponentType", back_populates="protocol")


class ComponentType(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "component_types"
    __table_args__ = (UniqueConstraint("key", name="uq_component_types_key"),)

    category_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("component_categories.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    protocol_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("component_protocols.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    key: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    direction: Mapped[str] = mapped_column(String(20), nullable=False)
    runtime_driver: Mapped[str] = mapped_column(String(80), nullable=False)
    default_mode: Mapped[str] = mapped_column(String(40), nullable=False)
    config_schema_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    default_config_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    capabilities_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    dashboard_widget: Mapped[str] = mapped_column(String(80), nullable=False)
    compatible_widgets_json: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    dashboard_category: Mapped[str] = mapped_column(String(80), default="general", nullable=False)
    visualization_rules_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    category = relationship("ComponentCategory", back_populates="component_types")
    protocol = relationship("ComponentProtocol", back_populates="component_types")
    templates = relationship("ComponentTemplate", back_populates="component_type", cascade="all, delete-orphan")
    gpio_configurations = relationship("GpioConfiguration", back_populates="component_type")


class ComponentTemplate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "component_templates"

    component_type_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("component_types.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    config_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    component_type = relationship("ComponentType", back_populates="templates")
