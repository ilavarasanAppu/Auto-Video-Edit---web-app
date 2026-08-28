"""
Antigravity YOLO Wrapper — Object detection with mock mode.
"""

import random
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.yolo")


@dataclass
class Detection:
    """A single object detection result."""
    label: str
    confidence: float
    bbox: List[float] = field(default_factory=list)  # [x1, y1, x2, y2]
    frame_idx: int = 0
    timestamp: float = 0.0


class YOLOWrapper:
    """YOLOv8 object detection wrapper with mock mode."""

    def __init__(self):
        config = get_config()
        self.mock_mode = config.is_mock_mode
        self.model_name = config.get("ai.models.yolo.model", "yolov8n")
        self.confidence = config.get("ai.models.yolo.confidence", 0.5)
        self.model = None

        if not self.mock_mode:
            self._load_model()
        else:
            logger.info(f"🔧 YOLO running in MOCK mode")

    def _load_model(self):
        try:
            from ultralytics import YOLO
            self.model = YOLO(f"{self.model_name}.pt")
            logger.info(f"✓ YOLO model loaded: {self.model_name}")
        except ImportError:
            logger.warning("⚠ ultralytics not installed, falling back to mock")
            self.mock_mode = True
        except Exception as e:
            logger.error(f"✗ YOLO load failed: {e}")
            self.mock_mode = True

    @timed
    def detect(self, image_path: str) -> List[Detection]:
        """Detect objects in a single image."""
        if self.mock_mode:
            return self._mock_detect(image_path)

        try:
            results = self.model(image_path, conf=self.confidence, verbose=False)
            detections = []
            for r in results:
                for box in r.boxes:
                    detections.append(Detection(
                        label=r.names[int(box.cls[0])],
                        confidence=float(box.conf[0]),
                        bbox=box.xyxy[0].tolist(),
                    ))
            return detections
        except Exception as e:
            logger.error(f"✗ Detection error: {e}")
            return self._mock_detect(image_path)

    @timed
    def detect_batch(self, image_paths: List[str], fps: float = 1.0) -> Dict[int, List[Detection]]:
        """Detect objects across multiple frames."""
        results = {}
        for i, path in enumerate(image_paths):
            detections = self.detect(path)
            for d in detections:
                d.frame_idx = i
                d.timestamp = i / fps
            results[i] = detections
        return results

    def process(self, image_path: str, **kwargs) -> List[Detection]:
        """Alias for orchestrator compatibility."""
        return self.detect(image_path)

    def _mock_detect(self, image_path: str) -> List[Detection]:
        """Generate mock detections."""
        objects = ["person", "laptop", "chair", "table", "cup", "phone",
                   "book", "monitor", "keyboard", "mouse", "microphone", "camera"]
        n = random.randint(1, 4)
        return [
            Detection(
                label=random.choice(objects),
                confidence=round(random.uniform(0.6, 0.98), 2),
                bbox=[random.randint(50, 400), random.randint(50, 300),
                      random.randint(401, 800), random.randint(301, 600)],
            )
            for _ in range(n)
        ]
