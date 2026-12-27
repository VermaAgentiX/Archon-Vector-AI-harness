"""Real-time WebSocket Event Bus for AgentFlow Studio runtime telemetry."""

from __future__ import annotations

import asyncio
import datetime
from collections import deque
from typing import Any
from fastapi import WebSocket


class EventBus:
    """Broadcasts structured runtime events to all connected WebSocket clients."""

    def __init__(self, history_limit: int = 500) -> None:
        self._clients: set[WebSocket] = set()
        self._history: deque[dict[str, Any]] = deque(maxlen=history_limit)
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._clients.add(ws)
        # Send recent buffered events on connect for immediate sync
        for evt in list(self._history)[-50:]:
            try:
                await ws.send_json(evt)
            except Exception:
                break

    async def disconnect(self, ws: WebSocket) -> None:
        async with self._lock:
            self._clients.discard(ws)

    async def emit(
        self,
        event_type: str,
        *,
        workflow_id: str = "",
        execution_id: str = "",
        node_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        event = {
            "event_type": event_type,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "workflow_id": workflow_id,
            "execution_id": execution_id,
            "node_id": node_id,
            "payload": payload or {},
        }
        self._history.append(event)
        async with self._lock:
            clients = list(self._clients)
        dead: list[WebSocket] = []
        for client in clients:
            try:
                await client.send_json(event)
            except Exception:
                dead.append(client)
        if dead:
            async with self._lock:
                for d in dead:
                    self._clients.discard(d)
        return event

    def recent(self, limit: int = 100) -> list[dict[str, Any]]:
        return list(self._history)[-limit:]


event_bus = EventBus()
