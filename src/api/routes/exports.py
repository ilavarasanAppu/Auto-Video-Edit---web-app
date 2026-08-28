"""
Antigravity Exports API — Video export and render management.
"""

import uuid
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict

from src.core.render_engine import RenderEngine
from src.utils.file_manager import FileManager
from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/export", tags=["exports"])
logger = get_logger("antigravity.api.export")

file_manager = FileManager("./projects")
render_engine = RenderEngine()


class ExportRequest(BaseModel):
    project_id: str
    platform: Optional[str] = "youtube"
    settings: Optional[dict] = None
    output_filename: Optional[str] = None


@router.post("")
async def start_export(request: ExportRequest, background_tasks: BackgroundTasks):
    """Start video export."""
    project = file_manager.get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get input file
    input_path = None
    if project.get("files"):
        input_path = project["files"][0].get("path")

    if not input_path:
        raise HTTPException(status_code=400, detail="No video file to export")

    # Determine output path
    export_dir = os.path.join(project["path"], "05_EXPORTS")
    filename = request.output_filename or f"export_{request.platform}.mp4"
    output_path = os.path.join(export_dir, filename)

    job = render_engine.render(
        input_path=input_path,
        output_path=output_path,
        platform=request.platform,
        settings=request.settings,
    )

    return {
        "status": "success",
        "job_id": job.job_id,
        "output_path": output_path,
        "job": job.to_dict(),
    }


@router.get("/{job_id}/status")
async def get_export_status(job_id: str):
    """Get export job status."""
    job = render_engine.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Export job not found")
    return {"status": "success", "job": job}


@router.get("/{job_id}/download")
async def download_export(job_id: str):
    """Download exported file."""
    job = render_engine.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Export job not found")
    if job.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Export not yet complete")

    file_path = job.get("output_path")
    if not file_path or not Path(file_path).exists():
        raise HTTPException(status_code=404, detail="Export file not found")

    return FileResponse(
        file_path,
        media_type="video/mp4",
        filename=Path(file_path).name,
    )


@router.get("/presets")
async def list_presets():
    """List all available export platform presets."""
    return {
        "status": "success",
        "presets": render_engine.list_presets(),
    }


@router.get("/jobs")
async def list_jobs():
    """List all export jobs."""
    return {
        "status": "success",
        "jobs": render_engine.list_jobs(),
    }


@router.post("/{job_id}/cancel")
async def cancel_export(job_id: str):
    """Cancel an export job."""
    success = render_engine.cancel_job(job_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot cancel job")
    return {"status": "success", "message": "Job cancelled"}
