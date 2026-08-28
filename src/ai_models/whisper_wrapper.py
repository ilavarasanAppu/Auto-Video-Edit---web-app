"""
Antigravity Whisper Wrapper — Speech recognition with mock mode.

Integrates OpenAI Whisper for speech-to-text with word-level timestamps,
SRT/VTT subtitle generation, and mock mode for development.
"""

import json
import random
from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass, field, asdict

from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.whisper")


@dataclass
class TranscriptWord:
    """A single word with timing."""
    word: str
    start: float
    end: float
    confidence: float = 1.0


@dataclass
class TranscriptSegment:
    """A segment (sentence) of transcription."""
    id: int
    start: float
    end: float
    text: str
    words: List[TranscriptWord] = field(default_factory=list)
    speaker: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "words": [asdict(w) for w in self.words],
            "speaker": self.speaker,
        }


@dataclass
class TranscriptionResult:
    """Complete transcription result."""
    language: str = "en"
    duration: float = 0.0
    segments: List[TranscriptSegment] = field(default_factory=list)
    full_text: str = ""

    def to_dict(self) -> dict:
        return {
            "language": self.language,
            "duration": self.duration,
            "segments": [s.to_dict() for s in self.segments],
            "full_text": self.full_text,
        }

    def to_srt(self) -> str:
        """Convert to SRT subtitle format."""
        lines = []
        for seg in self.segments:
            start = self._format_time_srt(seg.start)
            end = self._format_time_srt(seg.end)
            lines.append(f"{seg.id}")
            lines.append(f"{start} --> {end}")
            lines.append(seg.text)
            lines.append("")
        return "\n".join(lines)

    def to_vtt(self) -> str:
        """Convert to WebVTT subtitle format."""
        lines = ["WEBVTT", ""]
        for seg in self.segments:
            start = self._format_time_vtt(seg.start)
            end = self._format_time_vtt(seg.end)
            lines.append(f"{start} --> {end}")
            lines.append(seg.text)
            lines.append("")
        return "\n".join(lines)

    @staticmethod
    def _format_time_srt(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    @staticmethod
    def _format_time_vtt(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


class WhisperWrapper:
    """
    Speech recognition wrapper using OpenAI Whisper.
    Supports real Whisper model and mock mode for development.
    """

    def __init__(self):
        config = get_config()
        self.mock_mode = config.is_mock_mode
        self.model_size = config.get("ai.models.whisper.size", "tiny")
        self.language = config.get("ai.models.whisper.language", "auto")
        self.device = config.get("ai.models.whisper.device", "cpu")
        self.model = None

        if not self.mock_mode:
            self._load_model()
        else:
            logger.info(f"🔧 Whisper running in MOCK mode (would use {self.model_size})")

    def _load_model(self):
        """Load Whisper model."""
        try:
            import whisper
            logger.info(f"⏳ Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info(f"✓ Whisper model loaded: {self.model_size}")
        except ImportError:
            logger.warning("⚠ whisper not installed, falling back to mock mode")
            self.mock_mode = True
        except Exception as e:
            logger.error(f"✗ Whisper load failed: {e}")
            self.mock_mode = True

    @timed
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        word_timestamps: bool = True,
    ) -> TranscriptionResult:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to audio/video file
            language: Language code (None = auto-detect)
            word_timestamps: Include word-level timestamps

        Returns:
            TranscriptionResult with segments and timing
        """
        if self.mock_mode:
            return self._mock_transcribe(audio_path)

        return self._real_transcribe(audio_path, language, word_timestamps)

    def _real_transcribe(
        self, audio_path: str, language: Optional[str], word_timestamps: bool
    ) -> TranscriptionResult:
        """Perform real Whisper transcription."""
        try:
            options = {"word_timestamps": word_timestamps}
            if language and language != "auto":
                options["language"] = language

            raw = self.model.transcribe(audio_path, **options)

            result = TranscriptionResult(
                language=raw.get("language", "en"),
                full_text=raw.get("text", "").strip(),
            )

            for i, seg in enumerate(raw.get("segments", [])):
                words = []
                if word_timestamps and "words" in seg:
                    for w in seg["words"]:
                        words.append(TranscriptWord(
                            word=w.get("word", "").strip(),
                            start=w.get("start", 0),
                            end=w.get("end", 0),
                            confidence=w.get("probability", 1.0),
                        ))

                result.segments.append(TranscriptSegment(
                    id=i + 1,
                    start=seg.get("start", 0),
                    end=seg.get("end", 0),
                    text=seg.get("text", "").strip(),
                    words=words,
                ))

            result.duration = result.segments[-1].end if result.segments else 0

            logger.info(
                f"✓ Transcribed: {len(result.segments)} segments, "
                f"{len(result.full_text)} chars, language={result.language}"
            )
            return result

        except Exception as e:
            logger.error(f"✗ Transcription failed: {e}")
            return self._mock_transcribe(audio_path)

    def _mock_transcribe(self, audio_path: str) -> TranscriptionResult:
        """Generate realistic mock transcription."""
        mock_sentences = [
            "Welcome to today's video where we're going to explore something really exciting.",
            "Let me start by giving you some context about what we're building today.",
            "The key insight here is that AI can handle most of the editing decisions automatically.",
            "So let me show you exactly how this works in practice.",
            "As you can see, the results are quite impressive for an automated system.",
            "This is really important because it saves hours of manual editing work.",
            "Let's break this down step by step so you can follow along.",
            "The first thing we need to do is import our raw footage into the system.",
            "Now watch what happens when we click the auto-edit button.",
            "And that's the power of AI-driven video editing right there.",
            "Before we wrap up, let me show you one more amazing feature.",
            "Thanks for watching, and don't forget to subscribe for more content like this.",
        ]

        result = TranscriptionResult(language="en")
        current_time = 0.5

        for i, sentence in enumerate(mock_sentences):
            words_list = sentence.split()
            word_duration = 0.3
            seg_start = current_time

            words = []
            for j, word in enumerate(words_list):
                w_start = current_time
                w_end = current_time + word_duration
                words.append(TranscriptWord(
                    word=word,
                    start=round(w_start, 2),
                    end=round(w_end, 2),
                    confidence=round(random.uniform(0.85, 0.99), 2),
                ))
                current_time = w_end + 0.05

            seg_end = current_time
            result.segments.append(TranscriptSegment(
                id=i + 1,
                start=round(seg_start, 2),
                end=round(seg_end, 2),
                text=sentence,
                words=words,
            ))

            current_time += random.uniform(0.5, 1.5)  # Gap between sentences

        result.duration = current_time
        result.full_text = " ".join(s.text for s in result.segments)

        logger.info(f"🔧 Mock transcription: {len(result.segments)} segments, {result.duration:.1f}s")
        return result

    def process(self, audio_path: str, **kwargs) -> TranscriptionResult:
        """Alias for transcribe() for orchestrator compatibility."""
        return self.transcribe(audio_path, **kwargs)

    def save_subtitles(
        self, result: TranscriptionResult, output_dir: str, format: str = "srt"
    ) -> str:
        """Save transcription as subtitle file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        if format == "srt":
            content = result.to_srt()
            output_file = output_path / "transcript.srt"
        else:
            content = result.to_vtt()
            output_file = output_path / "transcript.vtt"

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"✓ Subtitles saved: {output_file}")
        return str(output_file)
