import React, { useState } from 'react';
import { useAppStore } from '../../stores/appStore';
import { PreviewPlayer } from '../Preview/PreviewPlayer';
import { AIAssistant } from '../AI/AIAssistant';
import { Timeline } from '../Timeline/Timeline';
import {
  Film,
  Type,
  Palette,
  Sparkles,
  Layers,
  Music,
  FolderOpen,
  Plus,
} from 'lucide-react';

export const ProMode = () => {
  const [activeTab, setActiveTab] = useState('media'); // 'media', 'effects', 'titles', 'color'

  const mediaFiles = [
    { name: 'CAM_A_Master.mp4', duration: '2:00', type: 'video', tag: 'A-Roll' },
    { name: 'CAM_B_Side.mp4', duration: '1:45', type: 'video', tag: 'B-Roll' },
    { name: 'Podcast_Mic_Audio.wav', duration: '2:00', type: 'audio', tag: 'Voice' },
    { name: 'LoFi_Synth_Track.mp3', duration: '2:30', type: 'audio', tag: 'Music' },
  ];

  const effects = [
    { name: 'Teal & Orange Grade', category: 'Color', badge: 'AI Auto' },
    { name: 'Smooth Crossfade (0.4s)', category: 'Transition', badge: 'Standard' },
    { name: 'Dynamic Whip Pan', category: 'Transition', badge: 'Motion' },
    { name: 'Karaoke Text Highlight', category: 'Titles', badge: 'TikTok' },
    { name: 'Speech Noise Suppression', category: 'Audio', badge: 'RNNoise' },
  ];

  return (
    <div className="pro-layout">
      {/* Top 3-Way Split: Left Media/Effects, Center Preview, Right AI Assistant */}
      <div className="pro-top-split">
        {/* Left Panel: Media Assets & Effects */}
        <div className="panel">
          <div className="panel-header">
            <div style={{ display: 'flex', gap: '8px' }}>
              <button
                className={`btn btn-sm ${activeTab === 'media' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setActiveTab('media')}
              >
                <Film size={13} /> Media
              </button>
              <button
                className={`btn btn-sm ${activeTab === 'effects' ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setActiveTab('effects')}
              >
                <Sparkles size={13} /> Effects
              </button>
            </div>
          </div>

          <div className="panel-body">
            {activeTab === 'media' ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontWeight: 600 }}>PROJECT BIN (4)</span>
                  <button className="btn btn-outline btn-sm" style={{ padding: '3px 8px' }}>
                    <Plus size={12} /> Import
                  </button>
                </div>
                {mediaFiles.map((file, idx) => (
                  <div
                    key={idx}
                    className="glass-card"
                    style={{
                      padding: '10px 12px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      cursor: 'grab',
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 600, fontSize: '0.82rem' }}>{file.name}</div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{file.duration}</div>
                    </div>
                    <span className="badge badge-primary">{file.tag}</span>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontWeight: 600, marginBottom: '4px' }}>
                  PRESETS & SHADERS
                </span>
                {effects.map((eff, idx) => (
                  <div
                    key={idx}
                    className="glass-card"
                    style={{
                      padding: '10px 12px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      cursor: 'grab',
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 600, fontSize: '0.82rem' }}>{eff.name}</div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{eff.category}</div>
                    </div>
                    <span className="badge badge-cyan">{eff.badge}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Center: Live Video Preview Canvas */}
        <PreviewPlayer />

        {/* Right: AI Director Chat Assistant */}
        <AIAssistant />
      </div>

      {/* Bottom: Multi-Track Timeline */}
      <Timeline />
    </div>
  );
};
