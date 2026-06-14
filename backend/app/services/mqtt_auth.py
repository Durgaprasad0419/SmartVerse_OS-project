from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.device import Device, DeviceCredential, DeviceCredentialStatus, DeviceCredentialType
from app.services.mqtt_topics import MqttTopicBuilder


def authenticate_device_mqtt(db: Session, username: str, password: str | None) -> bool:
    if password is None or not username.startswith("device:"):
        return False

    credentials = db.scalars(
        select(DeviceCredential)
        .join(Device)
        .where(
            DeviceCredential.credential_type == DeviceCredentialType.MQTT_PASSWORD,
            DeviceCredential.status == DeviceCredentialStatus.ACTIVE,
            Device.device_uid == username.removeprefix("device:"),
        )
    )
    for item in credentials:
        if item.secret_hash and verify_password(password, item.secret_hash):
            item.last_used_at = datetime.now(UTC)
            db.add(item)
            db.commit()
            return True
    return False


def authorize_device_topic(db: Session, username: str, topic: str, action: str) -> bool:
    if not username.startswith("device:"):
        return False

    device_uid = username.removeprefix("device:")
    device = db.scalar(select(Device).where(Device.device_uid == device_uid))
    if device is None:
        return False

    builder = MqttTopicBuilder()
    org_part = device.organization_id or "unclaimed"
    project_part = device.project_id or "unclaimed"
    base = builder.base(org_part, project_part, device.id)

    allowed_publish_suffixes = (
        "/telemetry/",
        "/lifecycle/",
        "/gpio/",
        "/ota/",
        "/shadow/",
        "/config/get",
        "/config/ack",
        "/config/error",
    )
    allowed_subscribe_suffixes = (
        "/config/",
        "/gpio/",
        "/actuator/",
        "/ota/",
        "/shadow/",
    )

    if not topic.startswith(base):
        return False

    suffix = topic.removeprefix(base)
    normalized_action = action.lower()
    if normalized_action in {"publish", "pub"}:
        return any(suffix.startswith(item) for item in allowed_publish_suffixes)
    if normalized_action in {"subscribe", "sub"}:
        return any(suffix.startswith(item) for item in allowed_subscribe_suffixes)
    return False
