"""
Antigravity Edit Decision Engine — Autonomous editing logic.

Implements pacing algorithms, J-Cut/L-Cut automation, jump cut removal,
B-Roll insertion, content-type templating, and Edit Decision List generation.
"""

import json
import uuid
import random
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field, asdict

from src.core.scene_analyzer import Scene, SceneAnalysisResult
from src.utils.logger import get_logger, timed
from src.utils.config_manager import get_config

logger = get_logger("antigravity.edit")


@dataclass
class EditAction:
    """A single edit action to be applied."""
    action_id: str = ""
    action_type: str = ""  # cut, trim, transition, text, color, audio, speed
    start_time: float = 0.0
    end_time: float = 0.0
    params: Dict = field(default_factory=dict)
    priority: int = 0  # Higher = more important
    reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class EditDecisionList:
    """Complete edit decision list for a video."""
    video_id: str = ""
    platform: str = "youtube"
    total_duration: float = 0.0
    estimated_output_duration: float = 0.0
    actions: List[EditAction] = field(default_factory=list)
    timeline_segments: List[Dict] = field(default_factory=list)
    removed_segments: List[Tuple[float, float]] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "video_id": self.video_id,
            "platform": self.platform,
            "total_duration": self.total_duration,
            "estimated_output_duration": self.estimated_output_duration,
            "actions": [a.to_dict() for a in self.actions],
            "timeline_segments": self.timeline_segments,
            "removed_segments": list(self.removed_segments),
            "metadata": self.metadata,
        }


