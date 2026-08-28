"""
Antigravity Video Engine — FFmpeg wrapper for video manipulation.

Provides high-level video operations: loading, splitting, concatenation,
transcoding, filter chains, and hardware acceleration detection.
All operations run through FFmpeg for maximum compatibility.
"""

import subprocess
import json
import os
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.video")


@dataclass
class VideoClip:
    """Represents a segment of video with metadata."""
    source_path: str
    start_time: float
    end_time: float
    clip_id: str = ""
    label: str = ""
    filters: List[str] = field(default_factory=list)
    transition_in: Optional[str] = None
    transition_out: Optional[str] = None
    speed: float = 1.0

    @property
    def duration(self) -> float:
        return (self.end_time - self.start_time) / self.speed


@dataclass
class VideoTrack:
    """A sequence of clips forming a video track."""
    track_id: str
    clips: List[VideoClip] = field(default_factory=list)
    track_type: str = "video"  # video / audio / effects

    @property
    def duration(self) -> float:
        return sum(c.duration for c in self.clips)


class VideoEngine:
    """
    FFmpeg-based video processing engine.
    Handles all video I/O, transformations, and encoding operations.
    """

    def __init__(self):
        config = get_config()
        self.temp_dir = config.get("system.temp_dir", "./temp")
        self.hw_accel = config.get("editing.export.hardware_accel", "auto")
        self.default_codec = config.get("editing.export.codecs.h264", "libx264")
        Path(self.temp_dir).mkdir(parents=True, exist_ok=True)

        # Detect hardware acceleration
        self._hw_encoder = self._detect_hw_encoder()

    def _detect_hw_encoder(self) -> Optional[str]:
        """Detect available hardware encoder."""
        if self.hw_accel == "none":
            return None

        encoders = {
            "nvenc": "h264_nvenc",
            "amf": "h264_amf",
            "qsv": "h264_qsv",
        }

        if self.hw_accel in encoders:
            if self._test_encoder(encoders[self.hw_accel]):
                logger.info(f"✓ Hardware encoder: {encoders[self.hw_accel]}")
                return encoders[self.hw_accel]
            return None

        # Auto-detect
        for name, encoder in encoders.items():
            if self._test_encoder(encoder):
                logger.info(f"✓ Auto-detected hardware encoder: {encoder}")
                return encoder

        logger.info("ℹ No hardware encoder available, using CPU")
        return None

    def _test_encoder(self, encoder: str) -> bool:
        """Test if an encoder is available."""
        try:
            result = subprocess.run(
                ["ffmpeg", "-encoders"],
                capture_output=True, text=True, timeout=10,
            )
            return encoder in result.stdout
        except Exception:
            return False

    def get_encoder(self) -> str:
        """Get the best available encoder."""
        return self._hw_encoder or self.default_codec

    @timed
    def extract_frames(
        self,
        input_path: str,
        output_dir: str,
        fps: float = 1.0,
        start: float = 0,
        end: Optional[float] = None,
        quality: int = 2,
    ) -> List[str]:
        """
        Extract frames from video at specified FPS.

        Args:
            input_path: Source video path
            output_dir: Directory for frame images
            fps: Frames per second to extract
            start: Start time in seconds
            end: End time in seconds (None = full video)
            quality: JPEG quality (2=best, 31=worst)

        Returns:
            List of extracted frame paths
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        pattern = os.path.join(output_dir, "frame_%06d.jpg")

        cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", input_path]
        if end:
            cmd.extend(["-t", str(end - start)])
        cmd.extend(["-vf", f"fps={fps}", "-q:v", str(quality), pattern])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                frames = sorted(Path(output_dir).glob("frame_*.jpg"))
                logger.info(f"✓ Extracted {len(frames)} frames at {fps} FPS")
                return [str(f) for f in frames]
            else:
                logger.error(f"✗ Frame extraction failed: {result.stderr[:300]}")
        except Exception as e:
            logger.error(f"✗ Frame extraction error: {e}")

        return []

    @timed
    def split_video(
        self,
        input_path: str,
        output_dir: str,
        segments: List[Tuple[float, float]],
    ) -> List[str]:
        """
        Split video into segments at specified time ranges.

        Args:
            input_path: Source video path
            output_dir: Directory for segments
            segments: List of (start_time, end_time) tuples

        Returns:
            List of segment file paths
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        output_paths = []

        for i, (start, end) in enumerate(segments):
            output_file = os.path.join(output_dir, f"segment_{i:04d}.mp4")
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(start),
                "-i", input_path,
                "-t", str(end - start),
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                output_file,
            ]
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                if result.returncode == 0:
                    output_paths.append(output_file)
                else:
                    logger.warning(f"⚠ Failed to extract segment {i}: {result.stderr[:200]}")
            except Exception as e:
                logger.warning(f"⚠ Segment {i} error: {e}")

        logger.info(f"✓ Split into {len(output_paths)} segments")
        return output_paths

    @timed
    def concatenate(
        self,
        input_paths: List[str],
        output_path: str,
        transition: Optional[str] = None,
        transition_duration: float = 0.5,
    ) -> Optional[str]:
        """
        Concatenate multiple video files.

        Args:
            input_paths: List of video file paths
            output_path: Output file path
            transition: Transition type (None, 'crossfade', 'fade')
            transition_duration: Transition duration in seconds

        Returns:
            Output file path or None on failure
        """
        if not input_paths:
            return None

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        if transition == "crossfade" and len(input_paths) > 1:
            return self._concat_with_crossfade(input_paths, output_path, transition_duration)

        # Simple concat using concat demuxer
        concat_file = os.path.join(self.temp_dir, "concat_list.txt")
        with open(concat_file, "w") as f:
            for path in input_paths:
                f.write(f"file '{os.path.abspath(path)}'\n")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", concat_file,
            "-c", "copy",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if result.returncode == 0:
                logger.info(f"✓ Concatenated {len(input_paths)} files → {output_path}")
                return output_path
            else:
                logger.error(f"✗ Concat failed: {result.stderr[:300]}")
        except Exception as e:
            logger.error(f"✗ Concat error: {e}")

        return None

    def _concat_with_crossfade(
        self, input_paths: List[str], output_path: str, duration: float
    ) -> Optional[str]:
        """Concatenate with crossfade transitions using FFmpeg filter_complex."""
        n = len(input_paths)
        inputs = []
        for p in input_paths:
            inputs.extend(["-i", p])

        # Build xfade filter chain
        filter_parts = []
        if n == 2:
            filter_parts.append(
                f"[0:v][1:v]xfade=transition=fade:duration={duration}:offset=0[outv];"
                f"[0:a][1:a]acrossfade=d={duration}[outa]"
            )
        else:
            # For 3+ inputs, chain xfade filters
            prev = "0:v"
            for i in range(1, n):
                out = f"v{i}" if i < n - 1 else "outv"
                filter_parts.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={duration}:offset=0[{out}]")
                prev = out
            # Audio crossfade chain
            prev_a = "0:a"
            for i in range(1, n):
                out_a = f"a{i}" if i < n - 1 else "outa"
                filter_parts.append(f"[{prev_a}][{i}:a]acrossfade=d={duration}[{out_a}]")
                prev_a = out_a

        filter_complex = ";".join(filter_parts)
        cmd = ["ffmpeg", "-y"] + inputs + [
            "-filter_complex", filter_complex,
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", self.get_encoder(),
            "-c:a", "aac",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if result.returncode == 0:
                return output_path
        except Exception as e:
            logger.error(f"✗ Crossfade concat error: {e}")
        return None

    @timed
    def apply_filter(
        self,
        input_path: str,
        output_path: str,
        video_filter: str,
        audio_filter: Optional[str] = None,
    ) -> Optional[str]:
        """
        Apply FFmpeg filter to video.

        Args:
            input_path: Source video
            output_path: Output path
            video_filter: FFmpeg video filter string
            audio_filter: Optional audio filter string

        Returns:
            Output path or None on failure
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", video_filter,
        ]
        if audio_filter:
            cmd.extend(["-af", audio_filter])
        cmd.extend(["-c:v", self.get_encoder(), "-c:a", "aac", output_path])

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if result.returncode == 0:
                logger.info(f"✓ Filter applied: {video_filter}")
                return output_path
        except Exception as e:
            logger.error(f"✗ Filter error: {e}")
        return None

    @timed
    def add_text_overlay(
        self,
        input_path: str,
        output_path: str,
        text: str,
        font_size: int = 48,
        color: str = "white",
        position: str = "center",
        start_time: float = 0,
        end_time: Optional[float] = None,
        font: str = "Arial",
    ) -> Optional[str]:
        """Add text overlay to video."""
        x, y = {
            "center": ("(w-text_w)/2", "(h-text_h)/2"),
            "bottom": ("(w-text_w)/2", "h-text_h-40"),
            "top": ("(w-text_w)/2", "40"),
            "lower_third": ("40", "h-text_h-80"),
        }.get(position, ("(w-text_w)/2", "(h-text_h)/2"))

        # Escape special characters for FFmpeg drawtext
        escaped_text = text.replace("'", "'\\''").replace(":", "\\:")

        filter_str = (
            f"drawtext=text='{escaped_text}':fontsize={font_size}:fontcolor={color}"
            f":x={x}:y={y}:font='{font}'"
        )

        if end_time:
            filter_str += f":enable='between(t,{start_time},{end_time})'"
        elif start_time > 0:
            filter_str += f":enable='gte(t,{start_time})'"

        return self.apply_filter(input_path, output_path, filter_str)

    @timed
    def change_speed(
        self,
        input_path: str,
        output_path: str,
        speed: float = 1.0,
    ) -> Optional[str]:
        """Change video playback speed."""
        video_filter = f"setpts={1/speed}*PTS"
        audio_filter = f"atempo={speed}" if 0.5 <= speed <= 2.0 else None
        return self.apply_filter(input_path, output_path, video_filter, audio_filter)

    @timed
    def crop_to_aspect(
        self,
        input_path: str,
        output_path: str,
        aspect: str = "9:16",
    ) -> Optional[str]:
        """Crop video to a target aspect ratio."""
        w, h = map(int, aspect.split(":"))
        filter_str = f"crop=ih*{w}/{h}:ih"
        return self.apply_filter(input_path, output_path, filter_str)

    @timed
    def extract_audio(
        self,
        input_path: str,
        output_path: str,
        format: str = "wav",
    ) -> Optional[str]:
        """Extract audio track from video."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vn",
            "-acodec", "pcm_s16le" if format == "wav" else "aac",
            "-ar", "16000",
            output_path,
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                logger.info(f"✓ Audio extracted: {output_path}")
                return output_path
        except Exception as e:
            logger.error(f"✗ Audio extraction error: {e}")
        return None

    def get_video_info(self, input_path: str) -> Dict:
        """Get detailed video information via ffprobe."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", "-show_streams",
            str(input_path),
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return json.loads(result.stdout)
        except Exception as e:
            logger.warning(f"⚠ ffprobe error: {e}")
        return {}
