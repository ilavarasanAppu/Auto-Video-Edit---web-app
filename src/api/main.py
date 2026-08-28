"""
Antigravity FastAPI Application — Main Server Entry Point.

Combines REST API endpoints, WebSocket progress notifications,
and serves static project assets.
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.utils.logger import setup_logger, log_system_info
from src.utils.config_manager import get_config
from src.api.websockets.progress import ws_manager

# Import API routes
from src.api.routes.projects import router as projects_router
from src.api.routes.uploads import router as uploads_router
from src.api.routes.analysis import router as analysis_router
from src.api.routes.edits import router as edits_router
from src.api.routes.exports import router as exports_router
from src.api.routes.ai import router as ai_router
from src.api.routes.plugins import router as plugins_router
from src.api.routes.system import router as system_router

logger = setup_logger("antigravity.server")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown hooks."""
    config = get_config()
    log_system_info(logger)
    logger.info("=========================================================")
    logger.info(f"🚀 Antigravity Video Editing Server v{config.get('system.version', '1.0.0')}")
    logger.info(f"   Performance Profile: {config.performance_profile}")
    logger.info(f"   Mock Mode: {'ON (Instant simulated AI)' if config.is_mock_mode else 'OFF (Real AI models)'}")
    logger.info("=========================================================")
    yield
    logger.info("🛑 Shutting down Antigravity Server...")


app = FastAPI(
    title="Antigravity — AI Video Editing Engine",
    description="Autonomous AI-powered video editing platform for creators.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for local development & frontend clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(projects_router)
app.include_router(uploads_router)
app.include_router(analysis_router)
app.include_router(edits_router)
app.include_router(exports_router)
app.include_router(ai_router)
app.include_router(plugins_router)
app.include_router(system_router)

# Mount static folders for previews & projects if they exist
projects_dir = Path("./projects")
projects_dir.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=str(projects_dir)), name="media")


@app.get("/")
async def root():
    """Root server information and health check."""
    config = get_config()
    return {
        "app": "Antigravity",
        "version": "1.0.0",
        "status": "online",
        "philosophy": "Edit Less, Create More",
        "docs_url": "/docs",
        "mock_mode": config.is_mock_mode,
        "performance_profile": config.performance_profile,
    }


@app.websocket("/ws/progress/{channel}")
async def websocket_progress_endpoint(websocket: WebSocket, channel: str):
    """Real-time progress updates channel."""
    await ws_manager.connect(websocket, channel)
    try:
        while True:
            # Keep-alive ping/pong
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, channel)
    except Exception:
        ws_manager.disconnect(websocket, channel)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)
