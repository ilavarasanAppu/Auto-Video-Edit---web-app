import pytest
from src.core.video_engine import VideoClip, VideoTrack

def test_video_clip_duration():
    clip = VideoClip(source_path="video.mp4", start_time=2.0, end_time=10.0, speed=1.0)
    assert clip.duration == 8.0

    fast_clip = VideoClip(source_path="video.mp4", start_time=2.0, end_time=10.0, speed=2.0)
    assert fast_clip.duration == 4.0

def test_video_track_duration():
    clip1 = VideoClip(source_path="video1.mp4", start_time=0.0, end_time=5.0)
    clip2 = VideoClip(source_path="video2.mp4", start_time=0.0, end_time=7.0)
    track = VideoTrack(track_id="v1", clips=[clip1, clip2])
    assert track.duration == 12.0
