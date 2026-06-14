from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.services.realtime_gateway import realtime_manager
from app.schemas.realtime import RealtimeDeviceEvent

router = APIRouter(tags=["realtime"])


@router.websocket("/ws/devices/{device_id}")
async def device_realtime_socket(websocket: WebSocket, device_id: UUID) -> None:
    await realtime_manager.connect(device_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        realtime_manager.disconnect(device_id, websocket)


@router.post("/realtime/events", status_code=status.HTTP_202_ACCEPTED)
async def publish_realtime_event(event: RealtimeDeviceEvent) -> dict[str, str]:
    await realtime_manager.broadcast_device_event(
        event.device_id,
        {
            "event_type": event.event_type,
            "payload": event.payload,
        },
    )
    return {"status": "accepted"}
