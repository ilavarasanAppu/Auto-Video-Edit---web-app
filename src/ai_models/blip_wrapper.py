"""
Antigravity BLIP Wrapper — Image captioning with mock mode.
"""

import random
from typing import List, Optional
from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.blip")


class BLIPWrapper:
    """BLIP image captioning wrapper with mock mode."""

    def __init__(self):
        config = get_config()
        self.mock_mode = config.is_mock_mode
        self.model_id = config.get("ai.models.blip.model", "Salesforce/blip-image-captioning-base")
        self.model = None
        self.processor = None

        if not self.mock_mode:
            self._load_model()
        else:
            logger.info("🔧 BLIP running in MOCK mode")

    def _load_model(self):
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            from PIL import Image
            self.processor = BlipProcessor.from_pretrained(self.model_id)
            self.model = BlipForConditionalGeneration.from_pretrained(self.model_id)
            self.Image = Image
            logger.info(f"✓ BLIP model loaded: {self.model_id}")
        except ImportError:
            logger.warning("⚠ transformers not installed, falling back to mock")
            self.mock_mode = True
        except Exception as e:
            logger.error(f"✗ BLIP load failed: {e}")
            self.mock_mode = True

    @timed
    def caption(self, image_path: str) -> str:
        """Generate caption for a single image."""
        if self.mock_mode:
            return self._mock_caption()

        try:
            image = self.Image.open(image_path).convert("RGB")
            inputs = self.processor(image, return_tensors="pt")
            out = self.model.generate(**inputs, max_new_tokens=50)
            caption = self.processor.decode(out[0], skip_special_tokens=True)
            return caption
        except Exception as e:
            logger.error(f"✗ Caption error: {e}")
            return self._mock_caption()

    @timed
    def caption_batch(self, image_paths: List[str]) -> List[str]:
        """Generate captions for multiple images."""
        return [self.caption(p) for p in image_paths]

    def process(self, image_path: str, **kwargs) -> str:
        """Alias for orchestrator compatibility."""
        return self.caption(image_path)

    def _mock_caption(self) -> str:
        captions = [
            "a person sitting at a desk talking to the camera",
            "a close-up shot of someone explaining a concept with hand gestures",
            "a wide shot of a modern office space with natural lighting",
            "a person looking at a computer screen showing data and charts",
            "an outdoor scene with a person walking through a city street",
            "a well-lit studio setup with professional recording equipment",
            "a group of people having a discussion around a conference table",
            "a screen recording showing a software application in use",
            "a creative workspace with art supplies and a drawing tablet",
            "a presentation slide displayed on a large monitor",
        ]
        return random.choice(captions)
