"""
Antigravity Config Manager — YAML configuration loader with environment overrides.

Loads config.yaml, supports runtime updates, performance profile management,
and environment variable overrides (ANTIGRAVITY_* prefix).
"""

import os
import yaml
from pathlib import Path
from typing import Any, Optional
from copy import deepcopy

from src.utils.logger import get_logger

logger = get_logger("antigravity.config")

# ── Default configuration ───────────────────────────────────────────────
DEFAULT_CONFIG = {
    "system": {
        "app_name": "Antigravity",
        "version": "1.0.0",
        "mode": "auto",
        "performance_profile": "low_end",
        "temp_dir": "./temp",
        "output_dir": "./output",
        "max_memory_gb": 4,
        "max_threads": 4,
        "log_level": "INFO",
        "log_file": "./logs/antigravity.log",
        "database": "sqlite:///./data/antigravity.db",
        "mock_mode": True,
    },
    "ai": {
        "local_priority": True,
        "mock_mode": True,
        "models": {
            "whisper": {"size": "tiny", "language": "auto", "device": "cpu", "compute_type": "int8"},
            "yolo": {"model": "yolov8n", "confidence": 0.5, "iou_threshold": 0.45, "device": "cpu"},
            "scene_detection": {"threshold": 0.6, "min_scene_length": 1.0, "method": "content_aware"},
            "blip": {"model": "Salesforce/blip-image-captioning-base", "device": "cpu"},
            "sentiment": {"model": "distilbert-base-uncased-finetuned-sst-2-english", "device": "cpu"},
        },
        "cloud": {
            "enabled": False,
            "provider": "openai",
            "api_key": "",
            "fallback_on_local_fail": True,
        },
    },
    "editing": {
        "defaults": {"platform": "youtube", "resolution": "1080p", "fps": 30, "aspect_ratio": "16:9"},
        "pacing": {
            "base_duration": 3.0,
            "platform_multipliers": {"tiktok": 0.6, "reels": 0.6, "youtube": 1.0, "documentary": 1.5},
        },
        "auto_settings": {
            "remove_silence": True,
            "silence_threshold_db": -40,
            "silence_min_duration": 0.4,
            "min_clip_duration": 2.0,
            "add_b_roll": True,
            "auto_color": True,
            "auto_music": False,
        },
        "transitions": {"default_type": "crossfade", "default_duration": 0.4, "easing": "ease_in_out"},
        "export": {
            "formats": ["mp4", "mov"],
            "codecs": {"h264": "libx264", "h265": "libx265"},
            "hardware_accel": "auto",
            "audio_codec": "aac",
            "audio_bitrate": "192k",
        },
    },
    "proxy": {"enabled": True, "resolution": "854x480", "codec": "libx264", "preset": "ultrafast", "crf": 28},
    "plugins": {
        "after_effects": {"enabled": False, "path": ""},
        "davinci_resolve": {"enabled": False, "path": ""},
        "blender": {"enabled": False, "path": ""},
    },
    "ui": {"theme": "dark", "language": "en", "auto_save": True, "auto_save_interval": 300},
}


class ConfigManager:
    """
    Manages application configuration with YAML loading, environment overrides,
    and runtime updates.
    """

    _instance: Optional["ConfigManager"] = None
    _config: dict = {}

    def __new__(cls, *args, **kwargs):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config_path: Optional[str] = None):
        if self._config:
            return
        self._config_path = config_path or self._find_config()
        self.load()

    def _find_config(self) -> str:
        """Find config.yaml in common locations."""
        search_paths = [
            Path("config.yaml"),
            Path("../config.yaml"),
            Path(__file__).parent.parent.parent / "config.yaml",
        ]
        for path in search_paths:
            if path.exists():
                return str(path.resolve())
        return str(Path("config.yaml"))

    def load(self) -> dict:
        """Load configuration from YAML file with defaults fallback."""
        self._config = deepcopy(DEFAULT_CONFIG)

        config_path = Path(self._config_path)
        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    file_config = yaml.safe_load(f) or {}
                self._deep_merge(self._config, file_config)
                logger.info(f"✓ Configuration loaded from {config_path}")
            except Exception as e:
                logger.warning(f"⚠ Failed to load config from {config_path}: {e}")
                logger.info("Using default configuration")
        else:
            logger.info("No config.yaml found, using defaults")

        # Apply environment variable overrides
        self._apply_env_overrides()

        # Ensure directories exist
        self._ensure_dirs()

        return self._config

    def _deep_merge(self, base: dict, override: dict):
        """Deep merge override into base dict."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _apply_env_overrides(self):
        """Apply ANTIGRAVITY_* environment variable overrides."""
        prefix = "ANTIGRAVITY_"
        for key, value in os.environ.items():
            if key.startswith(prefix):
                config_key = key[len(prefix):].lower()
                parts = config_key.split("__")
                self._set_nested(self._config, parts, value)

    def _set_nested(self, d: dict, keys: list, value: str):
        """Set a nested dict value from a list of keys."""
        for key in keys[:-1]:
            d = d.setdefault(key, {})
        # Try to preserve type
        old_val = d.get(keys[-1])
        if isinstance(old_val, bool):
            d[keys[-1]] = value.lower() in ("true", "1", "yes")
        elif isinstance(old_val, int):
            try:
                d[keys[-1]] = int(value)
            except ValueError:
                d[keys[-1]] = value
        elif isinstance(old_val, float):
            try:
                d[keys[-1]] = float(value)
            except ValueError:
                d[keys[-1]] = value
        else:
            d[keys[-1]] = value

    def _ensure_dirs(self):
        """Create required directories."""
        dirs = [
            self.get("system.temp_dir", "./temp"),
            self.get("system.output_dir", "./output"),
            os.path.dirname(self.get("system.log_file", "./logs/antigravity.log")),
        ]
        for d in dirs:
            Path(d).mkdir(parents=True, exist_ok=True)

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get a config value by dot-separated key path.

        Example: config.get("ai.models.whisper.size") → "tiny"
        """
        keys = key_path.split(".")
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

    def set(self, key_path: str, value: Any):
        """Set a config value by dot-separated key path at runtime."""
        keys = key_path.split(".")
        d = self._config
        for key in keys[:-1]:
            d = d.setdefault(key, {})
        d[keys[-1]] = value
        logger.debug(f"Config updated: {key_path} = {value}")

    def save(self):
        """Save current configuration to YAML file."""
        config_path = Path(self._config_path)
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                yaml.dump(self._config, f, default_flow_style=False, sort_keys=False)
            logger.info(f"✓ Configuration saved to {config_path}")
        except Exception as e:
            logger.error(f"✗ Failed to save config: {e}")

    @property
    def is_mock_mode(self) -> bool:
        """Check if the system is in mock mode."""
        return self.get("system.mock_mode", True) or self.get("ai.mock_mode", True)

    @property
    def performance_profile(self) -> str:
        """Get current performance profile."""
        return self.get("system.performance_profile", "low_end")

    @property
    def all(self) -> dict:
        """Return full configuration as a dict."""
        return deepcopy(self._config)

    def reset(self):
        """Reset to default configuration."""
        self._config = deepcopy(DEFAULT_CONFIG)
        logger.info("Configuration reset to defaults")

    @classmethod
    def clear_instance(cls):
        """Clear singleton instance (for testing)."""
        cls._instance = None
        cls._config = {}


# ── Convenience function ────────────────────────────────────────────────
def get_config(config_path: Optional[str] = None) -> ConfigManager:
    """Get or create the global ConfigManager instance."""
    return ConfigManager(config_path)
