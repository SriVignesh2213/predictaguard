"""
PredictaGuard 2.0 — WebSocket route

WS /ws/live → pushes sensor data to all connected frontend clients
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.store import store

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/live")
async def websocket_endpoint(ws: WebSocket):
    """Accept a WebSocket connection and add to the client set."""
    await ws.accept()
    store["ws_clients"].add(ws)
    try:
        while True:
            # Keep connection alive — wait for any incoming message (ping/pong)
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        store["ws_clients"].discard(ws)
