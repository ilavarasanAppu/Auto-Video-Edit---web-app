import React from 'react';
import { useAppStore } from '../../stores/appStore';
import {
  Play,
  Pause,
  SkipBack,
  SkipForward,
  Volume2,
  Maximize2,
  Sparkles,
} from 'lucide-react';

export const PreviewPlayer = () => {
  const { timeline, togglePlay, setPlayheadTime } = useAppStore();

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    const frames = Math.floor((seconds % 1) * 30);
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}:${String(frames).padStart(2, '0')}`;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', background: '#05070a', overflow: 'hidden' }}>
      {/* Video Display Area */}
      <div
        style={{
          flex: 1,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: 'radial-gradient(circle at center, #111827 0%, #030712 100%)',
          position: 'relative',
          padding: '16px',
        }}
      >
        {/* Mock Simulated 16:9 Canvas / Video Display */}
        <div
          style={{
            width: '100%',
            maxWidth: '640px',
            aspectRatio: '16/9',
            background: '#0a0e17',
            border: '1px solid var(--border-medium)',
            borderRadius: 'var(--radius-md)',
            boxShadow: '0 0 30px rgba(0, 0, 0, 0.8), 0 0 15px rgba(99, 102, 241, 0.15)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          {/* Mock Video Graphic / Scene simulation */}
          <div
            style={{
              position: 'absolute',
              inset: 0,
              background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.9) 100%)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '10px',
            }}
          >
            <div
              style={{
                width: '60px',
                height: '60px',
                borderRadius: '50%',
                background: 'rgba(99, 102, 241, 0.2)',
                border: '1px solid rgba(99, 102, 241, 0.5)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: '0 0 20px rgba(99, 102, 241, 0.4)',
              }}
            >
              <Play size={24} color="#818cf8" />
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>AI Smart Proxy Preview (480p)</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Real-time color grade: Blockbuster Teal & Orange
              </div>
            </div>
          </div>

          {/* Subtitle Overlay simulation */}
          <div
            style={{
              position: 'absolute',
              bottom: '18px',
              background: 'rgba(0, 0, 0, 0.75)',
              backdropFilter: 'blur(8px)',
              padding: '4px 14px',
              borderRadius: 'var(--radius-sm)',
              color: '#FFE600',
              fontFamily: 'var(--font-display)',
              fontWeight: 800,
              fontSize: '0.95rem',
              letterSpacing: '0.02em',
              textShadow: '0 2px 4px rgba(0,0,0,0.8)',
            }}
          >
            Autonomous AI Video Editing In Action
          </div>

          {/* AI Cut Marker Tag */}
          <div
            style={{
              position: 'absolute',
              top: '12px',
              left: '12px',
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
            }}
          >
            <span className="badge badge-cyan" style={{ fontSize: '0.65rem' }}>
              <Sparkles size={10} />
              Face Tracked (0.98)
            </span>
          </div>
        </div>
      </div>

      {/* Transport & Control Bar */}
      <div
        style={{
          height: '48px',
          background: 'var(--bg-surface-raised)',
          borderTop: '1px solid var(--border-subtle)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 16px',
        }}
      >
        {/* Timecode */}
        <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: '#818cf8', fontWeight: 600 }}>
          {formatTime(timeline.currentTime)} / {formatTime(timeline.duration)}
        </div>

        {/* Playback Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <button
            className="btn btn-outline btn-sm"
            onClick={() => setPlayheadTime(0)}
            title="Start"
          >
            <SkipBack size={14} />
          </button>

          <button
            className="btn btn-primary btn-sm"
            onClick={togglePlay}
            style={{ width: '36px', height: '36px', borderRadius: '50%', padding: 0 }}
          >
            {timeline.isPlaying ? <Pause size={16} /> : <Play size={16} />}
          </button>

          <button
            className="btn btn-outline btn-sm"
            onClick={() => setPlayheadTime(timeline.duration)}
            title="End"
          >
            <SkipForward size={14} />
          </button>
        </div>

        {/* Volume & Fullscreen */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Volume2 size={16} color="var(--text-muted)" />
          <Maximize2 size={15} color="var(--text-muted)" style={{ cursor: 'pointer' }} />
        </div>
      </div>
    </div>
  );
};
