"""
Antigravity Projects API — CRUD operations for projects.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from src.utils.file_manager import FileManager

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])
file_manager = FileManager("./projects")


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    platform: Optional[str] = "youtube"


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


@router.post("")
async def create_project(project: ProjectCreate):
    """Create a new project with standard directory structure."""
    metadata = file_manager.create_project(project.name)
    if project.description:
        metadata["description"] = project.description
    if project.platform:
        metadata["platform"] = project.platform
    file_manager.update_project(metadata["id"], metadata)
    return {"status": "success", "project": metadata}


@router.get("")
async def list_projects():
    """List all projects."""
    projects = file_manager.list_projects()
    return {"status": "success", "projects": projects, "total": len(projects)}


@router.get("/{project_id}")
async def get_project(project_id: str):
    """Get project details by ID."""
    project = file_manager.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"status": "success", "project": project}


@router.put("/{project_id}")
async def update_project(project_id: str, updates: ProjectUpdate):
    """Update project metadata."""
    update_dict = {k: v for k, v in updates.dict().items() if v is not None}
    project = file_manager.update_project(project_id, update_dict)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"status": "success", "project": project}


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    """Delete a project and all its files."""
    success = file_manager.delete_project(project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"status": "success", "message": f"Project {project_id} deleted"}
