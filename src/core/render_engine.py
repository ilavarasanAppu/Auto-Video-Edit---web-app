"""
Antigravity Render Engine — Video export and rendering system.

Handles multi-format export, platform presets, multi-pass encoding,
progress reporting, and checkpoint/resume capability.
"""

import subprocess
import json
import os
import time
from pathlib import Path
from typing import Dict, Optional, Callable, List
from dataclasses import dataclass, field

from src.core.edit_decision import EditDecisionList
from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.render")


@dataclass
class RenderJob:
    """Represents a render/export job."""
    job_id: str
    input_path: str
    output_path: str
    status: str = "pending"  # pending, rendering, completed, failed, cancelled
    progress: float = 0.0
    start_time: float = 0.0
    end_time: float = 0.0
    error: Optional[str] = None
    settings: Dict = field(default_factory=dict)

    @property
    def elapsed(self) -> float:
        if self.start_time == 0:
            return 0
        end = self.end_time or time.time()
        return end - self.start_time

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "input_path": self.input_path,
            "output_path": self.output_path,
            "status": self.status,
            "progress": self.progress,
            "elapsed_seconds": self.elapsed,
            "error": self.error,
            "settings": self.settings,
        }


# Platform presets
PLATFORM_PRESETS = {
    "youtube": {
        "resolution": "1920x1080",
        "fps": 24,
        "aspect_ratio": "16:9",
        "bitrate": "10M",
        "audio_bitrate": "192k",
        "codec": "libx264",
        "preset": "medium",
        "crf": 18,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
    "youtube_4k": {
        "resolution": "3840x2160",
        "fps": 24,
        "aspect_ratio": "16:9",
        "bitrate": "50M",
        "audio_bitrate": "320k",
        "codec": "libx264",
        "preset": "slow",
        "crf": 16,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
    "tiktok": {
        "resolution": "1080x1920",
        "fps": 60,
        "aspect_ratio": "9:16",
        "bitrate": "8M",
        "audio_bitrate": "192k",
        "codec": "libx264",
        "preset": "medium",
        "crf": 20,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
    "instagram_reels": {
        "resolution": "1080x1920",
        "fps": 30,
        "aspect_ratio": "9:16",
        "bitrate": "8M",
        "audio_bitrate": "192k",
        "codec": "libx264",
        "preset": "medium",
        "crf": 20,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
    "instagram_post": {
        "resolution": "1080x1350",
        "fps": 30,
        "aspect_ratio": "4:5",
        "bitrate": "8M",
        "audio_bitrate": "192k",
        "codec": "libx264",
        "preset": "medium",
        "crf": 20,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
    "documentary": {
        "resolution": "3840x2160",
        "fps": 24,
        "aspect_ratio": "16:9",
        "bitrate": "50M",
        "audio_bitrate": "320k",
        "codec": "libx264",
        "preset": "slow",
        "crf": 14,
        "audio_lufs": -23,
        "pixel_format": "yuv420p10le",
    },
    "twitter": {
        "resolution": "1280x720",
        "fps": 30,
        "aspect_ratio": "16:9",
        "bitrate": "5M",
        "audio_bitrate": "128k",
        "codec": "libx264",
        "preset": "fast",
        "crf": 22,
        "audio_lufs": -14,
        "pixel_format": "yuv420p",
    },
}


class RenderEngine:
    """
    Video rendering and export engine.
    Handles encoding, platform-specific presets, and progress tracking.
    """

    def __init__(self):
        config = get_config()
        self.temp_dir = config.get("system.temp_dir", "./temp")
        self.output_dir = config.get("system.output_dir", "./output")
        self.hw_accel = config.get("editing.export.hardware_accel", "auto")
        self.default_codec = config.get("editing.export.codecs.h264", "libx264")
        self.audio_codec = config.get("editing.export.audio_codec", "aac")
        self.audio_bitrate = config.get("editing.export.audio_bitrate", "192k")

        Path(self.temp_dir).mkdir(parents=True, exist_ok=True)
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)

        self.active_jobs: Dict[str, RenderJob] = {}

    def get_platform_preset(self, platform: str) -> Dict:
        """Get render preset for a platform."""
        return PLATFORM_PRESETS.get(platform, PLATFORM_PRESETS["youtube"]).copy()

    def list_presets(self) -> Dict[str, Dict]:
        """List all available platform presets."""
        return {k: v.copy() for k, v in PLATFORM_PRESETS.items()}

    @timed
    def render(
        self,
        input_path: str,
        output_path: str,
        settings: Optional[Dict] = None,
        platform: Optional[str] = None,
        progress_callback: Optional[Callable] = None,
    ) -> RenderJob:
        """
        Render/export a video with specified settings.

        Args:
            input_path: Source video path
            output_path: Output file path
            settings: Custom render settings (overrides platform preset)
            platform: Platform preset name
            progress_callback: Callback(progress: float) for progress updates

        Returns:
            RenderJob with status and details
        """
        import uuid as _uuid
        job_id = str(_uuid.uuid4())[:8]

        # Build settings from platform preset + overrides
        render_settings = self.get_platform_preset(platform or "youtube")
        if settings:
            render_settings.update(settings)

        job = RenderJob(
            job_id=job_id,
            input_path=input_path,
            output_path=output_path,
            settings=render_settings,
        )
        self.active_jobs[job_id] = job

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Get input duration for progress
        duration = self._get_duration(input_path)

        # Build FFmpeg command
        cmd = self._build_render_command(input_path, output_path, render_settings)

        job.status = "rendering"
        job.start_time = time.time()

        try:
            logger.info(f"⏳ Rendering: {Path(input_path).name} → {Path(output_path).name}")
            logger.info(f"   Settings: {render_settings.get('resolution', '?')} @ {render_settings.get('fps', '?')}fps")

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
            )

            # Monitor progress
            if duration > 0:
                for line in process.stdout:
                    if line.startswith("out_time_ms="):
                        try:
                            time_ms = int(line.split("=")[1].strip())
                            progress = min(100, (time_ms / 1_000_000) / duration * 100)
                            job.progress = progress
                            if progress_callback:
                                progress_callback(progress)
                        except (ValueError, ZeroDivisionError):
                            pass

            process.wait()

            if process.returncode == 0:
                job.status = "completed"
                job.progress = 100.0
                job.end_time = time.time()
                size_mb = Path(output_path).stat().st_size / (1024 * 1024)
                logger.info(
                    f"✓ Render complete: {Path(output_path).name} "
                    f"({size_mb:.1f} MB, {job.elapsed:.1f}s)"
                )
            else:
                stderr = process.stderr.read() if process.stderr else ""
                job.status = "failed"
                job.error = stderr[:500]
                job.end_time = time.time()
                logger.error(f"✗ Render failed: {stderr[:300]}")

        except FileNotFoundError:
            job.status = "failed"
            job.error = "FFmpeg not found"
            job.end_time = time.time()
            logger.error("✗ FFmpeg not found. Install FFmpeg and add to PATH.")

        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            job.end_time = time.time()
            logger.error(f"✗ Render error: {e}")

        return job

    def _build_render_command(
        self, input_path: str, output_path: str, settings: Dict
    ) -> List[str]:
        """Build FFmpeg render command from settings."""
        codec = settings.get("codec", self.default_codec)

        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
        ]

        # Video filters
        filters = []
        resolution = settings.get("resolution", "1920x1080")
        w, h = resolution.split("x")
        filters.append(f"scale={w}:{h}:force_original_aspect_ratio=decrease")
        filters.append(f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
        fps = settings.get("fps", 30)
        filters.append(f"fps={fps}")

        if filters:
            cmd.extend(["-vf", ",".join(filters)])

        # Video codec
        cmd.extend(["-c:v", codec])

        if "crf" in settings:
            cmd.extend(["-crf", str(settings["crf"])])

        if "preset" in settings:
            cmd.extend(["-preset", settings["preset"]])

        if "bitrate" in settings:
            cmd.extend(["-maxrate", settings["bitrate"], "-bufsize", settings["bitrate"]])

        if "pixel_format" in settings:
            cmd.extend(["-pix_fmt", settings["pixel_format"]])

        # Audio
        audio_bitrate = settings.get("audio_bitrate", self.audio_bitrate)
        cmd.extend([
            "-c:a", self.audio_codec,
            "-b:a", audio_bitrate,
        ])

        # LUFS normalization
        if "audio_lufs" in settings:
            lufs = settings["audio_lufs"]
            cmd.extend(["-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11"])

        # Faststart for streaming
        cmd.extend(["-movflags", "+faststart"])

        # Progress output
        cmd.extend(["-progress", "pipe:1"])

        cmd.append(output_path)

        return cmd

    def _get_duration(self, input_path: str) -> float:
        """Get video duration via ffprobe."""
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

    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """Get render job status."""
        job = self.active_jobs.get(job_id)
        return job.to_dict() if job else None

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a render job."""
        job = self.active_jobs.get(job_id)
        if job and job.status == "rendering":
            job.status = "cancelled"
            job.end_time = time.time()
            logger.info(f"✓ Job cancelled: {job_id}")
            return True
        return False

    def list_jobs(self) -> List[Dict]:
        """List all render jobs."""
        return [j.to_dict() for j in self.active_jobs.values()]

    def cleanup(self):
        """Clean up temporary files."""
        temp_path = Path(self.temp_dir)
        if temp_path.exists():
            for f in temp_path.glob("*"):
                try:
                    if f.is_file():
                        f.unlink()
                except Exception:
                    pass
            logger.info("✓ Temp files cleaned up")
