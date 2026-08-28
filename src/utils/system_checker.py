"""
Antigravity System & Model Inspector.

Checks installed libraries, FFmpeg binary, GPU/CPU hardware capabilities,
and local AI model weights. Provides download helpers and path assignment.
"""

import os
import sys
import shutil
import subprocess
import importlib
from pathlib import Path
from typing import Dict, List, Any, Optional

from src.utils.logger import get_logger
from src.utils.config_manager import get_config

logger = get_logger("antigravity.system_checker")

REQUIRED_LIBRARIES = [
    {"name": "fastapi", "package": "fastapi", "required": True, "purpose": "REST API framework"},
    {"name": "uvicorn", "package": "uvicorn", "required": True, "purpose": "ASGI Web server"},
    {"name": "pydantic", "package": "pydantic", "required": True, "purpose": "Data validation"},
    {"name": "pyyaml", "package": "yaml", "required": True, "purpose": "Configuration parsing"},
    {"name": "numpy", "package": "numpy", "required": True, "purpose": "Matrix & audio math"},
    {"name": "PIL / Pillow", "package": "PIL", "required": True, "purpose": "Image processing"},
    {"name": "opencv", "package": "cv2", "required": False, "purpose": "Scene detection & computer vision"},
    {"name": "ffmpeg-python", "package": "ffmpeg", "required": False, "purpose": "FFmpeg Python bindings"},
    {"name": "librosa", "package": "librosa", "required": False, "purpose": "Audio & beat synchronization"},
    {"name": "pydub", "package": "pydub", "required": False, "purpose": "Audio trimming & manipulation"},
    {"name": "vaderSentiment", "package": "vaderSentiment", "required": False, "purpose": "Sentiment & tone analysis"},
    {"name": "whisper", "package": "whisper", "required": False, "purpose": "OpenAI Whisper speech-to-text"},
    {"name": "ultralytics (YOLO)", "package": "ultralytics", "required": False, "purpose": "YOLOv8 object & face detection"},
    {"name": "torch", "package": "torch", "required": False, "purpose": "PyTorch deep learning inference engine"},
    {"name": "transformers", "package": "transformers", "required": False, "purpose": "Hugging Face BLIP captioning & LLMs"},
    {"name": "onnxruntime", "package": "onnxruntime", "required": False, "purpose": "Quantized lightweight CPU inference"},
]

MODEL_SPECS = [
    {
        "id": "whisper_tiny",
        "name": "Whisper Tiny (Speech-to-Text)",
        "task": "Speech Recognition",
        "file_name": "whisper-tiny.pt",
        "size_mb": 39,
        "recommended_for": "Low-end devices (CPU 4GB RAM)",
        "url": "https://openaipublic.azureedge.net/main/whisper/models/65147644a518d1260e4680ab7e4b6ecf9e184c4e8500b6d1e49b737d88630b14/tiny.pt",
        "download_command": "pip install openai-whisper && python -c 'import whisper; whisper.load_model(\"tiny\")'",
    },
    {
        "id": "whisper_base",
        "name": "Whisper Base (Speech-to-Text)",
        "task": "Speech Recognition",
        "file_name": "whisper-base.pt",
        "size_mb": 74,
        "recommended_for": "Balanced accuracy and speed",
        "url": "https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt",
        "download_command": "pip install openai-whisper && python -c 'import whisper; whisper.load_model(\"base\")'",
    },
    {
        "id": "yolov8n",
        "name": "YOLOv8 Nano (Object & Subject Detection)",
        "task": "Object / Face Detection",
        "file_name": "yolov8n.pt",
        "size_mb": 6.2,
        "recommended_for": "Real-time CPU object tracking",
        "url": "https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt",
        "download_command": "pip install ultralytics && python -c 'from ultralytics import YOLO; YOLO(\"yolov8n.pt\")'",
    },
    {
        "id": "blip_caption",
        "name": "BLIP Base (Visual Scene Understanding)",
        "task": "Frame Captioning & Context",
        "file_name": "blip-base",
        "size_mb": 990,
        "recommended_for": "Scene descriptions and B-roll alignment",
        "url": "https://huggingface.co/Salesforce/blip-image-captioning-base",
        "download_command": "pip install transformers torch pillow && python -c 'from transformers import BlipProcessor, BlipForConditionalGeneration; BlipProcessor.from_pretrained(\"Salesforce/blip-image-captioning-base\"); BlipForConditionalGeneration.from_pretrained(\"Salesforce/blip-image-captioning-base\")'",
    },
    {
        "id": "distilbert_sentiment",
        "name": "DistilBERT SST-2 (Sentiment & Emotion)",
        "task": "Emotion & Sentiment",
        "file_name": "distilbert-sst2",
        "size_mb": 66,
        "recommended_for": "Mood detection in dialogue",
        "url": "https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english",
        "download_command": "pip install transformers torch",
    },
]


