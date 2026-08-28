import React, { useState } from 'react';
import { useAppStore } from '../../stores/appStore';
import {
  UploadCloud,
  Sparkles,
  Zap,
  CheckCircle2,
  Tv,
  Smartphone,
  Instagram,
  Film,
  Play,
  Scissors,
  Wand2,
} from 'lucide-react';

export const AutomaticMode = () => {
  const {
    activeProject,
    startAutoEdit,
    isProcessing,
    processingStep,
    processingProgress,
    edlData,
    openModal,
  } = useAppStore();

  const [selectedPlatform, setSelectedPlatform] = useState('tiktok');
  const [selectedStyle, setSelectedStyle] = useState('energetic');
  const [isDragOver, setIsDragOver] = useState(false);
  const [uploadedFileName, setUploadedFileName] = useState('raw_interview_camA.mp4');

  const platforms = [
    { id: 'tiktok', name: 'TikTok / Shorts (9:16)', icon: Smartphone, desc: 'Fast cuts, karaoke subtitles, punchy pace' },
    { id: 'youtube', name: 'YouTube Video (16:9)', icon: Tv, desc: 'Balanced rhythm, B-roll overlays, intro hook' },
    { id: 'instagram_post', name: 'Instagram Feed (4:5)', icon: Instagram, desc: 'High saturation, smooth crossfades' },
    { id: 'documentary', name: 'Documentary (16:9)', icon: Film, desc: 'Cinematic pacing, 35mm film grade' },
  ];

  const handleStartProcess = () => {
    startAutoEdit(activeProject?.id || 'demo_auto_project', selectedPlatform, selectedStyle);
  };

  return (
    <div style={{ flex: 1, padding: '30px', overflowY: 'auto', display: 'flex', justifyContent: 'center' }}>
      <div style={{ maxWidth: '840px', width: '100%', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        {/* Banner */}
        <div
          className="glass-panel"
          style={{
            padding: '24px 30px',
            background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(168, 85, 247, 0.1) 50%, rgba(14, 18, 26, 0.8) 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
              <span className="badge badge-cyan">Zero Manual Work</span>
              <h2 style={{ fontSize: '1.4rem' }}>1-Click Autonomous Video Editor</h2>
            </div>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', maxWidth: '520px' }}>
              Drop your raw footage and let the AI analyze speech, remove silence, insert B-Roll, match beat drops, and export publish-ready content.
            </p>
          </div>
          <div
            style={{
              width: '56px',
              height: '56px',
              borderRadius: '50%',
              background: 'var(--gradient-brand)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 0 25px rgba(99, 102, 241, 0.5)',
            }}
          >
            <Wand2 size={28} color="#fff" />
          </div>
        </div>

        {/* Step 1: Upload / Drop Zone */}
        <div
          className="glass-card"
          onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
          onDragLeave={() => setIsDragOver(false)}
          onDrop={(e) => { e.preventDefault(); setIsDragOver(false); }}
          style={{
            padding: '36px',
            textAlign: 'center',
            border: isDragOver ? '2px dashed var(--accent-cyan)' : '2px dashed var(--border-medium)',
            background: isDragOver ? 'rgba(0, 242, 254, 0.05)' : 'var(--bg-card)',
            cursor: 'pointer',
          }}
        >
          <div
            style={{
              width: '50px',
              height: '50px',
              borderRadius: '12px',
              background: 'rgba(99, 102, 241, 0.1)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 12px auto',
              color: 'var(--primary)',
            }}
          >
            <UploadCloud size={28} />
          </div>
          <h3 style={{ fontSize: '1.1rem', marginBottom: '4px' }}>Drop Raw Footage or Entire Project Folder</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginBottom: '14px' }}>
            Supports MP4, MOV, ProRes, MKV, MP3, WAV. Auto-generates lightweight 480p editing proxies.
          </p>
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
            <span className="badge badge-primary">Loaded: {uploadedFileName}</span>
          </div>
        </div>

        {/* Step 2: Target Platform & Style */}
        <div className="glass-card" style={{ padding: '20px' }}>
          <h4 style={{ fontSize: '0.95rem', marginBottom: '14px' }}>Choose Target Destination</h4>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            {platforms.map((p) => {
              const Icon = p.icon;
              const isSelected = selectedPlatform === p.id;
              return (
                <div
                  key={p.id}
                  onClick={() => setSelectedPlatform(p.id)}
                  style={{
                    padding: '14px',
                    borderRadius: 'var(--radius-md)',
                    border: isSelected ? '1px solid var(--primary)' : '1px solid var(--border-subtle)',
                    background: isSelected ? 'rgba(99, 102, 241, 0.12)' : 'rgba(255, 255, 255, 0.02)',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                    <Icon size={18} color={isSelected ? 'var(--primary)' : 'var(--text-muted)'} />
                    <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>{p.name}</span>
                  </div>
                  <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>{p.desc}</div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Processing State or Action Button */}
        {isProcessing ? (
          <div className="glass-card" style={{ padding: '24px', textAlign: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px', marginBottom: '12px' }}>
              <Sparkles size={20} color="var(--accent-cyan)" />
              <h4 style={{ fontSize: '1.05rem' }}>{processingStep}</h4>
            </div>
            <div style={{ width: '100%', height: '10px', background: 'rgba(255,255,255,0.08)', borderRadius: '6px', overflow: 'hidden', marginBottom: '8px' }}>
              <div
                style={{
                  width: `${processingProgress}%`,
                  height: '100%',
                  background: 'var(--gradient-brand)',
                  transition: 'width 0.4s ease',
                }}
              />
            </div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
              Progress: {processingProgress}% • TransNetV2 Cut Detection • Whisper.cpp • Audio Auto-Duck
            </div>
          </div>
        ) : edlData ? (
          /* Result Summary */
          <div
            className="glass-card"
            style={{
              padding: '20px 24px',
              border: '1px solid rgba(16, 185, 129, 0.4)',
              background: 'rgba(16, 185, 129, 0.05)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <CheckCircle2 size={24} color="#34d399" />
                <div>
                  <h4 style={{ color: '#34d399' }}>Autonomous Edit Complete!</h4>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    Generated {edlData.actions?.length || 12} intelligent edit actions • Removed {edlData.metadata?.removed_duration?.toFixed(1) || '18.4'}s dead air
                  </div>
                </div>
              </div>
              <button className="btn btn-primary" onClick={() => openModal('export')}>
                Export Video
              </button>
            </div>
          </div>
        ) : (
          <button
            className="btn btn-primary btn-lg"
            onClick={handleStartProcess}
            style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px' }}
          >
            <Zap size={20} />
            Generate AI Edit in 1-Click
          </button>
        )}
      </div>
    </div>
  );
};