class EditDecisionEngine:
    """
    Autonomous editing decision engine.
    Analyzes scene data and generates edit decisions based on content type,
    platform requirements, and AI-driven pacing algorithms.
    """

    # Content type to template mapping
    TEMPLATES = {
        "vlog": "story",
        "interview": "talking_head",
        "tutorial": "screen_capture",
        "music_video": "beat_sync",
        "event": "multi_cam",
        "documentary": "narrative",
        "review": "product_showcase",
    }

    def __init__(self):
        config = get_config()
        self.platform = config.get("editing.defaults.platform", "youtube")
        self.base_duration = config.get("editing.pacing.base_duration", 3.0)
        self.multipliers = config.get("editing.pacing.platform_multipliers", {})
        self.auto_settings = config.get("editing.auto_settings", {})
        self.transition_config = config.get("editing.transitions", {})

    @timed
    def generate_edl(
        self,
        analysis: SceneAnalysisResult,
        platform: Optional[str] = None,
        content_type: Optional[str] = None,
        style: str = "balanced",
    ) -> EditDecisionList:
        """
        Generate a complete Edit Decision List from scene analysis.

        Args:
            analysis: Scene analysis results
            platform: Target platform (youtube, tiktok, instagram, documentary)
            content_type: Content type (vlog, interview, tutorial, etc.)
            style: Editing style (energetic, balanced, cinematic, minimal)

        Returns:
            EditDecisionList with all editing actions
        """
        platform = platform or self.platform
        edl = EditDecisionList(
            video_id=analysis.video_id,
            platform=platform,
            total_duration=analysis.duration,
        )

        # 1. Apply pacing algorithm
        pacing_actions = self._apply_pacing(analysis.scenes, platform, style)
        edl.actions.extend(pacing_actions)

        # 2. Remove silence / dead air
        if self.auto_settings.get("remove_silence", True):
            silence_actions = self._remove_dead_air(analysis)
            edl.actions.extend(silence_actions)

        # 3. Apply J-Cuts and L-Cuts
        jl_actions = self._apply_jl_cuts(analysis.scenes)
        edl.actions.extend(jl_actions)

        # 4. Add transitions between scenes
        transition_actions = self._add_transitions(analysis.scenes)
        edl.actions.extend(transition_actions)

        # 5. Insert B-Roll suggestions
        if self.auto_settings.get("add_b_roll", True):
            broll_actions = self._suggest_b_roll(analysis.scenes)
            edl.actions.extend(broll_actions)

        # 6. Text overlay suggestions (captions, lower thirds)
        text_actions = self._suggest_text_overlays(analysis)
        edl.actions.extend(text_actions)

        # 7. Color grading suggestions
        if self.auto_settings.get("auto_color", True):
            color_actions = self._suggest_color_grade(analysis.scenes)
            edl.actions.extend(color_actions)

        # 8. Highlight viral moments
        highlight_actions = self._highlight_viral_moments(analysis)
        edl.actions.extend(highlight_actions)

        # Build timeline segments
        edl.timeline_segments = self._build_timeline(analysis, edl.actions)

        # Calculate estimated output duration
        total_removed = sum(
            a.end_time - a.start_time
            for a in edl.actions
            if a.action_type == "cut"
        )
        edl.estimated_output_duration = max(0, analysis.duration - total_removed)

        # Sort actions by time
        edl.actions.sort(key=lambda a: a.start_time)

        edl.metadata = {
            "platform": platform,
            "content_type": content_type or "auto",
            "style": style,
            "total_actions": len(edl.actions),
            "removed_duration": total_removed,
        }

        logger.info(
            f"✓ EDL generated: {len(edl.actions)} actions, "
            f"{edl.estimated_output_duration:.1f}s estimated output "
            f"(removed {total_removed:.1f}s)"
        )

        return edl

    def _apply_pacing(
        self, scenes: List[Scene], platform: str, style: str
    ) -> List[EditAction]:
        """
        Apply pacing algorithm to determine optimal cut durations.
        Formula: Cut_Duration = Base_Duration × (1 / Engagement_Score) × Platform_Multiplier
        """
        actions = []
        multiplier = self.multipliers.get(platform, 1.0)

        style_modifier = {
            "energetic": 0.7,
            "balanced": 1.0,
            "cinematic": 1.4,
            "minimal": 1.6,
        }.get(style, 1.0)

        for scene in scenes:
            engagement = max(0.1, scene.key_moment_score)
            optimal_duration = self.base_duration * (1 / engagement) * multiplier * style_modifier

            if scene.duration > optimal_duration * 2:
                # Scene is too long, suggest trim
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="trim",
                    start_time=scene.start + optimal_duration,
                    end_time=scene.end,
                    params={"target_duration": optimal_duration},
                    priority=5,
                    reason=f"Pacing: scene too long ({scene.duration:.1f}s > {optimal_duration:.1f}s)",
                ))
            elif scene.suggested_edit == "cut" or scene.key_moment_score < 0.2:
                # Low-value scene, suggest removal
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="cut",
                    start_time=scene.start,
                    end_time=scene.end,
                    priority=3,
                    reason=f"Low engagement score ({scene.key_moment_score:.2f})",
                ))

        return actions

    def _remove_dead_air(self, analysis: SceneAnalysisResult) -> List[EditAction]:
        """Generate actions to remove silence and filler words."""
        actions = []
        threshold = self.auto_settings.get("silence_threshold_db", -40)
        min_dur = self.auto_settings.get("silence_min_duration", 0.4)

        # Check scenes for long silent gaps
        for scene in analysis.scenes:
            if scene.motion_intensity < 0.1 and scene.key_moment_score < 0.3:
                if scene.duration > min_dur:
                    actions.append(EditAction(
                        action_id=str(uuid.uuid4())[:8],
                        action_type="cut",
                        start_time=scene.start,
                        end_time=scene.end,
                        params={"reason": "dead_air"},
                        priority=7,
                        reason="Dead air / low activity segment",
                    ))

        return actions

    def _apply_jl_cuts(self, scenes: List[Scene]) -> List[EditAction]:
        """
        Apply J-Cut and L-Cut automation.
        J-Cut: Audio from next scene starts before video transition
        L-Cut: Audio from current scene continues into next scene
        """
        actions = []
        j_offset = self.auto_settings.get("j_cut_offset", 0.5)
        l_offset = self.auto_settings.get("l_cut_offset", 0.5)

        for i in range(len(scenes) - 1):
            current = scenes[i]
            next_scene = scenes[i + 1]

            # Determine cut type based on scene content
            if current.scene_type == "dialogue" and next_scene.scene_type == "b_roll":
                # L-Cut: continue dialogue audio over B-Roll
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="l_cut",
                    start_time=current.end - l_offset,
                    end_time=next_scene.start + l_offset,
                    params={"audio_extend": l_offset},
                    priority=4,
                    reason="L-Cut: dialogue continues over B-Roll",
                ))
            elif current.scene_type == "b_roll" and next_scene.scene_type == "dialogue":
                # J-Cut: next dialogue audio starts before video cut
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="j_cut",
                    start_time=current.end - j_offset,
                    end_time=next_scene.start + j_offset,
                    params={"audio_lead": j_offset},
                    priority=4,
                    reason="J-Cut: dialogue audio leads video",
                ))

        return actions

    def _add_transitions(self, scenes: List[Scene]) -> List[EditAction]:
        """Add transitions between scenes."""
        actions = []
        default_type = self.transition_config.get("default_type", "crossfade")
        default_duration = self.transition_config.get("default_duration", 0.4)

        for i in range(len(scenes) - 1):
            current = scenes[i]
            next_scene = scenes[i + 1]

            # Choose transition based on scene types
            if current.scene_type == next_scene.scene_type:
                transition_type = "cut"  # Same type = hard cut
            elif current.motion_intensity > 0.7:
                transition_type = "whip_pan"  # High motion = dynamic transition
            else:
                transition_type = default_type

            actions.append(EditAction(
                action_id=str(uuid.uuid4())[:8],
                action_type="transition",
                start_time=current.end - default_duration / 2,
                end_time=next_scene.start + default_duration / 2,
                params={
                    "type": transition_type,
                    "duration": default_duration,
                    "easing": self.transition_config.get("easing", "ease_in_out"),
                },
                priority=3,
                reason=f"Transition: {transition_type} between scenes",
            ))

        return actions

    def _suggest_b_roll(self, scenes: List[Scene]) -> List[EditAction]:
        """Suggest B-Roll insertion points."""
        actions = []

        for scene in scenes:
            if scene.scene_type == "dialogue" and scene.duration > 5.0:
                # Suggest B-Roll insertion at visual concept mentions
                insert_time = scene.start + 2.0  # 2 seconds into dialogue
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="b_roll_insert",
                    start_time=insert_time,
                    end_time=insert_time + 3.0,
                    params={
                        "suggested_content": scene.objects[:2] if scene.objects else ["related_footage"],
                        "transition": "crossfade",
                        "transition_duration": 0.3,
                    },
                    priority=2,
                    reason="B-Roll: break up long dialogue segment",
                ))

        return actions

    def _suggest_text_overlays(self, analysis: SceneAnalysisResult) -> List[EditAction]:
        """Suggest text overlays: captions, lower thirds, titles."""
        actions = []

        # Opening title
        if analysis.scenes:
            actions.append(EditAction(
                action_id=str(uuid.uuid4())[:8],
                action_type="text",
                start_time=0.5,
                end_time=4.0,
                params={
                    "text_type": "title",
                    "text": "Video Title",
                    "position": "center",
                    "animation": "fade_in",
                    "font_size": 64,
                },
                priority=6,
                reason="Opening title card",
            ))

        # Speaker lower thirds
        for speaker in analysis.speakers:
            if speaker.get("segments"):
                first_seg = speaker["segments"][0]
                actions.append(EditAction(
                    action_id=str(uuid.uuid4())[:8],
                    action_type="text",
                    start_time=first_seg.get("start", 0) + 1.0,
                    end_time=first_seg.get("start", 0) + 5.0,
                    params={
                        "text_type": "lower_third",
                        "text": speaker.get("name", "Speaker"),
                        "position": "lower_third",
                        "animation": "slide_up",
                        "font_size": 32,
                    },
                    priority=5,
                    reason=f"Lower third for {speaker.get('name', 'Speaker')}",
                ))

        return actions

    def _suggest_color_grade(self, scenes: List[Scene]) -> List[EditAction]:
        """Suggest color grading based on scene mood."""
        actions = []

        mood_to_grade = {
            "positive": "warm_vibrant",
            "excited": "high_contrast",
            "neutral": "clean_natural",
            "informative": "cool_professional",
            "dramatic": "teal_orange",
        }

        for scene in scenes:
            grade = mood_to_grade.get(scene.sentiment, "clean_natural")
            actions.append(EditAction(
                action_id=str(uuid.uuid4())[:8],
                action_type="color",
                start_time=scene.start,
                end_time=scene.end,
                params={
                    "grade": grade,
                    "intensity": 0.7,
                },
                priority=1,
                reason=f"Color grade: {grade} for {scene.sentiment} mood",
            ))

        return actions

    def _highlight_viral_moments(self, analysis: SceneAnalysisResult) -> List[EditAction]:
        """Highlight potential viral moments with effects."""
        actions = []

        for moment in analysis.viral_moments:
            actions.append(EditAction(
                action_id=str(uuid.uuid4())[:8],
                action_type="highlight",
                start_time=max(0, moment - 2.0),
                end_time=moment + 3.0,
                params={
                    "effect": "zoom_emphasis",
                    "zoom_factor": 1.2,
                    "sound_effect": "whoosh",
                },
                priority=8,
                reason=f"Viral moment highlight at {moment:.1f}s",
            ))

        return actions

    def _build_timeline(
        self, analysis: SceneAnalysisResult, actions: List[EditAction]
    ) -> List[Dict]:
        """Build timeline segment list from analysis and actions."""
        segments = []
        cut_regions = set()

        for action in actions:
            if action.action_type == "cut":
                cut_regions.add((action.start_time, action.end_time))

        for scene in analysis.scenes:
            is_cut = any(
                s <= scene.start and e >= scene.end
                for s, e in cut_regions
            )

            segments.append({
                "scene_id": scene.id,
                "start": scene.start,
                "end": scene.end,
                "duration": scene.duration,
                "type": scene.scene_type,
                "included": not is_cut,
                "actions": [
                    a.to_dict() for a in actions
                    if a.start_time >= scene.start and a.start_time < scene.end
                ],
            })

        return segments

    def save_edl(self, edl: EditDecisionList, output_dir: str) -> str:
        """Save EDL to JSON file."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / "edit_decisions.json"

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(edl.to_dict(), f, indent=2, ensure_ascii=False)

        logger.info(f"✓ EDL saved: {output_file}")
        return str(output_file)
