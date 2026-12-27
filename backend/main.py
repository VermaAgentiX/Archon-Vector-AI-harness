"""AgentFlow Studio FastAPI Backend Entrypoint."""

from __future__ import annotations

import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.api.agents import router as agents_router, seed_default_agents
from backend.app.api.archon import router as archon_router
from backend.app.api.executions import router as executions_router
from backend.app.api.mcp import router as mcp_router
from backend.app.api.studio import router as studio_router
from backend.app.api.workflows import router as workflows_router, seed_starter_workflows
from backend.app.config import BACKEND_HOST, BACKEND_PORT
from backend.app.database.session import init_db
from backend.app.events.bus import event_bus
from backend.app.mcp.manager import mcp_manager
from backend.app.security.vault import vault


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    await vault.load_cache()
    await seed_starter_workflows()
    await seed_default_agents()
    await mcp_manager.initialize()

    async def _retry_nexus_bus() -> None:
        nexus_srv = mcp_manager.get_server("nexus-http-bus")
        if nexus_srv and not nexus_srv.connected:
            await asyncio.sleep(1.5)
            await mcp_manager.connect("nexus-http-bus")

    asyncio.create_task(_retry_nexus_bus())
    yield


app = FastAPI(title="AgentFlow Studio Backend", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflows_router)
app.include_router(executions_router)
app.include_router(archon_router)
app.include_router(mcp_router)
app.include_router(agents_router)
app.include_router(studio_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "agentflow-studio"}


@app.websocket("/ws/events")
async def websocket_events(ws: WebSocket) -> None:
    await event_bus.connect(ws)
    try:
        while True:
            # Keep socket alive and accept optional ping messages from client
            msg = await ws.receive_text()
            if msg == "ping":
                await ws.send_json({"event_type": "pong"})
    except WebSocketDisconnect:
        await event_bus.disconnect(ws)
    except Exception:
        await event_bus.disconnect(ws)


# Optionally serve built frontend in production
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host=BACKEND_HOST, port=BACKEND_PORT, reload=False)
