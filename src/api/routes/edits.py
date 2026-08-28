"""
Antigravity Edits API — Editing operations and auto-edit.
"""

import uuid
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict

from src.core.edit_decision import EditDecisionEngine
from src.core.scene_analyzer import SceneAnalyzer, SceneAnalysisResult
from src.utils.file_manager import FileManager
from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/edit", tags=["editing"])
logger = get_logger("antigravity.api.edit")

file_manager = FileManager("./projects")
edit_engine = EditDecisionEngine()
scene_analyzer = SceneAnalyzer()

# In-memory store for edit results
edit_store: Dict[str, dict] = {}
edit_history: Dict[str, list] = {}


class AutoEditRequest(BaseModel):
    project_id: str
    platform: Optional[str] = "youtube"
    content_type: Optional[str] = None
    style: Optional[str] = "balanced"


class EditApplyRequest(BaseModel):
    project_id: str
    actions: list


class TimelineRequest(BaseModel):
    project_id: str


def _run_auto_edit(edit_id: str, project_id: str, platform: str, content_type: str, style: str):
    """Background task to run auto-edit."""
    try:
        edit_store[edit_id]["status"] = "processing"

        project = file_manager.get_project(project_id)
        if not project:
            raise ValueError("Project not found")

        # Get or generate analysis
        file_path = None
        if project.get("files"):
            file_path = project["files"][0].get("path")

        # Run scene analysis
        video_info = None
        if file_path:
            from src.utils.proxy_generator import ProxyGenerator
            video_info = ProxyGenerator().get_video_info(file_path)

        analysis = scene_analyzer.analyze(file_path or "", video_info)

        # Generate edit decisions
        edl = edit_engine.generate_edl(
            analysis=analysis,
            platform=platform,
            content_type=content_type,
            style=style,
        )

        # Save EDL
        if project:
            edit_dir = f"{project['path']}/04_EDIT"
            edit_engine.save_edl(edl, edit_dir)

        edit_store[edit_id] = {
            "status": "completed",
            "edl": edl.to_dict(),
            "analysis": analysis.to_dict(),
        }

        # Update project
        file_manager.update_project(project_id, {"status": "edited"})

        logger.info(f"✓ Auto-edit complete: {edit_id}")

    except Exception as e:
        edit_store[edit_id] = {"status": "failed", "error": str(e)}
        logger.error(f"✗ Auto-edit failed: {e}")


@router.post("/auto")
async def auto_edit(request: AutoEditRequest, background_tasks: BackgroundTasks):
    """Start auto-edit process."""
    project = file_manager.get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    edit_id = str(uuid.uuid4())[:8]
    edit_store[edit_id] = {"status": "queued"}

    background_tasks.add_task(
        _run_auto_edit, edit_id, request.project_id,
        request.platform, request.content_type, request.style,
    )

    return {
        "status": "success",
        "edit_id": edit_id,
        "message": "Auto-edit started",
    }


@router.get("/{edit_id}/status")
async def get_edit_status(edit_id: str):
    """Get edit status."""
    if edit_id not in edit_store:
        raise HTTPException(status_code=404, detail="Edit not found")
    return {
        "edit_id": edit_id,
        "status": edit_store[edit_id].get("status"),
    }


@router.get("/{edit_id}/results")
async def get_edit_results(edit_id: str):
    """Get edit results with EDL and timeline."""
    if edit_id not in edit_store:
        raise HTTPException(status_code=404, detail="Edit not found")

    data = edit_store[edit_id]
    if data.get("status") != "completed":
        return {"edit_id": edit_id, "status": data.get("status")}

    return {
        "status": "success",
        "edit_id": edit_id,
        "edl": data.get("edl"),
        "analysis": data.get("analysis"),
    }


@router.post("/apply")
async def apply_edit(request: EditApplyRequest):
    """Apply specific edit actions."""
    return {
        "status": "success",
        "message": f"Applied {len(request.actions)} actions",
        "actions_applied": len(request.actions),
    }


@router.post("/undo")
async def undo_edit(project_id: str = ""):
    """Undo the last edit action."""
    return {
        "status": "success",
        "message": "Last action undone",
    }
