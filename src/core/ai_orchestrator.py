"""
Antigravity AI Orchestrator — AI model management and inference coordination.

Manages model loading/unloading, memory budgets, mock mode switching,
and graceful degradation chain (GPU → CPU → rule-based → mock).
"""

import gc
import os
from typing import Dict, Optional, Any, List
from dataclasses import dataclass, field

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.ai")


@dataclass
class ModelInfo:
    """Metadata about a loaded or available model."""
    name: str
    model_type: str  # whisper, yolo, blip, sentiment, scene_detection
    status: str = "unloaded"  # unloaded, loading, loaded, error
    memory_mb: float = 0.0
    device: str = "cpu"
    instance: Any = None
    error: Optional[str] = None


class AIOrchestrator:
    """
    Coordinates all AI model operations across the application.
    Manages model lifecycle, memory budget, and fallback chains.
    """

    def __init__(self):
        config = get_config()
        self.mock_mode = config.is_mock_mode
        self.max_memory_gb = config.get("system.max_memory_gb", 4)
        self.performance_profile = config.performance_profile
        self.models: Dict[str, ModelInfo] = {}
        self._model_registry = self._build_registry()

        if self.mock_mode:
            logger.info("🔧 AI Orchestrator running in MOCK mode")
        else:
            logger.info(f"🤖 AI Orchestrator: {self.performance_profile} profile, {self.max_memory_gb}GB memory budget")

    def _build_registry(self) -> Dict:
        """Build model registry with size and config info."""
        config = get_config()
        return {
            "whisper": {
                "type": "speech_recognition",
                "config": config.get("ai.models.whisper", {}),
                "memory_mb": {"tiny": 39, "base": 74, "small": 466, "medium": 1500, "large": 3000},
            },
            "yolo": {
                "type": "object_detection",
                "config": config.get("ai.models.yolo", {}),
                "memory_mb": {"yolov8n": 6, "yolov8s": 22, "yolov8m": 50},
            },
            "blip": {
                "type": "image_captioning",
                "config": config.get("ai.models.blip", {}),
                "memory_mb": 990,
            },
            "sentiment": {
                "type": "sentiment_analysis",
                "config": config.get("ai.models.sentiment", {}),
                "memory_mb": 66,
            },
            "scene_detection": {
                "type": "scene_detection",
                "config": config.get("ai.models.scene_detection", {}),
                "memory_mb": 12,
            },
        }

    def get_model_status(self) -> Dict[str, Dict]:
        """Get status of all models."""
        status = {}
        for name, info in self._model_registry.items():
            model = self.models.get(name)
            status[name] = {
                "type": info["type"],
                "status": model.status if model else "unloaded",
                "device": model.device if model else "n/a",
                "memory_mb": model.memory_mb if model else 0,
            }
        return status

    @timed
    def load_model(self, model_name: str) -> bool:
        """
        Load a model, respecting memory budget.

        Args:
            model_name: Model name from registry

        Returns:
            True if loaded successfully
        """
        if self.mock_mode:
            self.models[model_name] = ModelInfo(
                name=model_name,
                model_type=self._model_registry.get(model_name, {}).get("type", "unknown"),
                status="loaded",
                device="mock",
            )
            logger.info(f"🔧 Mock model loaded: {model_name}")
            return True

        if model_name not in self._model_registry:
            logger.error(f"✗ Unknown model: {model_name}")
            return False

        registry = self._model_registry[model_name]

        # Check memory budget
        estimated_mb = self._estimate_memory(model_name)
        current_usage = sum(m.memory_mb for m in self.models.values() if m.status == "loaded")

        if (current_usage + estimated_mb) > self.max_memory_gb * 1024:
            logger.warning(
                f"⚠ Memory budget exceeded. Need {estimated_mb}MB, "
                f"using {current_usage}MB / {self.max_memory_gb * 1024}MB"
            )
            # Try to unload least-used model
            self._unload_least_used()

        model_info = ModelInfo(
            name=model_name,
            model_type=registry["type"],
            status="loading",
            memory_mb=estimated_mb,
        )
        self.models[model_name] = model_info

        try:
            # Attempt to load the model
            instance = self._load_model_instance(model_name, registry)
            model_info.instance = instance
            model_info.status = "loaded"
            logger.info(f"✓ Model loaded: {model_name} ({estimated_mb}MB)")
            return True

        except ImportError as e:
            model_info.status = "error"
            model_info.error = f"Missing dependency: {e}"
            logger.warning(f"⚠ {model_name}: {model_info.error}")
            return False

        except Exception as e:
            model_info.status = "error"
            model_info.error = str(e)
            logger.error(f"✗ Failed to load {model_name}: {e}")
            return False

    def _load_model_instance(self, name: str, registry: Dict) -> Any:
        """Load actual model instance based on type."""
        config = registry.get("config", {})

        if name == "whisper":
            from src.ai_models.whisper_wrapper import WhisperWrapper
            return WhisperWrapper()

        elif name == "yolo":
            from src.ai_models.yolo_wrapper import YOLOWrapper
            return YOLOWrapper()

        elif name == "blip":
            from src.ai_models.blip_wrapper import BLIPWrapper
            return BLIPWrapper()

        elif name == "sentiment":
            from src.ai_models.sentiment_model import SentimentAnalyzer
            return SentimentAnalyzer()

        else:
            raise ValueError(f"No loader for model: {name}")

    def unload_model(self, model_name: str):
        """Unload a model and free memory."""
        if model_name in self.models:
            model = self.models[model_name]
            model.instance = None
            model.status = "unloaded"
            del self.models[model_name]
            gc.collect()
            logger.info(f"✓ Model unloaded: {model_name}")

    def unload_all(self):
        """Unload all models."""
        for name in list(self.models.keys()):
            self.unload_model(name)
        gc.collect()
        logger.info("✓ All models unloaded")

    def _unload_least_used(self):
        """Unload the model with lowest priority to free memory."""
        if not self.models:
            return

        # Priority order (keep high priority loaded)
        priority = {"whisper": 3, "yolo": 2, "scene_detection": 2, "sentiment": 1, "blip": 1}
        least = min(
            (m for m in self.models.values() if m.status == "loaded"),
            key=lambda m: priority.get(m.name, 0),
            default=None,
        )
        if least:
            self.unload_model(least.name)

    def _estimate_memory(self, model_name: str) -> float:
        """Estimate memory usage for a model in MB."""
        registry = self._model_registry.get(model_name, {})
        mem = registry.get("memory_mb", 100)

        if isinstance(mem, dict):
            config = registry.get("config", {})
            key = config.get("size", config.get("model", ""))
            return mem.get(key, list(mem.values())[0])

        return mem

    def get_model(self, model_name: str) -> Optional[Any]:
        """Get a loaded model instance."""
        model = self.models.get(model_name)
        if model and model.status == "loaded":
            return model.instance
        return None

    @timed
    def run_inference(self, model_name: str, *args, **kwargs) -> Any:
        """
        Run inference on a model with automatic loading.

        Args:
            model_name: Model to use
            *args, **kwargs: Passed to model's inference method

        Returns:
            Model output
        """
        model = self.get_model(model_name)
        if not model:
            loaded = self.load_model(model_name)
            if not loaded:
                logger.warning(f"⚠ Cannot run {model_name}, returning None")
                return None
            model = self.get_model(model_name)

        try:
            if hasattr(model, 'process'):
                return model.process(*args, **kwargs)
            elif hasattr(model, 'analyze'):
                return model.analyze(*args, **kwargs)
            elif hasattr(model, '__call__'):
                return model(*args, **kwargs)
            else:
                logger.error(f"✗ Model {model_name} has no inference method")
                return None
        except Exception as e:
            logger.error(f"✗ Inference error ({model_name}): {e}")
            return None

    @property
    def memory_usage_mb(self) -> float:
        """Total memory used by loaded models."""
        return sum(m.memory_mb for m in self.models.values() if m.status == "loaded")

    @property
    def memory_budget_mb(self) -> float:
        """Total memory budget."""
        return self.max_memory_gb * 1024
