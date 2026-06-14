from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class GpioConfiguration(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "gpio_configurations"
    __table_args__ = (UniqueConstraint("device_id", "pin", name="uq_gpio_configurations_device_id_pin"),)

    device_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    component_type_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("component_types.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    pin: Mapped[int] = mapped_column(Integer, nullable=False)
    mode: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    config_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    device = relationship("Device", back_populates="gpio_configurations")
    component_type = relationship("ComponentType", back_populates="gpio_configurations")


class DeviceConfiguration(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "device_configurations"
    __table_args__ = (UniqueConstraint("device_id", "config_version", name="uq_device_configurations_device_id_config_version"),)

    device_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    config_version: Mapped[int] = mapped_column(Integer, nullable=False)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    runtime_config_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_ack_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_ack_status: Mapped[str | None] = mapped_column(String(40), nullable=True)

    device = relationship("Device", back_populates="configuration_versions")


class DeviceShadow(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "device_shadows"
    __table_args__ = (UniqueConstraint("device_id", name="uq_device_shadows_device_id"),)

    device_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    desired_state_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    reported_state_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    delta_state_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    device = relationship("Device", back_populates="shadow")
