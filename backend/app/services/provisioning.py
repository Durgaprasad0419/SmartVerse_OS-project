from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.device import (
    Device,
    DeviceCredential,
    DeviceCredentialStatus,
    DeviceCredentialType,
    DeviceStatus,
)
from app.models.project import Project
from app.schemas.device import DeviceBootstrapRequest, DeviceClaimRequest
from app.services.mqtt_topics import MqttTopicBuilder


@dataclass(frozen=True)
class BootstrapSecrets:
    claim_token: str
    mqtt_username: str
    mqtt_password: str
    mqtt_client_id: str
    topic_prefix: str


def _fingerprint(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def bootstrap_device(db: Session, payload: DeviceBootstrapRequest) -> tuple[Device, BootstrapSecrets]:
    device = db.scalar(select(Device).where(Device.device_uid == payload.device_uid))

    if device is None:
        device = Device(
            device_uid=payload.device_uid,
            serial_number=payload.serial_number,
            board_type=payload.board_type,
            firmware_version=payload.firmware_version,
            hardware_revision=payload.hardware_revision,
            status=DeviceStatus.CLAIM_PENDING,
        )
        db.add(device)
        db.flush()
    else:
        device.serial_number = payload.serial_number
        device.board_type = payload.board_type
        device.firmware_version = payload.firmware_version
        device.hardware_revision = payload.hardware_revision
        if device.status == DeviceStatus.UNREGISTERED:
            device.status = DeviceStatus.CLAIM_PENDING

    claim_token = token_urlsafe(32)
    mqtt_password = token_urlsafe(40)
    mqtt_username = f"device:{device.device_uid}"
    mqtt_client_id = f"svos-{device.device_uid}"
    topic_prefix = MqttTopicBuilder().base(
        device.organization_id or "unclaimed",
        device.project_id or "unclaimed",
        device.id,
    )

    claim_credential = DeviceCredential(
        device=device,
        credential_type=DeviceCredentialType.CLAIM_TOKEN,
        credential_fingerprint=_fingerprint(claim_token),
        secret_hash=hash_password(claim_token),
        status=DeviceCredentialStatus.ACTIVE,
        expires_at=datetime.now(UTC) + timedelta(minutes=30),
    )
    mqtt_credential = DeviceCredential(
        device=device,
        credential_type=DeviceCredentialType.MQTT_PASSWORD,
        credential_fingerprint=_fingerprint(mqtt_username),
        secret_hash=hash_password(mqtt_password),
        status=DeviceCredentialStatus.ACTIVE,
    )

    db.add_all([claim_credential, mqtt_credential])
    db.commit()
    db.refresh(device)

    return device, BootstrapSecrets(
        claim_token=claim_token,
        mqtt_username=mqtt_username,
        mqtt_password=mqtt_password,
        mqtt_client_id=mqtt_client_id,
        topic_prefix=topic_prefix,
    )


def claim_device(db: Session, organization_id: UUID, payload: DeviceClaimRequest) -> Device:
    device = db.scalar(select(Device).where(Device.device_uid == payload.device_uid))
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    if device.organization_id is not None and device.organization_id != organization_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device is already claimed")

    project = db.scalar(select(Project).where(Project.id == payload.project_id, Project.organization_id == organization_id))
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    credentials = db.scalars(
        select(DeviceCredential).where(
            DeviceCredential.device_id == device.id,
            DeviceCredential.credential_type == DeviceCredentialType.CLAIM_TOKEN,
            DeviceCredential.status == DeviceCredentialStatus.ACTIVE,
        )
    )
    now = datetime.now(UTC)
    valid_credential = None
    for credential in credentials:
        if credential.expires_at is not None and credential.expires_at < now:
            credential.status = DeviceCredentialStatus.EXPIRED
            continue
        if credential.secret_hash and verify_password(payload.claim_token, credential.secret_hash):
            valid_credential = credential
            break

    if valid_credential is None:
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired claim token")

    valid_credential.status = DeviceCredentialStatus.REVOKED
    device.organization_id = organization_id
    device.project_id = payload.project_id
    device.name = payload.name
    device.status = DeviceStatus.ACTIVE
    device.config_version += 1

    db.add(device)
    db.commit()
    db.refresh(device)
    return device
