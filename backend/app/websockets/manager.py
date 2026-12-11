from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.connections: dict[str, set[WebSocket]] = {
            "general": set(),
        }

    async def connect(self, websocket: WebSocket, channel: str):
        await websocket.accept()
        self.connections.setdefault(channel, set()).add(websocket)

    def disconnect(self, websocket: WebSocket, channel: str):
        connections = self.connections.get(channel)

        if connections is not None:
            connections.discard(websocket)

    async def broadcast(self, channel: str, message: dict):
        connections = self.connections.get(channel, set()).copy()

        for websocket in connections:
            try:
                await websocket.send_json(message)
            except Exception:
                self.disconnect(websocket, channel)


manager = ConnectionManager()
