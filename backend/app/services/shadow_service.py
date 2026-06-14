from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.device_config import DeviceShadow
from app.services.mqtt_publisher import MqttPublisher
from app.services.mqtt_topics import MqttTopicBuilder


def _device_for_org(db: Session, device_id: UUID, organization_id: UUID) -> Device:
    device = db.scalar(select(Device).where(Device.id == device_id, Device.organization_id == organization_id))
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device


def get_or_create_shadow(db: Session, device_id: UUID, organization_id: UUID) -> DeviceShadow:
    _device_for_org(db, device_id, organization_id)
    shadow = db.scalar(select(DeviceShadow).where(DeviceShadow.device_id == device_id))
    if shadow is None:
        shadow = DeviceShadow(device_id=device_id, desired_state_json={}, reported_state_json={}, delta_state_json={})
        db.add(shadow)
        db.commit()
        db.refresh(shadow)
    return shadow


def update_shadow(db: Session, device_id: UUID, organization_id: UUID, desired: dict | None, reported: dict | None) -> DeviceShadow:
    device = _device_for_org(db, device_id, organization_id)
    shadow = get_or_create_shadow(db, device_id, organization_id)
    if desired is not None:
        shadow.desired_state_json = desired
    if reported is not None:
        shadow.reported_state_json = reported
    shadow.delta_state_json = generate_delta(shadow.desired_state_json, shadow.reported_state_json)
    shadow.version += 1
    db.add(shadow)
    db.commit()
    db.refresh(shadow)
    if shadow.delta_state_json:
        topic = MqttTopicBuilder().shadow_delta(device.organization_id, device.project_id, device.id)
        try:
            MqttPublisher().publish_json(topic, {"version": shadow.version, "delta": shadow.delta_state_json}, retain=True, qos=1)
        except Exception:
            pass
    return shadow


def generate_delta(desired: dict, reported: dict) -> dict:
    delta: dict = {}
    for key, desired_value in desired.items():
        reported_value = reported.get(key)
        if isinstance(desired_value, dict) and isinstance(reported_value, dict):
            nested_delta = generate_delta(desired_value, reported_value)
            if nested_delta:
                delta[key] = nested_delta
        elif desired_value != reported_value:
            delta[key] = desired_value
    return delta
