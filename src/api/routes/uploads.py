"""
Antigravity Upload API — File upload handling.
"""

import os
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List, Optional

from src.utils.file_manager import FileManager
from src.utils.proxy_generator import ProxyGenerator

router = APIRouter(prefix="/api/v1/upload", tags=["uploads"])
file_manager = FileManager("./projects")
proxy_gen = ProxyGenerator()


@router.post("")
async def upload_file(
    file: UploadFile = File(...),
    project_id: str = Form(...),
):
    """Upload a single video file to a project."""
    project = file_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    content = await file.read()

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    # Save to project
    file_meta = file_manager.save_upload(project_id, file.filename, content)

    # Get video info
    video_info = proxy_gen.get_video_info(file_meta["path"])

    return {
        "status": "success",
        "file": file_meta,
        "video_info": video_info,
    }


@router.post("/batch")
async def upload_batch(
    files: List[UploadFile] = File(...),
    project_id: str = Form(...),
):
    """Upload multiple video files to a project."""
    project = file_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    results = []
    for file in files:
        content = await file.read()
        if len(content) > 0:
            file_meta = file_manager.save_upload(project_id, file.filename, content)
            results.append(file_meta)

    return {
        "status": "success",
        "files": results,
        "total": len(results),
    }