class SystemChecker:
    """Inspects environment, dependencies, FFmpeg, and AI model weights."""

    def __init__(self, models_dir: str = "./models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.config = get_config()

    def check_all(self) -> Dict[str, Any]:
        """Perform comprehensive system & AI model inspection."""
        ffmpeg_info = self.check_ffmpeg()
        libraries = self.check_libraries()
        models = self.check_models()
        hardware = self.check_hardware()

        all_required_libs_ok = all(lib["installed"] for lib in libraries if lib["required"])
        optional_libs_ok = all(lib["installed"] for lib in libraries if not lib["required"])
        ffmpeg_ok = ffmpeg_info["available"]
        models_ready_count = sum(1 for m in models if m["status"] == "ready")

        can_run_full_ai = ffmpeg_ok and all_required_libs_ok and optional_libs_ok and (models_ready_count > 0)
        can_run_mock_demo = ffmpeg_ok and all_required_libs_ok

        return {
            "status": "ready" if can_run_full_ai else ("mock_demo_ready" if can_run_mock_demo else "missing_dependencies"),
            "ffmpeg": ffmpeg_info,
            "hardware": hardware,
            "libraries": libraries,
            "models": models,
            "summary": {
                "ffmpeg_installed": ffmpeg_ok,
                "required_libs_installed": all_required_libs_ok,
                "optional_ai_libs_installed": optional_libs_ok,
                "models_available_count": models_ready_count,
                "models_total_count": len(models),
                "mock_mode_active": self.config.is_mock_mode,
                "mode_support": {
                    "mock_simulation": can_run_mock_demo,
                    "native_ai": can_run_full_ai,
                }
            }
        }

    def check_ffmpeg(self) -> Dict[str, Any]:
        """Check if FFmpeg and FFprobe binaries are installed and accessible."""
        ffmpeg_path = shutil.which("ffmpeg")
        ffprobe_path = shutil.which("ffprobe")
        version = None

        if ffmpeg_path:
            try:
                res = subprocess.run([ffmpeg_path, "-version"], capture_output=True, text=True, timeout=5)
                if res.returncode == 0:
                    first_line = res.stdout.split("\n")[0]
                    version = first_line
            except Exception:
                version = "Installed (Version check failed)"

        return {
            "available": bool(ffmpeg_path),
            "ffmpeg_path": ffmpeg_path or "Not found in system PATH",
            "ffprobe_path": ffprobe_path or "Not found in system PATH",
            "version": version,
            "instructions": "Install FFmpeg: On Windows `winget install Gyan.FFmpeg` or download from ffmpeg.org and add bin/ to PATH."
        }

    def check_libraries(self) -> List[Dict[str, Any]]:
        """Inspect status of python packages."""
        results = []
        for item in REQUIRED_LIBRARIES:
            pkg_name = item["package"]
            installed = False
            version = None
            try:
                mod = importlib.import_module(pkg_name)
                installed = True
                version = getattr(mod, "__version__", "Installed")
            except ImportError:
                installed = False

            results.append({
                "name": item["name"],
                "package": pkg_name,
                "required": item["required"],
                "purpose": item["purpose"],
                "installed": installed,
                "version": version,
                "install_command": f"pip install {pkg_name}" if not installed else None
            })
        return results

    def check_models(self) -> List[Dict[str, Any]]:
        """Check if model weight files or caches are present on disk."""
        results = []
        custom_paths = self.config.get("ai.custom_model_paths", {})

        for spec in MODEL_SPECS:
            model_id = spec["id"]
            file_name = spec["file_name"]
            assigned_path = custom_paths.get(model_id)

            # Check standard paths
            candidate_paths = [
                self.models_dir / file_name,
                Path("./") / file_name,
                Path(os.path.expanduser("~/.cache/whisper")) / file_name if "whisper" in model_id else None,
                Path(assigned_path) if assigned_path else None,
            ]

            found_path = None
            for p in candidate_paths:
                if p and p.exists():
                    found_path = str(p.resolve())
                    break

            # Check torch cache / ultralytics cache
            if not found_path and model_id == "yolov8n":
                home_yolo = Path(os.path.expanduser("~/.config/Ultralytics/yolov8n.pt"))
                if home_yolo.exists():
                    found_path = str(home_yolo.resolve())

            status = "ready" if found_path else "missing"
            results.append({
                "id": model_id,
                "name": spec["name"],
                "task": spec["task"],
                "size_mb": spec["size_mb"],
                "recommended_for": spec["recommended_for"],
                "file_name": file_name,
                "url": spec["url"],
                "download_command": spec["download_command"],
                "status": status,
                "current_path": found_path or "Not assigned",
                "assigned_custom_path": assigned_path,
            })
        return results

    def assign_model_path(self, model_id: str, file_path: str) -> Dict[str, Any]:
        """Assign custom path to an existing model on user's disk."""
        path_obj = Path(file_path)
        if not path_obj.exists():
            return {"success": False, "error": f"Path does not exist: {file_path}"}

        custom_paths = self.config.get("ai.custom_model_paths", {})
        custom_paths[model_id] = str(path_obj.resolve())
        self.config.set("ai.custom_model_paths", custom_paths)
        self.config.save()

        logger.info(f"✓ Model path assigned: {model_id} -> {file_path}")
        return {"success": True, "model_id": model_id, "path": str(path_obj.resolve())}

    def check_hardware(self) -> Dict[str, Any]:
        """Inspect CPU, RAM and GPU hardware."""
        import platform
        hw = {
            "os": f"{platform.system()} {platform.release()}",
            "python_version": platform.python_version(),
            "cpu_architecture": platform.machine(),
            "cuda_available": False,
            "device_name": "CPU",
            "vram_gb": 0,
            "ram_total_gb": None,
        }

        try:
            import psutil
            hw["ram_total_gb"] = round(psutil.virtual_memory().total / (1024**3), 1)
        except ImportError:
            pass

        try:
            import torch
            if torch.cuda.is_available():
                hw["cuda_available"] = True
                hw["device_name"] = torch.cuda.get_device_name(0)
                hw["vram_gb"] = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
        except ImportError:
            pass

        return hw
