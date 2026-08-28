"""
Antigravity Audio Engine — Audio processing pipeline.

Handles noise reduction, EQ, compression, limiting, silence detection,
auto-ducking, LUFS normalization, and stem separation integration.
"""

import subprocess
import json
import os
import math
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.audio")


@dataclass
class AudioSegment:
    """Represents a segment of audio with metadata."""
    start: float
    end: float
    segment_type: str = "speech"  # speech / silence / music / noise
    confidence: float = 1.0
    rms_level: float = 0.0
    text: Optional[str] = None

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class AudioAnalysis:
    """Complete audio analysis result."""
    duration: float = 0.0
    sample_rate: int = 0
    channels: int = 0
    rms_level: float = 0.0
    peak_level: float = 0.0
    lufs: float = -23.0
    segments: List[AudioSegment] = field(default_factory=list)
    silence_regions: List[Tuple[float, float]] = field(default_factory=list)
    speech_regions: List[Tuple[float, float]] = field(default_factory=list)
    bpm: Optional[float] = None
    beats: List[float] = field(default_factory=list)


class AudioEngine:
    """
    Audio processing engine for video editing.
    Handles all audio analysis, processing, and mixing operations.
    """

    def __init__(self):
        config = get_config()
        self.temp_dir = config.get("system.temp_dir", "./temp")
        self.silence_threshold = config.get("editing.auto_settings.silence_threshold_db", -40)
        self.silence_min_duration = config.get("editing.auto_settings.silence_min_duration", 0.4)
        self.target_lufs = -14  # YouTube standard
        Path(self.temp_dir).mkdir(parents=True, exist_ok=True)

    @timed
    def analyze_audio(self, input_path: str) -> AudioAnalysis:
        """
        Perform comprehensive audio analysis.

        Args:
            input_path: Path to audio/video file

        Returns:
            AudioAnalysis with levels, silence regions, etc.
        """
        analysis = AudioAnalysis()

        # Get basic info
        info = self._get_audio_info(input_path)
        analysis.duration = info.get("duration", 0)
        analysis.sample_rate = info.get("sample_rate", 0)
        analysis.channels = info.get("channels", 0)

        # Measure levels
        levels = self._measure_levels(input_path)
        analysis.rms_level = levels.get("rms", 0)
        analysis.peak_level = levels.get("peak", 0)

        # Measure LUFS
        analysis.lufs = self._measure_lufs(input_path)

        # Detect silence
        analysis.silence_regions = self.detect_silence(input_path)

        # Infer speech regions (inverse of silence)
        analysis.speech_regions = self._invert_regions(
            analysis.silence_regions, analysis.duration
        )

        # Try BPM detection
        analysis.bpm, analysis.beats = self._detect_beats(input_path)

        logger.info(
            f"✓ Audio analysis: {analysis.duration:.1f}s, "
            f"LUFS={analysis.lufs:.1f}, "
            f"{len(analysis.silence_regions)} silence regions, "
            f"BPM={analysis.bpm or 'N/A'}"
        )

        return analysis

    @timed
    def detect_silence(
        self,
        input_path: str,
        threshold_db: Optional[float] = None,
        min_duration: Optional[float] = None,
    ) -> List[Tuple[float, float]]:
        """
        Detect silent regions in audio.

        Returns:
            List of (start, end) tuples for silent regions
        """
        threshold = threshold_db or self.silence_threshold
        min_dur = min_duration or self.silence_min_duration

        cmd = [
            "ffmpeg", "-i", input_path,
            "-af", f"silencedetect=noise={threshold}dB:d={min_dur}",
            "-f", "null", "-",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            stderr = result.stderr

            silences = []
            current_start = None

            for line in stderr.split("\n"):
                if "silence_start:" in line:
                    try:
                        current_start = float(line.split("silence_start:")[1].strip().split()[0])
                    except (ValueError, IndexError):
                        pass
                elif "silence_end:" in line and current_start is not None:
                    try:
                        end = float(line.split("silence_end:")[1].strip().split()[0])
                        silences.append((current_start, end))
                        current_start = None
                    except (ValueError, IndexError):
                        pass

            logger.info(f"✓ Detected {len(silences)} silence regions")
            return silences

        except Exception as e:
            logger.warning(f"⚠ Silence detection failed: {e}")
            return []

    @timed
    def remove_silence(
        self,
        input_path: str,
        output_path: str,
        threshold_db: Optional[float] = None,
        min_duration: Optional[float] = None,
        padding: float = 0.1,
    ) -> Optional[str]:
        """
        Remove silent regions from audio/video, keeping speech segments.

        Args:
            input_path: Source file
            output_path: Output file
            threshold_db: Silence threshold in dB
            min_duration: Minimum silence duration to remove
            padding: Seconds of padding around speech segments

        Returns:
            Output path or None on failure
        """
        silences = self.detect_silence(input_path, threshold_db, min_duration)
        if not silences:
            logger.info("No silence detected, keeping original")
            return input_path

        # Get total duration
        info = self._get_audio_info(input_path)
        duration = info.get("duration", 0)
        if duration == 0:
            return input_path

        # Calculate speech regions (inverse of silence with padding)
        speech_regions = self._invert_regions(silences, duration)

        # Add padding
        padded = []
        for start, end in speech_regions:
            padded.append((max(0, start - padding), min(duration, end + padding)))

        # Merge overlapping
        merged = self._merge_regions(padded)

        if not merged:
            return input_path

        # Build FFmpeg trim filter
        filter_parts = []
        for i, (start, end) in enumerate(merged):
            filter_parts.append(
                f"[0:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v{i}];"
                f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[a{i}]"
            )

        # Concat
        v_concat = "".join(f"[v{i}]" for i in range(len(merged)))
        a_concat = "".join(f"[a{i}]" for i in range(len(merged)))
        filter_parts.append(
            f"{v_concat}concat=n={len(merged)}:v=1:a=0[outv];"
            f"{a_concat}concat=n={len(merged)}:v=0:a=1[outa]"
        )

        filter_complex = ";".join(filter_parts)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-filter_complex", filter_complex,
            "-map", "[outv]", "-map", "[outa]",
            "-c:v", "libx264", "-c:a", "aac",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            if result.returncode == 0:
                removed = sum(e - s for s, e in silences)
                logger.info(f"✓ Removed {removed:.1f}s of silence → {output_path}")
                return output_path
            else:
                logger.error(f"✗ Silence removal failed: {result.stderr[:300]}")
        except Exception as e:
            logger.error(f"✗ Silence removal error: {e}")

        return None

    @timed
    def normalize_lufs(
        self,
        input_path: str,
        output_path: str,
        target_lufs: float = -14.0,
    ) -> Optional[str]:
        """
        Normalize audio to target LUFS level.

        Args:
            input_path: Source file
            output_path: Output file
            target_lufs: Target LUFS level (default -14 for YouTube)

        Returns:
            Output path or None on failure
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                logger.info(f"✓ Normalized to {target_lufs} LUFS")
                return output_path
        except Exception as e:
            logger.error(f"✗ LUFS normalization error: {e}")
        return None

    @timed
    def apply_audio_chain(
        self,
        input_path: str,
        output_path: str,
        noise_reduction: bool = True,
        eq: bool = True,
        compression: bool = True,
        limiting: bool = True,
    ) -> Optional[str]:
        """
        Apply full audio processing chain: noise reduction → EQ → compression → limiting.
        """
        filters = []

        if noise_reduction:
            filters.append("afftdn=nf=-25")  # FFT-based noise reduction

        if eq:
            # Voice-optimized EQ: boost presence (2-4kHz), reduce mud (200-400Hz)
            filters.append(
                "equalizer=f=300:t=q:w=1:g=-3,"
                "equalizer=f=3000:t=q:w=1:g=3,"
                "equalizer=f=8000:t=q:w=1:g=1"
            )

        if compression:
            filters.append("acompressor=threshold=-20dB:ratio=4:attack=5:release=50")

        if limiting:
            filters.append("alimiter=limit=-1dB:level=false")

        if not filters:
            return input_path

        filter_str = ",".join(filters)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-af", filter_str,
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                logger.info("✓ Audio chain applied")
                return output_path
        except Exception as e:
            logger.error(f"✗ Audio chain error: {e}")
        return None

    @timed
    def auto_duck(
        self,
        speech_path: str,
        music_path: str,
        output_path: str,
        duck_level_db: float = -6.0,
    ) -> Optional[str]:
        """
        Auto-duck music when speech is detected (sidechain compression).

        Args:
            speech_path: Path to speech audio
            music_path: Path to music audio
            output_path: Output mixed file
            duck_level_db: How much to duck music (dB)
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y",
            "-i", speech_path,
            "-i", music_path,
            "-filter_complex",
            f"[1:a]sidechaincompress=threshold=0.02:ratio=10:level_sc=1[ducked];"
            f"[0:a][ducked]amix=inputs=2:duration=longest:dropout_transition=0",
            "-c:a", "aac", "-b:a", "192k",
            output_path,
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            if result.returncode == 0:
                logger.info("✓ Auto-duck applied")
                return output_path
        except Exception as e:
            logger.error(f"✗ Auto-duck error: {e}")
        return None

    def _get_audio_info(self, input_path: str) -> Dict:
        """Get audio stream information."""
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", "-show_streams",
            "-select_streams", "a:0",
            str(input_path),
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                fmt = data.get("format", {})
                stream = data.get("streams", [{}])[0] if data.get("streams") else {}
                return {
                    "duration": float(fmt.get("duration", 0)),
                    "sample_rate": int(stream.get("sample_rate", 0)),
                    "channels": int(stream.get("channels", 0)),
                    "codec": stream.get("codec_name", "unknown"),
                    "bitrate": int(stream.get("bit_rate", 0)),
                }
        except Exception as e:
            logger.warning(f"⚠ Audio info error: {e}")
        return {"duration": 0, "sample_rate": 0, "channels": 0}

    def _measure_levels(self, input_path: str) -> Dict:
        """Measure RMS and peak audio levels."""
        cmd = [
            "ffmpeg", "-i", input_path,
            "-af", "astats=metadata=1:reset=0",
            "-f", "null", "-",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            rms = -20.0
            peak = -3.0
            for line in result.stderr.split("\n"):
                if "RMS level" in line:
                    try:
                        rms = float(line.split(":")[-1].strip().split()[0])
                    except (ValueError, IndexError):
                        pass
                elif "Peak level" in line:
                    try:
                        peak = float(line.split(":")[-1].strip().split()[0])
                    except (ValueError, IndexError):
                        pass
            return {"rms": rms, "peak": peak}
        except Exception:
            return {"rms": -20.0, "peak": -3.0}

    def _measure_lufs(self, input_path: str) -> float:
        """Measure integrated LUFS level."""
        cmd = [
            "ffmpeg", "-i", input_path,
            "-af", "loudnorm=print_format=json",
            "-f", "null", "-",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            # Parse loudnorm output from stderr
            for line in result.stderr.split("\n"):
                if '"input_i"' in line:
                    try:
                        return float(line.split(":")[1].strip().strip('",'))
                    except (ValueError, IndexError):
                        pass
        except Exception:
            pass
        return -23.0

    def _detect_beats(self, input_path: str) -> Tuple[Optional[float], List[float]]:
        """
        Detect BPM and beat positions.
        Uses librosa if available, otherwise returns None.
        """
        try:
            import librosa
            import numpy as np

            y, sr = librosa.load(input_path, sr=22050, mono=True, duration=60)
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            beat_times = librosa.frames_to_time(beat_frames, sr=sr)

            bpm = float(tempo) if not hasattr(tempo, '__len__') else float(tempo[0])
            logger.info(f"✓ BPM detected: {bpm:.0f}")
            return bpm, beat_times.tolist()

        except ImportError:
            logger.info("ℹ Librosa not available, skipping beat detection")
        except Exception as e:
            logger.warning(f"⚠ Beat detection failed: {e}")

        return None, []

    def _invert_regions(
        self, regions: List[Tuple[float, float]], total_duration: float
    ) -> List[Tuple[float, float]]:
        """Get the inverse of a set of time regions."""
        if not regions:
            return [(0, total_duration)]

        inverted = []
        prev_end = 0.0

        for start, end in sorted(regions):
            if start > prev_end:
                inverted.append((prev_end, start))
            prev_end = end

        if prev_end < total_duration:
            inverted.append((prev_end, total_duration))

        return inverted

    def _merge_regions(
        self, regions: List[Tuple[float, float]]
    ) -> List[Tuple[float, float]]:
        """Merge overlapping time regions."""
        if not regions:
            return []

        sorted_regions = sorted(regions)
        merged = [sorted_regions[0]]

        for start, end in sorted_regions[1:]:
            if start <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], end))
            else:
                merged.append((start, end))

        return merged
