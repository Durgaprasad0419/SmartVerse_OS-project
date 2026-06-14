from enum import StrEnum
from uuid import UUID

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class DashboardType(StrEnum):
    HOME = "home"
    AGRICULTURE = "agriculture"
    INDUSTRIAL = "industrial"
    HEALTHCARE = "healthcare"
    CUSTOM = "custom"


class DashboardSource(StrEnum):
    AUTO_GENERATED = "auto_generated"
    TEMPLATE = "template"
    USER_CREATED = "user_created"


class DashboardStatus(StrEnum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class Dashboard(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dashboards"

    organization_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    project_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    device_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        index=True,
        nullable=True,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    dashboard_type: Mapped[DashboardType] = mapped_column(
        Enum(DashboardType, name="dashboard_type"),
        default=DashboardType.CUSTOM,
        nullable=False,
    )
    source: Mapped[DashboardSource] = mapped_column(
        Enum(DashboardSource, name="dashboard_source"),
        default=DashboardSource.USER_CREATED,
        nullable=False,
    )
    status: Mapped[DashboardStatus] = mapped_column(
        Enum(DashboardStatus, name="dashboard_status"),
        default=DashboardStatus.ACTIVE,
        nullable=False,
    )
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    layout_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    pages = relationship("DashboardPage", back_populates="dashboard", cascade="all, delete-orphan", order_by="DashboardPage.position")


class DashboardPage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dashboard_pages"

    dashboard_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("dashboards.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    layout_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    dashboard = relationship("Dashboard", back_populates="pages")
    widgets = relationship("DashboardWidget", back_populates="page", cascade="all, delete-orphan", order_by="DashboardWidget.position")


class DashboardWidget(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dashboard_widgets"

    page_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("dashboard_pages.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    device_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    gpio_configuration_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("gpio_configurations.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    widget_type: Mapped[str] = mapped_column(String(80), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    x: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    y: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    width: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    height: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    data_source_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    visualization_rules_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    page = relationship("DashboardPage", back_populates="widgets")
    settings = relationship("WidgetSetting", back_populates="widget", cascade="all, delete-orphan")


class WidgetSetting(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "widget_settings"

    widget_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("dashboard_widgets.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    key: Mapped[str] = mapped_column(String(120), nullable=False)
    value_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    widget = relationship("DashboardWidget", back_populates="settings")


class DashboardTemplate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "dashboard_templates"

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    dashboard_type: Mapped[DashboardType] = mapped_column(Enum(DashboardType, name="dashboard_type"), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    template_schema_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
