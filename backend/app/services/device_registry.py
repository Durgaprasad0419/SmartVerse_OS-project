from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.device import Device, DeviceStatus
from app.models.project import Project
from app.schemas.device import DeviceCreateRequest, DeviceUpdateRequest


def list_devices(db: Session, organization_id: UUID, project_id: UUID | None = None) -> list[Device]:
    statement = select(Device).where(Device.organization_id == organization_id)
    if project_id is not None:
        statement = statement.where(Device.project_id == project_id)
    return list(db.scalars(statement.order_by(Device.created_at.desc())))


def get_device_for_org(db: Session, device_id: UUID, organization_id: UUID) -> Device:
    device = db.scalar(
        select(Device).where(
            Device.id == device_id,
            Device.organization_id == organization_id,
        )
    )
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device


def create_device(db: Session, organization_id: UUID, project_id: UUID, payload: DeviceCreateRequest) -> Device:
    project = db.scalar(select(Project).where(Project.id == project_id, Project.organization_id == organization_id))
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    existing = db.scalar(
        select(Device).where(
            (Device.device_uid == payload.device_uid) | (Device.serial_number == payload.serial_number)
        )
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device UID or serial number already exists")

    device = Device(
        organization_id=organization_id,
        project_id=project_id,
        device_uid=payload.device_uid,
        serial_number=payload.serial_number,
        name=payload.name,
        board_type=payload.board_type,
        firmware_version=payload.firmware_version,
        hardware_revision=payload.hardware_revision,
        metadata_json=payload.metadata_json,
        status=DeviceStatus.CLAIMED,
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


def update_device(db: Session, device: Device, payload: DeviceUpdateRequest) -> Device:
    if payload.project_id is not None:
        project = db.scalar(
            select(Project).where(
                Project.id == payload.project_id,
                Project.organization_id == device.organization_id,
            )
        )
        if project is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
        device.project_id = payload.project_id

    if payload.name is not None:
        device.name = payload.name
    if payload.status is not None:
        device.status = payload.status
    if payload.metadata_json is not None:
        device.metadata_json = payload.metadata_json

    db.add(device)
    db.commit()
    db.refresh(device)
    return device
