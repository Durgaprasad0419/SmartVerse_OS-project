from collections import defaultdict
from uuid import UUID

from fastapi import WebSocket


class RealtimeConnectionManager:
    def __init__(self) -> None:
        self._device_connections: dict[UUID, set[WebSocket]] = defaultdict(set)

    async def connect(self, device_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        self._device_connections[device_id].add(websocket)

    def disconnect(self, device_id: UUID, websocket: WebSocket) -> None:
        self._device_connections[device_id].discard(websocket)
        if not self._device_connections[device_id]:
            del self._device_connections[device_id]

    async def broadcast_device_event(self, device_id: UUID, event: dict) -> None:
        stale: list[WebSocket] = []
        for websocket in self._device_connections.get(device_id, set()):
            try:
                await websocket.send_json(event)
            except RuntimeError:
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(device_id, websocket)


realtime_manager = RealtimeConnectionManager()
