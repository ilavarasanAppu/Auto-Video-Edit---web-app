import pytest
from src.core.scene_analyzer import SceneAnalyzer
from src.core.edit_decision import EditDecisionEngine, EditDecisionList

def test_edit_decision_generation():
    analyzer = SceneAnalyzer()
    analysis = analyzer.analyze("mock.mp4", {"duration": 60.0})
    
    engine = EditDecisionEngine()
    edl = engine.generate_edl(analysis, platform="tiktok", style="energetic")
    
    assert isinstance(edl, EditDecisionList)
    assert edl.platform == "tiktok"
    assert len(edl.actions) > 0
    assert len(edl.timeline_segments) > 0
    assert edl.estimated_output_duration > 0
