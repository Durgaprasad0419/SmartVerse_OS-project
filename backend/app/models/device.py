from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin


class DeviceStatus(StrEnum):
    UNREGISTERED = "unregistered"
    FACTORY_READY = "factory_ready"
    CLAIM_PENDING = "claim_pending"
    CLAIMED = "claimed"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DECOMMISSIONED = "decommissioned"


class DeviceConnectivityStatus(StrEnum):
    UNKNOWN = "unknown"
    ONLINE = "online"
    OFFLINE = "offline"


class DeviceCredentialType(StrEnum):
    CLAIM_TOKEN = "claim_token"
    MQTT_PASSWORD = "mqtt_password"
    X509_CERTIFICATE = "x509_certificate"


class DeviceCredentialStatus(StrEnum):
    ACTIVE = "active"
    REVOKED = "revoked"
    EXPIRED = "expired"


class Device(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "devices"
    __table_args__ = (
        UniqueConstraint("device_uid", name="uq_devices_device_uid"),
        UniqueConstraint("serial_number", name="uq_devices_serial_number"),
    )

    organization_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    project_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    device_uid: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    serial_number: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    board_type: Mapped[str] = mapped_column(String(80), default="esp32", nullable=False)
    firmware_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
    hardware_revision: Mapped[str | None] = mapped_column(String(40), nullable=True)
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        default=DeviceStatus.UNREGISTERED,
        nullable=False,
    )
    connectivity_status: Mapped[DeviceConnectivityStatus] = mapped_column(
        Enum(DeviceConnectivityStatus, name="device_connectivity_status"),
        default=DeviceConnectivityStatus.UNKNOWN,
        nullable=False,
    )
    config_version: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    organization = relationship("Organization", back_populates="devices")
    project = relationship("Project", back_populates="devices")
    credentials = relationship("DeviceCredential", back_populates="device", cascade="all, delete-orphan")
    gpio_configurations = relationship("GpioConfiguration", back_populates="device", cascade="all, delete-orphan")
    configuration_versions = relationship("DeviceConfiguration", back_populates="device", cascade="all, delete-orphan")
    shadow = relationship("DeviceShadow", back_populates="device", cascade="all, delete-orphan", uselist=False)


class DeviceCredential(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "device_credentials"
    __table_args__ = (
        UniqueConstraint("device_id", "credential_type", "credential_fingerprint", name="uq_device_credentials_identity"),
    )

    device_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("devices.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    credential_type: Mapped[DeviceCredentialType] = mapped_column(
        Enum(DeviceCredentialType, name="device_credential_type"),
        nullable=False,
    )
    credential_fingerprint: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    secret_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    public_key: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    certificate_pem: Mapped[str | None] = mapped_column(String(4000), nullable=True)
    status: Mapped[DeviceCredentialStatus] = mapped_column(
        Enum(DeviceCredentialStatus, name="device_credential_status"),
        default=DeviceCredentialStatus.ACTIVE,
        nullable=False,
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    device = relationship("Device", back_populates="credentials")
