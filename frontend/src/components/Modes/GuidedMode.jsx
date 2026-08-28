import React, { useState } from 'react';
import { useAppStore } from '../../stores/appStore';
import {
  Sparkles,
  Layers,
  Music,
  Smile,
  Video,
  Check,
  Play,
  ArrowRight,
  Download,
} from 'lucide-react';

export const GuidedMode = () => {
  const { openModal, setMode } = useAppStore();

  const [step, setStep] = useState(1);
  const [contentType, setContentType] = useState('vlog');
  const [mood, setMood] = useState('energetic');
  const [musicStyle, setMusicStyle] = useState('electronic');
  const [selectedVariation, setSelectedVariation] = useState(0);

  const contentTypes = [
    { id: 'vlog', name: 'Vlog & Story', desc: 'Narrative arc with B-roll cutaways & mood music' },
    { id: 'interview', name: 'Interview / Podcast', desc: 'Talking-head focus, jump cut cleanup, lower thirds' },
    { id: 'tutorial', name: 'Tutorial / Tech', desc: 'Screen zooms, animated callouts, crystal clear voice EQ' },
    { id: 'music_video', name: 'Music Video / Reel', desc: 'Heavy beat-synced cuts, RGB glitch & whip pans' },
  ];

  const moods = [
    { id: 'energetic', name: 'High Energy 🔥', desc: 'Fast pace, 1.5s cuts, punchy zooms' },
    { id: 'calm', name: 'Calm & Aesthetic 🌿', desc: 'Slow crossfades, natural colors, relaxing audio' },
    { id: 'dramatic', name: 'Cinematic & Dramatic 🎬', desc: 'Teal/Orange LUT, slow motion accents' },
    { id: 'informative', name: 'Clean & Corporate 💼', desc: 'Modern typography, neutral studio grade' },
  ];

  const variations = [
    {
      title: 'Variation A: Viral Social Cut',
      duration: '0:48',
      cuts: 22,
      style: 'Fast pacing with dynamic word-by-word karaoke subtitles and 128 BPM electronic backing.',
      rating: '98% Retention Predicted',
    },
    {
      title: 'Variation B: Balanced Narrative',
      duration: '1:14',
      cuts: 14,
      style: 'Moderate cuts with L-Cuts over speaker dialogue and smooth 0.4s crossfades.',
      rating: '92% Retention Predicted',
    },
    {
      title: 'Variation C: Cinematic Showcase',
      duration: '1:45',
      cuts: 9,
      style: 'Blockbuster Teal & Orange LUT with 35mm film grain, ambient synth soundtrack.',
      rating: '89% Retention Predicted',
    },
  ];

  return (
    <div style={{ flex: 1, padding: '30px', overflowY: 'auto', display: 'flex', justifyContent: 'center' }}>
      <div style={{ maxWidth: '840px', width: '100%', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        {/* Step Indicator */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 10px' }}>
          {[
            { num: 1, label: 'Content Type' },
            { num: 2, label: 'Mood & Style' },
            { num: 3, label: 'AI Variations' },
          ].map((s, idx) => (
            <div key={s.num} style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <div
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '50%',
                  background: step >= s.num ? 'var(--gradient-brand)' : 'var(--bg-surface-raised)',
                  color: '#fff',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 700,
                  fontSize: '0.85rem',
                  border: step === s.num ? '2px solid var(--accent-cyan)' : '1px solid var(--border-subtle)',
                }}
              >
                {s.num}
              </div>
              <span style={{ fontWeight: 600, fontSize: '0.88rem', color: step >= s.num ? 'var(--text-main)' : 'var(--text-muted)' }}>
                {s.label}
              </span>
              {idx < 2 && <div style={{ width: '40px', height: '1px', background: 'var(--border-subtle)', margin: '0 8px' }} />}
            </div>
          ))}
        </div>

        {/* STEP 1: CONTENT TYPE */}
        {step === 1 && (
          <div className="glass-panel" style={{ padding: '28px' }}>
            <h3 style={{ fontSize: '1.25rem', marginBottom: '6px' }}>What type of video are you creating?</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '20px' }}>
              Antigravity selects optimal editing templates, cut rhythms, and audio compression models based on your format.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px', marginBottom: '24px' }}>
              {contentTypes.map((t) => (
                <div
                  key={t.id}
                  className="glass-card"
                  onClick={() => setContentType(t.id)}
                  style={{
                    padding: '16px',
                    cursor: 'pointer',
                    borderColor: contentType === t.id ? 'var(--primary)' : 'var(--border-subtle)',
                    background: contentType === t.id ? 'rgba(99, 102, 241, 0.12)' : 'var(--bg-card)',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '0.98rem', marginBottom: '4px' }}>{t.name}</div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{t.desc}</div>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
              <button className="btn btn-primary" onClick={() => setStep(2)}>
                Continue to Mood <ArrowRight size={15} />
              </button>
            </div>
          </div>
        )}

        {/* STEP 2: MOOD & PACING */}
        {step === 2 && (
          <div className="glass-panel" style={{ padding: '28px' }}>
            <h3 style={{ fontSize: '1.25rem', marginBottom: '6px' }}>Select Target Mood & Vibe</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '20px' }}>
              Maps color grading LUTs, transition speeds, and background soundtrack ducking levels.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px', marginBottom: '24px' }}>
              {moods.map((m) => (
                <div
                  key={m.id}
                  className="glass-card"
                  onClick={() => setMood(m.id)}
                  style={{
                    padding: '16px',
                    cursor: 'pointer',
                    borderColor: mood === m.id ? 'var(--primary)' : 'var(--border-subtle)',
                    background: mood === m.id ? 'rgba(99, 102, 241, 0.12)' : 'var(--bg-card)',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '0.98rem', marginBottom: '4px' }}>{m.name}</div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{m.desc}</div>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <button className="btn btn-secondary" onClick={() => setStep(1)}>
                Back
              </button>
              <button className="btn btn-primary" onClick={() => setStep(3)}>
                Generate 3 Variations <Sparkles size={15} />
              </button>
            </div>
          </div>
        )}

        {/* STEP 3: 3 AI VARIATIONS GENERATED */}
        {step === 3 && (
          <div className="glass-panel" style={{ padding: '28px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
              <span className="badge badge-success">Generated 3 Edits</span>
              <h3 style={{ fontSize: '1.25rem' }}>Select Your Favorite Edit</h3>
            </div>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginBottom: '20px' }}>
              AI has generated 3 distinct variations based on your preferences. Choose one to export or fine-tune in Pro Mode.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginBottom: '24px' }}>
              {variations.map((v, idx) => (
                <div
                  key={idx}
                  className="glass-card"
                  onClick={() => setSelectedVariation(idx)}
                  style={{
                    padding: '18px',
                    cursor: 'pointer',
                    borderColor: selectedVariation === idx ? 'var(--primary)' : 'var(--border-subtle)',
                    background: selectedVariation === idx ? 'rgba(99, 102, 241, 0.12)' : 'var(--bg-card)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ fontWeight: 700, fontSize: '1.05rem' }}>{v.title}</span>
                      <span className="badge badge-cyan">{v.duration}</span>
                      <span className="badge badge-primary">{v.cuts} Cuts</span>
                    </div>
                    <span style={{ fontSize: '0.78rem', color: '#34d399', fontWeight: 600 }}>{v.rating}</span>
                  </div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{v.style}</div>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <button className="btn btn-secondary" onClick={() => setStep(2)}>
                Change Settings
              </button>
              <div style={{ display: 'flex', gap: '10px' }}>
                <button className="btn btn-outline" onClick={() => setMode('pro')}>
                  Open in Pro Timeline
                </button>
                <button className="btn btn-primary" onClick={() => openModal('export')}>
                  <Download size={15} /> Export Master
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
