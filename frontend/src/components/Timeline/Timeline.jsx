import React, { useRef } from 'react';
import { useAppStore } from '../../stores/appStore';
import {
  Scissors,
  Split,
  ZoomIn,
  ZoomOut,
  Magnet,
  Trash2,
  Volume2,
  Eye,
  Lock,
} from 'lucide-react';

export const Timeline = () => {
  const { timeline, setPlayheadTime, setTimelineZoom } = useAppStore();
  const timelineRef = useRef(null);

  const duration = timeline.duration || 120;
  const zoom = timeline.zoom || 1.0;
  const pixelsPerSecond = 8 * zoom;
  const totalWidth = Math.max(800, duration * pixelsPerSecond);

  const handleTimelineClick = (e) => {
    if (!timelineRef.current) return;
    const rect = timelineRef.current.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const newTime = Math.max(0, Math.min(duration, clickX / pixelsPerSecond));
    setPlayheadTime(newTime);
  };

  return (
    <div className="timeline-container">
      {/* Timeline Toolbar */}
      <div className="timeline-toolbar">
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <button className="btn btn-outline btn-sm" title="Split at playhead">
            <Scissors size={13} />
            Split
          </button>
          <button className="btn btn-outline btn-sm" title="Ripple Delete">
            <Trash2 size={13} />
            Delete
          </button>
          <button className="btn btn-outline btn-sm" title="Snap to Cuts">
            <Magnet size={13} color="var(--primary)" />
            Snapping
          </button>
        </div>

        {/* Zoom Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <button
            className="btn btn-outline btn-sm"
            onClick={() => setTimelineZoom(zoom - 0.2)}
            disabled={zoom <= 0.4}
          >
            <ZoomOut size={13} />
          </button>
          <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
            {Math.round(zoom * 100)}%
          </span>
          <button
            className="btn btn-outline btn-sm"
            onClick={() => setTimelineZoom(zoom + 0.2)}
            disabled={zoom >= 3.0}
          >
            <ZoomIn size={13} />
          </button>
        </div>
      </div>

      {/* Tracks & Ruler Area */}
      <div className="timeline-tracks-area">
        <div style={{ display: 'flex', width: '100%', minWidth: `${totalWidth + 140}px` }}>
          {/* Left Track Headers */}
          <div
            style={{
              width: '140px',
              flexShrink: 0,
              background: '#0a0e17',
              borderRight: '1px solid var(--border-subtle)',
              position: 'sticky',
              left: 0,
              zIndex: 30,
            }}
          >
            {/* Top Ruler Placeholder Header */}
            <div style={{ height: '24px', borderBottom: '1px solid var(--border-subtle)' }} />

            {/* Track Headers */}
            {timeline.tracks.map((track) => (
              <div
                key={track.id}
                style={{
                  height: '52px',
                  marginBottom: '4px',
                  padding: '6px 10px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  background: 'rgba(255,255,255,0.02)',
                  borderBottom: '1px solid rgba(255,255,255,0.03)',
                }}
              >
                <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-main)' }}>
                  {track.name}
                </span>
                <div style={{ display: 'flex', gap: '6px', marginTop: '4px' }}>
                  <Eye size={11} color="var(--text-dim)" style={{ cursor: 'pointer' }} />
                  <Volume2 size={11} color="var(--text-dim)" style={{ cursor: 'pointer' }} />
                  <Lock size={11} color="var(--text-dim)" style={{ cursor: 'pointer' }} />
                </div>
              </div>
            ))}
          </div>

          {/* Right Scrollable Canvas Area */}
          <div
            ref={timelineRef}
            onClick={handleTimelineClick}
            style={{ flex: 1, position: 'relative', width: `${totalWidth}px` }}
          >
            {/* Playhead Indicator Line */}
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: `${timeline.currentTime * pixelsPerSecond}px`,
                width: '2px',
                background: '#ff0055',
                zIndex: 25,
                pointerEvents: 'none',
                boxShadow: '0 0 10px #ff0055',
              }}
            >
              {/* Playhead Handle Top */}
              <div
                style={{
                  width: '12px',
                  height: '14px',
                  background: '#ff0055',
                  position: 'absolute',
                  top: 0,
                  left: '-5px',
                  clipPath: 'polygon(0% 0%, 100% 0%, 100% 70%, 50% 100%, 0% 70%)',
                }}
              />
            </div>

            {/* Time Ruler */}
            <div className="timeline-ruler">
              {Array.from({ length: Math.ceil(duration / 10) + 1 }).map((_, i) => (
                <div
                  key={i}
                  style={{
                    position: 'absolute',
                    left: `${i * 10 * pixelsPerSecond}px`,
                    paddingLeft: '4px',
                    borderLeft: '1px solid rgba(255,255,255,0.15)',
                    height: '100%',
                  }}
                >
                  {i * 10}s
                </div>
              ))}
            </div>

            {/* Tracks */}
            {timeline.tracks.map((track) => (
              <div key={track.id} className="timeline-track">
                {track.clips.map((clip) => {
                  const clipLeft = clip.start * pixelsPerSecond;
                  const clipWidth = clip.duration * pixelsPerSecond;
                  return (
                    <div
                      key={clip.id}
                      className={`timeline-clip ${clip.type}`}
                      style={{
                        left: `${clipLeft}px`,
                        width: `${clipWidth}px`,
                      }}
                      title={`${clip.name} (${clip.duration}s)`}
                    >
                      <span style={{ whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                        {clip.name}
                      </span>
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
