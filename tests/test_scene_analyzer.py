import pytest
from src.core.scene_analyzer import SceneAnalyzer, Scene, SceneAnalysisResult

def test_scene_analyzer_mock_mode():
    analyzer = SceneAnalyzer()
    res = analyzer.analyze("sample_video.mp4", {"duration": 90.0})
    assert isinstance(res, SceneAnalysisResult)
    assert res.duration == 90.0
    assert len(res.scenes) > 0
    assert res.suggested_structure is not None
    assert "hook" in res.suggested_structure

def test_scene_attributes():
    scene = Scene(
        id=1,
        start=0.0,
        end=5.5,
        scene_type="dialogue",
        key_moment_score=0.85
    )
    assert scene.duration == 5.5
    d = scene.to_dict()
    assert d["id"] == 1
    assert d["scene_type"] == "dialogue"
