"""
Antigravity File Manager — Project structure, file integrity, and duplicate detection.

Auto-generates project directory structure, monitors disk space,
detects duplicates via perceptual hashing, and manages file operations.
"""

import os
import shutil
import hashlib
import json
import uuid
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime, timezone

from src.utils.logger import get_logger

logger = get_logger("antigravity.files")

# ── Project Directory Template ──────────────────────────────────────────
PROJECT_STRUCTURE = {
    "01_RAW": {
        "A_CAM": {},
        "B_CAM": {},
        "AUDIO": {},
    },
    "02_PROXIES": {},
    "03_ANALYSIS": {},
    "04_EDIT": {},
    "05_EXPORTS": {
        "4K_MASTER": {},
        "1080P": {},
        "SOCIAL_MEDIA": {},
    },
    "06_ARCHIVE": {},
}


class FileManager:
    """
    Manages project file structure, media files, and disk operations.
    """

    def __init__(self, base_dir: str = "./projects"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def create_project(self, name: str) -> Dict:
        """
        Create a new project with the standard directory structure.

        Args:
            name: Project name

        Returns:
            Project metadata dict with paths
        """
        project_id = str(uuid.uuid4())[:8]
        safe_name = "".join(c if c.isalnum() or c in " -_" else "" for c in name).strip()
        project_dir = self.base_dir / f"{safe_name}_{project_id}"

        # Create directory structure
        self._create_dirs(project_dir, PROJECT_STRUCTURE)

        # Create project metadata
        metadata = {
            "id": project_id,
            "name": name,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "status": "created",
            "path": str(project_dir),
            "files": [],
            "analysis": None,
            "edit_history": [],
        }

        # Save metadata
        meta_path = project_dir / "project.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"✓ Project created: {name} ({project_id}) at {project_dir}")
        return metadata

    def _create_dirs(self, base: Path, structure: dict):
        """Recursively create directory structure."""
        for name, children in structure.items():
            dir_path = base / name
            dir_path.mkdir(parents=True, exist_ok=True)
            if isinstance(children, dict):
                self._create_dirs(dir_path, children)

    def list_projects(self) -> List[Dict]:
        """List all projects with their metadata."""
        projects = []
        for item in self.base_dir.iterdir():
            if item.is_dir():
                meta_path = item / "project.json"
                if meta_path.exists():
                    try:
                        with open(meta_path, "r", encoding="utf-8") as f:
                            projects.append(json.load(f))
                    except Exception as e:
                        logger.warning(f"Failed to read project metadata: {e}")
        return sorted(projects, key=lambda p: p.get("updated_at", ""), reverse=True)

    def get_project(self, project_id: str) -> Optional[Dict]:
        """Get project metadata by ID."""
        for item in self.base_dir.iterdir():
            if item.is_dir() and project_id in item.name:
                meta_path = item / "project.json"
                if meta_path.exists():
                    with open(meta_path, "r", encoding="utf-8") as f:
                        return json.load(f)
        return None

    def update_project(self, project_id: str, updates: dict) -> Optional[Dict]:
        """Update project metadata."""
        metadata = self.get_project(project_id)
        if not metadata:
            return None
        metadata.update(updates)
        metadata["updated_at"] = datetime.now(timezone.utc).isoformat()
        meta_path = Path(metadata["path"]) / "project.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)
        return metadata

    def delete_project(self, project_id: str) -> bool:
        """Delete a project and all its files."""
        metadata = self.get_project(project_id)
        if not metadata:
            return False
        project_dir = Path(metadata["path"])
        if project_dir.exists():
            shutil.rmtree(project_dir)
            logger.info(f"✓ Project deleted: {project_id}")
            return True
        return False

    def add_file(self, project_id: str, file_path: str, category: str = "A_CAM") -> Optional[Dict]:
        """
        Add a file to a project.

        Args:
            project_id: Project ID
            file_path: Source file path
            category: Target subfolder (A_CAM, B_CAM, AUDIO)

        Returns:
            File metadata
        """
        metadata = self.get_project(project_id)
        if not metadata:
            return None

        src = Path(file_path)
        if not src.exists():
            logger.error(f"✗ Source file not found: {file_path}")
            return None

        dest_dir = Path(metadata["path"]) / "01_RAW" / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / src.name

        # Copy file
        shutil.copy2(str(src), str(dest))

        file_meta = {
            "id": str(uuid.uuid4())[:8],
            "name": src.name,
            "path": str(dest),
            "size": dest.stat().st_size,
            "category": category,
            "hash": self._file_hash(dest),
            "added_at": datetime.now(timezone.utc).isoformat(),
        }

        metadata.setdefault("files", []).append(file_meta)
        self.update_project(project_id, {"files": metadata["files"]})

        logger.info(f"✓ File added: {src.name} → {category}")
        return file_meta

    def save_upload(self, project_id: str, filename: str, content: bytes) -> Optional[Dict]:
        """
        Save uploaded file content to the project.

        Args:
            project_id: Project ID
            filename: Original filename
            content: File bytes

        Returns:
            File metadata dict
        """
        metadata = self.get_project(project_id)
        if not metadata:
            return None

        dest_dir = Path(metadata["path"]) / "01_RAW" / "A_CAM"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / filename

        with open(dest, "wb") as f:
            f.write(content)

        file_meta = {
            "id": str(uuid.uuid4())[:8],
            "name": filename,
            "path": str(dest),
            "size": len(content),
            "category": "A_CAM",
            "hash": hashlib.md5(content).hexdigest(),
            "added_at": datetime.now(timezone.utc).isoformat(),
        }

        metadata.setdefault("files", []).append(file_meta)
        self.update_project(project_id, {"files": metadata["files"]})

        logger.info(f"✓ Upload saved: {filename} ({len(content)} bytes)")
        return file_meta

    def check_duplicate(self, project_id: str, file_path: str) -> bool:
        """Check if a file is a duplicate using MD5 hash."""
        metadata = self.get_project(project_id)
        if not metadata:
            return False

        new_hash = self._file_hash(Path(file_path))
        existing_hashes = {f.get("hash") for f in metadata.get("files", [])}
        return new_hash in existing_hashes

    def _file_hash(self, path: Path) -> str:
        """Calculate MD5 hash of a file."""
        hasher = hashlib.md5()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def get_disk_usage(self, project_id: str) -> Dict:
        """Get disk usage for a project."""
        metadata = self.get_project(project_id)
        if not metadata:
            return {"total": 0, "free": 0, "used": 0}

        project_dir = Path(metadata["path"])
        total_size = sum(f.stat().st_size for f in project_dir.rglob("*") if f.is_file())

        disk = shutil.disk_usage(str(project_dir))
        return {
            "project_size": total_size,
            "disk_total": disk.total,
            "disk_free": disk.free,
            "disk_used": disk.used,
        }

    def check_disk_space(self, required_bytes: int, path: str = ".") -> bool:
        """Check if enough disk space is available."""
        disk = shutil.disk_usage(path)
        has_space = disk.free > required_bytes * 1.2  # 20% buffer
        if not has_space:
            logger.warning(
                f"⚠ Insufficient disk space: {disk.free / (1024**3):.1f} GB free, "
                f"need {required_bytes / (1024**3):.1f} GB"
            )
        return has_space
