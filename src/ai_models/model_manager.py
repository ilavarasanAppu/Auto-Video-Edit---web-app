"""
Antigravity Model Manager — Model lifecycle, download, cache, and registry.
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass, asdict

from src.utils.logger import get_logger
from src.utils.config_manager import get_config

logger = get_logger("antigravity.models")


@dataclass
class ModelEntry:
    """Registry entry for an AI model."""
    name: str
    model_type: str
    source: str  # huggingface / onnx / local / url
    model_id: str  # HuggingFace model ID or file path
    size_mb: float
    device: str = "cpu"
    quantized: bool = False
    downloaded: bool = False
    local_path: str = ""


# ── Model Registry ──────────────────────────────────────────────────────
MODEL_REGISTRY: Dict[str, ModelEntry] = {
    "whisper-tiny": ModelEntry(
        name="whisper-tiny", model_type="speech_recognition",
        source="huggingface", model_id="openai/whisper-tiny",
        size_mb=39, device="cpu",
    ),
    "whisper-base": ModelEntry(
        name="whisper-base", model_type="speech_recognition",
        source="huggingface", model_id="openai/whisper-base",
        size_mb=74, device="cpu",
    ),
    "whisper-small": ModelEntry(
        name="whisper-small", model_type="speech_recognition",
        source="huggingface", model_id="openai/whisper-small",
        size_mb=466, device="cpu",
    ),
    "yolov8n": ModelEntry(
        name="yolov8n", model_type="object_detection",
        source="ultralytics", model_id="yolov8n",
        size_mb=6, device="cpu",
    ),
    "blip-base": ModelEntry(
        name="blip-base", model_type="image_captioning",
        source="huggingface", model_id="Salesforce/blip-image-captioning-base",
        size_mb=990, device="cpu",
    ),
    "sentiment-distilbert": ModelEntry(
        name="sentiment-distilbert", model_type="sentiment_analysis",
        source="huggingface", model_id="distilbert-base-uncased-finetuned-sst-2-english",
        size_mb=66, device="cpu",
    ),
    "vader": ModelEntry(
        name="vader", model_type="sentiment_analysis",
        source="local", model_id="vader",
        size_mb=2, device="cpu", downloaded=True,
    ),
}


class ModelManager:
    """
    Manages AI model downloads, caching, and availability checking.
    """

    def __init__(self, models_dir: str = "./models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.registry = MODEL_REGISTRY.copy()
        self._scan_local_models()

    def _scan_local_models(self):
        """Scan models directory for already downloaded models."""
        for name, entry in self.registry.items():
            model_path = self.models_dir / name
            if model_path.exists():
                entry.downloaded = True
                entry.local_path = str(model_path)

    def list_models(self) -> List[Dict]:
        """List all models with their status."""
        return [
            {
                "name": e.name,
                "type": e.model_type,
                "size_mb": e.size_mb,
                "downloaded": e.downloaded,
                "device": e.device,
            }
            for e in self.registry.values()
        ]

    def is_available(self, model_name: str) -> bool:
        """Check if a model is available (downloaded or built-in)."""
        entry = self.registry.get(model_name)
        if not entry:
            return False
        if entry.source == "local":
            return True
        return entry.downloaded

    def get_model_path(self, model_name: str) -> Optional[str]:
        """Get local path for a downloaded model."""
        entry = self.registry.get(model_name)
        if entry and entry.downloaded:
            return entry.local_path
        return None

    def get_recommended_models(self, profile: str = "low_end") -> List[str]:
        """Get recommended models for a performance profile."""
        recommendations = {
            "low_end": ["whisper-tiny", "yolov8n", "vader"],
            "mid": ["whisper-small", "yolov8n", "blip-base", "sentiment-distilbert"],
            "high": ["whisper-small", "yolov8n", "blip-base", "sentiment-distilbert"],
        }
        return recommendations.get(profile, recommendations["low_end"])

    def get_total_size_mb(self, model_names: List[str]) -> float:
        """Calculate total size of specified models."""
        return sum(
            self.registry[n].size_mb
            for n in model_names
            if n in self.registry
        )
