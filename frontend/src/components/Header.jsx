import React from 'react';
import { useAppStore } from '../stores/appStore';
import {
  Sparkles,
  Layers,
  Wand2,
  Sliders,
  Cpu,
  Download,
  FolderPlus,
  Play,
} from 'lucide-react';

export const Header = () => {
  const {
    currentMode,
    setMode,
    activeProject,
    openModal,
    systemStatus,
  } = useAppStore();

  const isMock = systemStatus?.summary?.mock_mode_active;
  const modelsReady = systemStatus?.summary?.models_available_count || 0;
  const modelsTotal = systemStatus?.summary?.models_total_count || 5;

  return (
    <header className="app-header">
      {/* Brand Logo & Name */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div
          style={{
            width: '36px',
            height: '36px',
            borderRadius: '10px',
            background: 'var(--gradient-brand)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 0 15px rgba(99, 102, 241, 0.5)',
          }}
        >
          <Sparkles size={20} color="#fff" />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 800, fontSize: '1.15rem', letterSpacing: '-0.02em' }}>
              ANTIGRAVITY
            </span>
            <span className="badge badge-primary" style={{ fontSize: '0.65rem' }}>
              AI v1.0
            </span>
          </div>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            {activeProject ? `Project: ${activeProject.name}` : 'Autonomous Video Editor'}
          </span>
        </div>
      </div>

      {/* Center: Mode Switcher */}
      <div className="mode-tabs">
        <button
          className={`mode-tab ${currentMode === 'auto' ? 'active' : ''}`}
          onClick={() => setMode('auto')}
        >
          <Wand2 size={15} />
          1-Click Auto
        </button>
        <button
          className={`mode-tab ${currentMode === 'guided' ? 'active' : ''}`}
          onClick={() => setMode('guided')}
        >
          <Layers size={15} />
          Guided
        </button>
        <button
          className={`mode-tab ${currentMode === 'pro' ? 'active' : ''}`}
          onClick={() => setMode('pro')}
        >
          <Sliders size={15} />
          Pro Timeline
        </button>
      </div>

      {/* Right: Actions & System Status */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        {/* System & Model Inspector Trigger */}
        <button
          className="btn btn-secondary btn-sm"
          onClick={() => openModal('system')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
        >
          <Cpu size={14} color={isMock ? '#fbbf24' : '#34d399'} />
          <span style={{ fontSize: '0.75rem' }}>
            {isMock ? 'Simulated AI' : `Models (${modelsReady}/${modelsTotal})`}
          </span>
        </button>

        {/* Export Button */}
        <button
          className="btn btn-primary btn-sm"
          onClick={() => openModal('export')}
        >
          <Download size={14} />
          Export
        </button>
      </div>
    </header>
  );
};
