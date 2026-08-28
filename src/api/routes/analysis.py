"""
Antigravity Analysis API — AI scene analysis endpoints.
"""

import uuid
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict

from src.core.scene_analyzer import SceneAnalyzer
from src.core.ai_orchestrator import AIOrchestrator
from src.utils.file_manager import FileManager
from src.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/analyze", tags=["analysis"])
logger = get_logger("antigravity.api.analysis")

file_manager = FileManager("./projects")
scene_analyzer = SceneAnalyzer()
ai_orchestrator = AIOrchestrator()

# In-memory store for analysis results (would use DB in production)
analysis_store: Dict[str, dict] = {}


class AnalysisRequest(BaseModel):
    project_id: str
    file_path: Optional[str] = None  # If none, analyze all project files
    options: Optional[dict] = None


def _run_analysis(analysis_id: str, project_id: str, file_path: str):
    """Background task to run analysis."""
    try:
        analysis_store[analysis_id]["status"] = "processing"

        # Get video info
        from src.utils.proxy_generator import ProxyGenerator
        proxy_gen = ProxyGenerator()
        video_info = proxy_gen.get_video_info(file_path)

        # Run scene analysis
        result = scene_analyzer.analyze(file_path, video_info)

        # Run whisper transcription
        from src.ai_models.whisper_wrapper import WhisperWrapper
        whisper = WhisperWrapper()
        transcript = whisper.transcribe(file_path)
        result.transcript_full = transcript.full_text

        # Run sentiment analysis on transcript segments
        from src.ai_models.sentiment_model import SentimentAnalyzer
        sentiment = SentimentAnalyzer()
        for scene in result.scenes:
            if scene.transcript:
                sent = sentiment.analyze(scene.transcript)
                scene.sentiment = sent.get("label", "neutral")

        # Save results
        project = file_manager.get_project(project_id)
        if project:
            analysis_dir = f"{project['path']}/03_ANALYSIS"
            scene_analyzer.save_analysis(result, analysis_dir)
            whisper.save_subtitles(transcript, analysis_dir)

        analysis_store[analysis_id] = {
            "status": "completed",
            "results": result.to_dict(),
            "transcript": transcript.to_dict(),
            "video_info": video_info,
        }

        logger.info(f"✓ Analysis complete: {analysis_id}")

    except Exception as e:
        analysis_store[analysis_id] = {
            "status": "failed",
            "error": str(e),
        }
        logger.error(f"✗ Analysis failed: {e}")


@router.post("")
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Start AI analysis on a video."""
    project = file_manager.get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get file to analyze
    file_path = request.file_path
    if not file_path and project.get("files"):
        file_path = project["files"][0].get("path")

    if not file_path:
        raise HTTPException(status_code=400, detail="No file to analyze")

    analysis_id = str(uuid.uuid4())[:8]
    analysis_store[analysis_id] = {"status": "queued"}

    background_tasks.add_task(_run_analysis, analysis_id, request.project_id, file_path)

    return {
        "status": "success",
        "analysis_id": analysis_id,
        "message": "Analysis started",
    }


@router.get("/{analysis_id}/status")
async def get_analysis_status(analysis_id: str):
    """Get analysis status."""
    if analysis_id not in analysis_store:
        raise HTTPException(status_code=404, detail="Analysis not found")
    status = analysis_store[analysis_id].get("status", "unknown")
    return {"analysis_id": analysis_id, "status": status}


@router.get("/{analysis_id}/results")
async def get_analysis_results(analysis_id: str):
    """Get analysis results."""
    if analysis_id not in analysis_store:
        raise HTTPException(status_code=404, detail="Analysis not found")

    data = analysis_store[analysis_id]
    if data.get("status") != "completed":
        return {"analysis_id": analysis_id, "status": data.get("status"), "message": "Analysis not yet complete"}

    return {
        "status": "success",
        "analysis_id": analysis_id,
        "results": data.get("results"),
        "transcript": data.get("transcript"),
        "video_info": data.get("video_info"),
    }
