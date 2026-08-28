"""
Antigravity WebSocket Progress — Real-time progress and resource monitoring.
"""

import asyncio
import json
import time
from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect

from src.utils.logger import get_logger

logger = get_logger("antigravity.ws")


class ConnectionManager:
    """Manages WebSocket connections for real-time progress updates."""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, channel: str = "global"):
        """Accept a WebSocket connection and add to channel."""
        await websocket.accept()
        if channel not in self.active_connections:
            self.active_connections[channel] = set()
        self.active_connections[channel].add(websocket)
        logger.info(f"✓ WebSocket connected: {channel} ({len(self.active_connections[channel])} clients)")

    def disconnect(self, websocket: WebSocket, channel: str = "global"):
        """Remove a WebSocket connection."""
        if channel in self.active_connections:
            self.active_connections[channel].discard(websocket)
            if not self.active_connections[channel]:
                del self.active_connections[channel]

    async def send_to_channel(self, channel: str, data: dict):
        """Send data to all connections in a channel."""
        if channel not in self.active_connections:
            return

        dead = set()
        for ws in self.active_connections[channel]:
            try:
                await ws.send_json(data)
            except Exception:
                dead.add(ws)

        for ws in dead:
            self.active_connections[channel].discard(ws)

    async def broadcast(self, data: dict):
        """Broadcast to all connections across all channels."""
        for channel in list(self.active_connections.keys()):
            await self.send_to_channel(channel, data)

    async def send_progress(self, job_id: str, progress: float, status: str = "processing", details: str = ""):
        """Send progress update for a specific job."""
        await self.send_to_channel(f"job_{job_id}", {
            "type": "progress",
            "job_id": job_id,
            "progress": progress,
            "status": status,
            "details": details,
            "timestamp": time.time(),
        })
        # Also broadcast to global
        await self.send_to_channel("global", {
            "type": "progress",
            "job_id": job_id,
            "progress": progress,
            "status": status,
        })


# Global connection manager
ws_manager = ConnectionManager()
