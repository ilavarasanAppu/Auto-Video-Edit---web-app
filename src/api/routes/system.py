"""
Antigravity System & Dependencies API.

Endpoints for checking system status, FFmpeg status, Python dependencies,
model weights, path assignment, and download triggers.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict

from src.utils.system_checker import SystemChecker
from src.utils.config_manager import get_config
from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/system", tags=["system"])
logger = get_logger("antigravity.api.system")
checker = SystemChecker()


class AssignPathRequest(BaseModel):
    model_id: str
    file_path: str


class DownloadModelRequest(BaseModel):
    model_id: str


class ConfigUpdateRequest(BaseModel):
    mock_mode: Optional[bool] = None
    performance_profile: Optional[str] = None
    platform: Optional[str] = None


@router.get("/status")
async def get_system_status():
    """Get full system diagnostic: FFmpeg, python libs, hardware, and model readiness."""
    return {
        "status": "success",
        "data": checker.check_all(),
    }


@router.post("/assign-model-path")
async def assign_model_path(request: AssignPathRequest):
    """Assign custom existing model file path on user's disk."""
    result = checker.assign_model_path(request.model_id, request.file_path)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    return {"status": "success", "data": result}


def _download_task(model_id: str):
    from download_models import download_model
    logger.info(f"Triggering background download for {model_id}...")
    download_model(model_id)


@router.post("/download-model")
async def trigger_model_download(request: DownloadModelRequest, background_tasks: BackgroundTasks):
    """Trigger download of an AI model weight file in background."""
    background_tasks.add_task(_download_task, request.model_id)
    return {
        "status": "success",
        "message": f"Download initiated for {request.model_id}",
    }


@router.get("/config")
async def get_system_config():
    """Get current configuration."""
    cfg = get_config()
    return {"status": "success", "config": cfg.all}


@router.post("/config")
async def update_system_config(req: ConfigUpdateRequest):
    """Update system settings like mock mode or performance profile."""
    cfg = get_config()
    if req.mock_mode is not None:
        cfg.set("system.mock_mode", req.mock_mode)
        cfg.set("ai.mock_mode", req.mock_mode)
    if req.performance_profile is not None:
        cfg.set("system.performance_profile", req.performance_profile)
    if req.platform is not None:
        cfg.set("editing.defaults.platform", req.platform)
    cfg.save()
    return {"status": "success", "config": cfg.all}
