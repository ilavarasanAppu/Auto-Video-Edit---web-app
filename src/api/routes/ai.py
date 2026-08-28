"""
Antigravity AI API — AI chat assistant and suggestion endpoints.
"""

import random
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List

from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])
logger = get_logger("antigravity.api.ai")


class ChatMessage(BaseModel):
    message: str
    project_id: Optional[str] = None
    context: Optional[dict] = None


class SuggestionRequest(BaseModel):
    project_id: str
    analysis_id: Optional[str] = None
    category: Optional[str] = None  # pacing, transitions, color, music, text


# AI editing suggestions database
SUGGESTIONS = {
    "pacing": [
        {"title": "Speed Up Intro", "description": "Your intro is 8 seconds long. Consider cutting it to 3-5 seconds to retain viewer attention.", "action": "trim", "confidence": 0.92},
        {"title": "Remove Dead Air", "description": "Found 3 silence gaps totaling 12 seconds. Removing these will improve pacing.", "action": "remove_silence", "confidence": 0.88},
        {"title": "Add Jump Cuts", "description": "Long dialogue sections detected. Adding jump cuts every 4-6 seconds will make content more dynamic.", "action": "jump_cut", "confidence": 0.85},
    ],
    "transitions": [
        {"title": "Add Crossfade", "description": "The cut between scenes 3 and 4 is jarring. A 0.4s crossfade would smooth the transition.", "action": "crossfade", "confidence": 0.90},
        {"title": "Whip Pan Effect", "description": "High motion detected in scene 5. A whip pan transition would complement the energy.", "action": "whip_pan", "confidence": 0.78},
    ],
    "color": [
        {"title": "Apply Teal & Orange", "description": "Your footage has warm skin tones. A cinematic teal & orange grade would enhance the visual appeal.", "action": "color_grade", "confidence": 0.87},
        {"title": "Fix White Balance", "description": "Scene 2 appears to have a blue cast. Auto white balance correction recommended.", "action": "white_balance", "confidence": 0.93},
    ],
    "music": [
        {"title": "Add Background Music", "description": "No music detected in your video. Adding ambient music at -18dB would enhance the mood.", "action": "add_music", "confidence": 0.82},
        {"title": "Beat Sync Cuts", "description": "Music detected at 128 BPM. Aligning cuts to beats would create a more rhythmic edit.", "action": "beat_sync", "confidence": 0.86},
    ],
    "text": [
        {"title": "Add Lower Thirds", "description": "2 speakers identified. Adding lower third name cards on first appearance.", "action": "lower_third", "confidence": 0.95},
        {"title": "Add Subtitles", "description": "Transcription complete. Adding dynamic subtitles will improve accessibility and engagement.", "action": "subtitles", "confidence": 0.97},
    ],
}

# Chat response templates
CHAT_RESPONSES = {
    "make it more energetic": "I'll increase the pacing by shortening clips to 2-3 seconds, adding jump cuts, and using faster transitions. I'll also boost the color saturation by 15%.",
    "add b-roll here": "I'll insert relevant B-Roll footage at the current position with a 0.3s crossfade transition. The B-Roll will match the topic being discussed.",
    "remove dead air": "Scanning for silence gaps... Found 5 segments totaling 18 seconds. I'll remove them while maintaining natural speech rhythm with 0.1s padding.",
    "make it shorter": "I'll analyze engagement scores and remove the lowest-scoring 20% of content, targeting segments with low motion and neutral sentiment.",
    "improve audio": "I'll apply the audio enhancement chain: noise reduction → voice EQ → compression → LUFS normalization to -14 LUFS.",
    "add captions": "I'll generate word-level captions from the transcription and apply an animated style with karaoke-style highlighting.",
}


@router.post("/suggest")
async def get_suggestions(request: SuggestionRequest):
    """Get AI-powered editing suggestions."""
    if request.category and request.category in SUGGESTIONS:
        suggestions = SUGGESTIONS[request.category]
    else:
        suggestions = []
        for cat_suggestions in SUGGESTIONS.values():
            suggestions.extend(random.sample(cat_suggestions, min(1, len(cat_suggestions))))

    return {
        "status": "success",
        "suggestions": suggestions,
        "total": len(suggestions),
    }


@router.post("/chat")
async def chat(message: ChatMessage):
    """Chat with AI editing assistant."""
    user_msg = message.message.lower().strip()

    # Check for matching responses
    response = None
    for key, value in CHAT_RESPONSES.items():
        if key in user_msg:
            response = value
            break

    if not response:
        # Generate contextual response
        response = _generate_response(user_msg)

    return {
        "status": "success",
        "response": response,
        "suggestions": _get_contextual_suggestions(user_msg),
    }


def _generate_response(message: str) -> str:
    """Generate a contextual AI response."""
    if any(w in message for w in ["cut", "trim", "shorten"]):
        return "I can help with that! I'll analyze the engagement scores and identify the best segments to cut. Would you like me to auto-trim based on AI analysis, or would you prefer to review each cut?"
    elif any(w in message for w in ["color", "grade", "look"]):
        return "I'll analyze the footage and suggest a color grade that matches the mood. I can apply cinematic looks like Teal & Orange, Vintage Film, or Clean & Modern. Which style interests you?"
    elif any(w in message for w in ["music", "sound", "audio"]):
        return "I can enhance your audio with noise reduction, EQ optimization, and LUFS normalization. If you need background music, I'll match the mood and tempo to your content."
    elif any(w in message for w in ["text", "title", "caption", "subtitle"]):
        return "I'll generate captions from the transcription with word-level timing. I can add animated titles, lower thirds for speakers, and end screen CTAs. What would you like first?"
    elif any(w in message for w in ["export", "render", "publish"]):
        return "Ready to export! I have presets for YouTube (16:9, 1080p), TikTok (9:16, 60fps), Instagram (4:5), and Documentary (4K). Which platform are you targeting?"
    else:
        return f"I understand you want to \"{message}\". I can help with pacing, transitions, color grading, audio enhancement, text overlays, and export optimization. Could you be more specific about what you'd like to change?"


def _get_contextual_suggestions(message: str) -> List[dict]:
    """Get suggestions relevant to the user's message."""
    if any(w in message for w in ["cut", "trim", "pace"]):
        return SUGGESTIONS.get("pacing", [])[:2]
    elif any(w in message for w in ["color", "grade"]):
        return SUGGESTIONS.get("color", [])[:2]
    elif any(w in message for w in ["music", "audio"]):
        return SUGGESTIONS.get("music", [])[:2]
    return []
