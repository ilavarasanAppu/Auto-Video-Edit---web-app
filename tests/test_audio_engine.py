import pytest
from src.core.audio_engine import AudioEngine

def test_invert_regions():
    engine = AudioEngine()
    silences = [(10.0, 15.0), (30.0, 35.0)]
    speech = engine._invert_regions(silences, 50.0)
    assert speech == [(0.0, 10.0), (15.0, 30.0), (35.0, 50.0)]

def test_merge_regions():
    engine = AudioEngine()
    overlapping = [(0.0, 5.0), (4.5, 8.0), (10.0, 12.0)]
    merged = engine._merge_regions(overlapping)
    assert merged == [(0.0, 8.0), (10.0, 12.0)]
