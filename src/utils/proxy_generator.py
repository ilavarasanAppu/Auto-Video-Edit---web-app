"""
Antigravity Proxy Generator — Low-resolution proxy creation for editing.

Generates 480p proxy files for efficient editing on low-end devices,
with background processing and progress reporting.
"""

import os
import subprocess
import json
from pathlib import Path
from typing import Optional, Dict, Callable

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.proxy")


class ProxyGenerator:
    """
    Generates low-resolution proxy files for efficient editing.
    """

    def __init__(self):
        config = get_config()
        self.resolution = config.get("proxy.resolution", "854x480")
        self.codec = config.get("proxy.codec", "libx264")
        self.preset = config.get("proxy.preset", "ultrafast")
        self.crf = config.get("proxy.crf", 28)
        self.enabled = config.get("proxy.enabled", True)

    @timed
    def generate_proxy(
        self,
        input_path: str,
        output_dir: str,
        progress_callback: Optional[Callable] = None,
    ) -> Optional[str]:
        """
        Generate a proxy file from the input video.

        Args:
            input_path: Path to source video
            output_dir: Directory for proxy output
            progress_callback: Optional callback(progress_pct: float)

        Returns:
            Path to proxy file, or None on failure
        """
        if not self.enabled:
            logger.info("Proxy generation disabled, using original")
            return input_path

        input_file = Path(input_path)
        if not input_file.exists():
            logger.error(f"✗ Input file not found: {input_path}")
            return None

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        proxy_file = output_path / f"{input_file.stem}_proxy.mp4"

        if proxy_file.exists():
            logger.info(f"✓ Proxy already exists: {proxy_file}")
            return str(proxy_file)

        # Get video duration for progress calculation
        duration = self._get_duration(input_path)

        # Build FFmpeg command
        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_file),
            "-vf", f"scale={self.resolution}",
            "-c:v", self.codec,
            "-preset", self.preset,
            "-crf", str(self.crf),
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            "-progress", "pipe:1",
            str(proxy_file),
        ]

        try:
            logger.info(f"⏳ Generating proxy: {input_file.name} → {self.resolution}")
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
            )

            # Monitor progress
            if progress_callback and duration > 0:
                for line in process.stdout:
                    if line.startswith("out_time_ms="):
                        try:
                            time_ms = int(line.split("=")[1].strip())
                            progress = min(100, (time_ms / 1_000_000) / duration * 100)
                            progress_callback(progress)
                        except (ValueError, ZeroDivisionError):
                            pass

            process.wait()

            if process.returncode == 0:
                size_mb = proxy_file.stat().st_size / (1024 * 1024)
                logger.info(f"✓ Proxy generated: {proxy_file.name} ({size_mb:.1f} MB)")
                return str(proxy_file)
            else:
                stderr = process.stderr.read() if process.stderr else ""
                logger.error(f"✗ FFmpeg error: {stderr[:500]}")
                return None

        except FileNotFoundError:
            logger.error("✗ FFmpeg not found. Please install FFmpeg and add it to PATH.")
            return None
        except Exception as e:
            logger.error(f"✗ Proxy generation failed: {e}")
            return None

    def generate_thumbnail(
        self,
        input_path: str,
        output_dir: str,
        timestamp: float = 1.0,
        size: str = "320x180",
    ) -> Optional[str]:
        """
        Generate a thumbnail image from a video.

        Args:
            input_path: Path to source video
            output_dir: Directory for thumbnail output
            timestamp: Time in seconds to capture
            size: Thumbnail dimensions

        Returns:
            Path to thumbnail file
        """
        input_file = Path(input_path)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        thumb_file = output_path / f"{input_file.stem}_thumb.jpg"

        cmd = [
            "ffmpeg", "-y",
            "-ss", str(timestamp),
            "-i", str(input_file),
            "-vframes", "1",
            "-vf", f"scale={size}",
            "-q:v", "2",
            str(thumb_file),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0 and thumb_file.exists():
                logger.info(f"✓ Thumbnail generated: {thumb_file.name}")
                return str(thumb_file)
        except Exception as e:
            logger.warning(f"⚠ Thumbnail generation failed: {e}")

        return None

    def _get_duration(self, input_path: str) -> float:
        """Get video duration in seconds using ffprobe."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            str(input_path),
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                info = json.loads(result.stdout)
                return float(info.get("format", {}).get("duration", 0))
        except Exception:
            pass
        return 0.0

    def get_video_info(self, input_path: str) -> Dict:
        """
        Extract video metadata using ffprobe.

        Returns:
            Dict with format, duration, resolution, fps, codec, audio info
        """
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", "-show_streams",
            str(input_path),
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                fmt = data.get("format", {})
                video_stream = next(
                    (s for s in data.get("streams", []) if s.get("codec_type") == "video"),
                    {},
                )
                audio_stream = next(
                    (s for s in data.get("streams", []) if s.get("codec_type") == "audio"),
                    {},
                )
                return {
                    "duration": float(fmt.get("duration", 0)),
                    "size": int(fmt.get("size", 0)),
                    "format": fmt.get("format_name", "unknown"),
                    "bitrate": int(fmt.get("bit_rate", 0)),
                    "width": int(video_stream.get("width", 0)),
                    "height": int(video_stream.get("height", 0)),
                    "fps": eval(video_stream.get("r_frame_rate", "0/1")) if "/" in video_stream.get("r_frame_rate", "") else float(video_stream.get("r_frame_rate", 0)),
                    "video_codec": video_stream.get("codec_name", "unknown"),
                    "audio_codec": audio_stream.get("codec_name", "unknown"),
                    "audio_channels": int(audio_stream.get("channels", 0)),
                    "audio_sample_rate": int(audio_stream.get("sample_rate", 0)),
                }
        except Exception as e:
            logger.warning(f"⚠ Failed to get video info: {e}")

        return {
            "duration": 0, "size": 0, "format": "unknown", "bitrate": 0,
            "width": 0, "height": 0, "fps": 0, "video_codec": "unknown",
            "audio_codec": "unknown", "audio_channels": 0, "audio_sample_rate": 0,
        }
