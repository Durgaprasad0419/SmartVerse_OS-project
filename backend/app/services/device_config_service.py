import json
from datetime import UTC, datetime
from hashlib import sha256
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload

from app.models.component import ComponentType
from app.models.device import Device
from app.models.device_config import DeviceConfiguration, GpioConfiguration
from app.schemas.gpio_config import DeviceConfigPutRequest, GpioConfigurationCreateRequest, GpioConfigurationUpdateRequest
from app.services.component_catalog import get_component_type_by_key
from app.services.esp32_pin_validator import Esp32PinValidator
from app.services.mqtt_publisher import MqttPublisher, PublishResult
from app.services.mqtt_topics import MqttTopicBuilder


def _device_for_org(db: Session, device_id: UUID, organization_id: UUID) -> Device:
    device = db.scalar(select(Device).where(Device.id == device_id, Device.organization_id == organization_id))
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device


def _component_or_404(db: Session, key: str) -> ComponentType:
    component = get_component_type_by_key(db, key)
    if component is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Component type not found")
    return component


def _validate_pin(component: ComponentType, pin: int) -> None:
    result = Esp32PinValidator.validate(pin=pin, direction=component.direction, protocol_slug=component.protocol.slug)
    if not result.valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "GPIO pin is not compatible with selected component", "errors": result.errors, "warnings": result.warnings},
        )


def list_gpio_configs(db: Session, device_id: UUID, organization_id: UUID) -> list[GpioConfiguration]:
    _device_for_org(db, device_id, organization_id)
    return list(
        db.scalars(
            select(GpioConfiguration)
            .options(joinedload(GpioConfiguration.component_type))
            .where(GpioConfiguration.device_id == device_id)
            .order_by(GpioConfiguration.pin)
        )
    )


def create_gpio_config(db: Session, device_id: UUID, organization_id: UUID, payload: GpioConfigurationCreateRequest) -> GpioConfiguration:
    device = _device_for_org(db, device_id, organization_id)
    component = _component_or_404(db, payload.component_key)
    _validate_pin(component, payload.pin)
    existing = db.scalar(select(GpioConfiguration).where(GpioConfiguration.device_id == device_id, GpioConfiguration.pin == payload.pin))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="GPIO pin is already configured for this device")

    config = dict(component.default_config_json)
    config.update(payload.config_json)
    gpio = GpioConfiguration(
        device_id=device.id,
        component_type_id=component.id,
        pin=payload.pin,
        mode=payload.mode or component.default_mode,
        name=payload.name,
        enabled=payload.enabled,
        config_json=config,
    )
    db.add(gpio)
    device.config_version += 1
    db.commit()
    db.refresh(gpio)
    return gpio


def update_gpio_config(db: Session, device_id: UUID, pin: int, organization_id: UUID, payload: GpioConfigurationUpdateRequest) -> GpioConfiguration:
    device = _device_for_org(db, device_id, organization_id)
    gpio = db.scalar(select(GpioConfiguration).where(GpioConfiguration.device_id == device_id, GpioConfiguration.pin == pin))
    if gpio is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="GPIO configuration not found")

    if payload.component_key is not None:
        component = _component_or_404(db, payload.component_key)
        _validate_pin(component, pin)
        gpio.component_type_id = component.id
        if payload.mode is None:
            gpio.mode = component.default_mode
    if payload.mode is not None:
        gpio.mode = payload.mode
    if payload.name is not None:
        gpio.name = payload.name
    if payload.enabled is not None:
        gpio.enabled = payload.enabled
    if payload.config_json is not None:
        gpio.config_json = payload.config_json

    device.config_version += 1
    db.add(gpio)
    db.commit()
    db.refresh(gpio)
    return gpio


def delete_gpio_config(db: Session, device_id: UUID, pin: int, organization_id: UUID) -> None:
    device = _device_for_org(db, device_id, organization_id)
    result = db.execute(delete(GpioConfiguration).where(GpioConfiguration.device_id == device_id, GpioConfiguration.pin == pin))
    if result.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="GPIO configuration not found")
    device.config_version += 1
    db.commit()


def replace_device_config(db: Session, device_id: UUID, organization_id: UUID, payload: DeviceConfigPutRequest) -> DeviceConfiguration:
    device = _device_for_org(db, device_id, organization_id)
    pins = [item.pin for item in payload.gpio_configs]
    if len(pins) != len(set(pins)):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Duplicate GPIO pins are not allowed")
    db.execute(delete(GpioConfiguration).where(GpioConfiguration.device_id == device_id))
    db.flush()

    for item in payload.gpio_configs:
        component = _component_or_404(db, item.component_key)
        _validate_pin(component, item.pin)
        config = dict(component.default_config_json)
        config.update(item.config_json)
        db.add(
            GpioConfiguration(
                device_id=device.id,
                component_type_id=component.id,
                pin=item.pin,
                mode=item.mode or component.default_mode,
                name=item.name,
                enabled=item.enabled,
                config_json=config,
            )
        )

    device.config_version += 1
    db.commit()
    return build_and_store_runtime_config(db, device)


def build_runtime_config(db: Session, device: Device) -> dict:
    rows = list(
        db.scalars(
            select(GpioConfiguration)
            .options(joinedload(GpioConfiguration.component_type))
            .where(GpioConfiguration.device_id == device.id, GpioConfiguration.enabled.is_(True))
            .order_by(GpioConfiguration.pin)
        )
    )
    now = datetime.now(UTC).isoformat()
    config: dict = {
        "config_version": device.config_version,
        "device_uid": device.device_uid,
        "topic_prefix": MqttTopicBuilder().base(device.organization_id or "unclaimed", device.project_id or "unclaimed", device.id),
        "gpio_configs": [],
        "created_at": now,
        "updated_at": now,
    }
    for row in rows:
        item = {
            "pin": row.pin,
            "component": row.component_type.runtime_driver,
            "mode": row.mode,
            "name": row.name,
            "enabled": row.enabled,
        }
        item.update(row.config_json)
        config["gpio_configs"].append(item)

    config["checksum"] = checksum_config(config)
    return config


def checksum_config(config: dict) -> str:
    payload = dict(config)
    payload.pop("checksum", None)
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(encoded).hexdigest()


def build_and_store_runtime_config(db: Session, device: Device) -> DeviceConfiguration:
    runtime_config = build_runtime_config(db, device)
    existing = db.scalar(
        select(DeviceConfiguration).where(
            DeviceConfiguration.device_id == device.id,
            DeviceConfiguration.config_version == device.config_version,
        )
    )
    if existing is None:
        existing = DeviceConfiguration(device_id=device.id, config_version=device.config_version, checksum=runtime_config["checksum"])
    existing.runtime_config_json = runtime_config
    existing.checksum = runtime_config["checksum"]
    db.add(existing)
    db.commit()
    db.refresh(existing)
    return existing


def get_current_runtime_config(db: Session, device_id: UUID, organization_id: UUID) -> DeviceConfiguration:
    device = _device_for_org(db, device_id, organization_id)
    return build_and_store_runtime_config(db, device)


def publish_runtime_config(db: Session, device_id: UUID, organization_id: UUID, publisher: MqttPublisher | None = None) -> tuple[DeviceConfiguration, PublishResult]:
    device = _device_for_org(db, device_id, organization_id)
    config = build_and_store_runtime_config(db, device)
    topic = MqttTopicBuilder().config_update(device.organization_id, device.project_id, device.id)
    result = (publisher or MqttPublisher()).publish_json(topic, config.runtime_config_json, retain=True, qos=1)
    config.published_at = datetime.now(UTC)
    db.add(config)
    db.commit()
    db.refresh(config)
    return config, result


def record_config_ack(db: Session, device_uid: str, config_version: int, success: bool) -> DeviceConfiguration | None:
    device = db.scalar(select(Device).where(Device.device_uid == device_uid))
    if device is None:
        return None
    config = db.scalar(
        select(DeviceConfiguration).where(
            DeviceConfiguration.device_id == device.id,
            DeviceConfiguration.config_version == config_version,
        )
    )
    if config is None:
        return None
    config.last_ack_at = datetime.now(UTC)
    config.last_ack_status = "success" if success else "failed"
    db.add(config)
    db.commit()
    db.refresh(config)
    return config
