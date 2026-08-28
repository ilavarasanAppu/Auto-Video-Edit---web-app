import React, { useState, useEffect } from 'react';
import { useAppStore } from '../stores/appStore';
import {
  X,
  CheckCircle2,
  AlertCircle,
  Download,
  FolderOpen,
  Cpu,
  HardDrive,
  RefreshCw,
  Zap,
} from 'lucide-react';

export const SystemModal = () => {
  const {
    activeModal,
    closeModal,
    systemStatus,
    fetchSystemStatus,
    assignModelPath,
    downloadModel,
  } = useAppStore();

  const [activeTab, setActiveTab] = useState('models'); // 'models', 'libs', 'hardware'
  const [selectedModelId, setSelectedModelId] = useState(null);
  const [pathInput, setPathInput] = useState('');
  const [actionMsg, setActionMsg] = useState(null);
  const [isBusy, setIsBusy] = useState(false);

  useEffect(() => {
    if (activeModal === 'system') {
      fetchSystemStatus();
    }
  }, [activeModal]);

  if (activeModal !== 'system') return null;

  const handleAssignPath = async (modelId) => {
    if (!pathInput.trim()) return;
    setIsBusy(true);
    try {
      const res = await assignModelPath(modelId, pathInput.trim());
      setActionMsg({ type: 'success', text: `✓ Path assigned successfully for ${modelId}!` });
      setSelectedModelId(null);
      setPathInput('');
    } catch (e) {
      setActionMsg({ type: 'error', text: `✗ Failed: ${e.response?.data?.detail || e.message}` });
    } finally {
      setIsBusy(false);
    }
  };

  const handleTriggerDownload = async (modelId) => {
    setIsBusy(true);
    try {
      await downloadModel(modelId);
      setActionMsg({ type: 'success', text: `✓ Download started in background for ${modelId}` });
    } catch (e) {
      setActionMsg({ type: 'error', text: `✗ Download request failed: ${e.message}` });
    } finally {
      setIsBusy(false);
    }
  };

  const models = systemStatus?.models || [];
  const libs = systemStatus?.libraries || [];
  const ffmpeg = systemStatus?.ffmpeg || {};
  const hw = systemStatus?.hardware || {};

  return (
    <div className="modal-overlay" onClick={closeModal}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '18px 24px',
            borderBottom: '1px solid var(--border-subtle)',
            background: 'var(--bg-surface-raised)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Cpu size={20} color="var(--primary)" />
            <h3 style={{ fontSize: '1.1rem' }}>AI Models & System Dependencies</h3>
          </div>
          <button
            className="btn btn-outline btn-sm"
            onClick={closeModal}
            style={{ borderRadius: '50%', width: '32px', height: '32px', padding: 0 }}
          >
            <X size={16} />
          </button>
        </div>

        {/* Tab Selection */}
        <div
          style={{
            display: 'flex',
            padding: '10px 24px',
            background: 'rgba(10, 14, 22, 0.5)',
            borderBottom: '1px solid var(--border-subtle)',
            gap: '8px',
          }}
        >
          <button
            className={`btn btn-sm ${activeTab === 'models' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab('models')}
          >
            AI Models ({models.filter((m) => m.status === 'ready').length}/{models.length})
          </button>
          <button
            className={`btn btn-sm ${activeTab === 'libs' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab('libs')}
          >
            Python Libs & FFmpeg
          </button>
          <button
            className={`btn btn-sm ${activeTab === 'hardware' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab('hardware')}
          >
            Hardware & Profile
          </button>
          <button
            className="btn btn-outline btn-sm"
            onClick={fetchSystemStatus}
            style={{ marginLeft: 'auto' }}
            title="Refresh Status"
          >
            <RefreshCw size={13} />
          </button>
        </div>

        {/* Alert Notification */}
        {actionMsg && (
          <div
            style={{
              padding: '10px 24px',
              fontSize: '0.85rem',
              background: actionMsg.type === 'success' ? 'rgba(16, 185, 129, 0.15)' : 'rgba(244, 63, 94, 0.15)',
              color: actionMsg.type === 'success' ? '#34d399' : '#fb7185',
              borderBottom: '1px solid var(--border-subtle)',
            }}
          >
            {actionMsg.text}
          </div>
        )}

        {/* Body */}
        <div style={{ padding: '20px 24px', overflowY: 'auto', maxHeight: '55vh' }}>
          {/* TAB 1: AI MODELS */}
          {activeTab === 'models' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div
                style={{
                  background: 'rgba(99, 102, 241, 0.08)',
                  padding: '12px 16px',
                  borderRadius: 'var(--radius-md)',
                  border: '1px solid rgba(99, 102, 241, 0.2)',
                  fontSize: '0.82rem',
                  color: 'var(--text-muted)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#818cf8', fontWeight: 600, marginBottom: '4px' }}>
                  <Zap size={14} />
                  Zero Mandatory Setup: Dual Real AI & Instant Simulation
                </div>
                If models are missing, Antigravity uses high-fidelity neural mock heuristics. You can download the weights or assign your existing local model files below.
              </div>

              {models.map((model) => (
                <div
                  key={model.id}
                  className="glass-card"
                  style={{
                    padding: '14px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                    borderColor: model.status === 'ready' ? 'rgba(16, 185, 129, 0.3)' : 'var(--border-subtle)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>{model.name}</span>
                        <span className={`badge ${model.status === 'ready' ? 'badge-success' : 'badge-warning'}`}>
                          {model.status === 'ready' ? 'Ready on Disk' : 'Missing (Mock Fallback)'}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                        {model.task} • {model.size_mb} MB • {model.recommended_for}
                      </div>
                    </div>

                    <div style={{ display: 'flex', gap: '6px' }}>
                      <button
                        className="btn btn-secondary btn-sm"
                        onClick={() => setSelectedModelId(selectedModelId === model.id ? null : model.id)}
                      >
                        <FolderOpen size={13} />
                        Assign Path
                      </button>
                      <button
                        className="btn btn-primary btn-sm"
                        disabled={isBusy || model.status === 'ready'}
                        onClick={() => handleTriggerDownload(model.id)}
                      >
                        <Download size={13} />
                        {model.status === 'ready' ? 'Downloaded' : 'Download'}
                      </button>
                    </div>
                  </div>

                  <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', wordBreak: 'break-all' }}>
                    Path: {model.current_path}
                  </div>

                  {/* Assign Path Input Toggle */}
                  {selectedModelId === model.id && (
                    <div
                      style={{
                        marginTop: '8px',
                        padding: '10px',
                        background: 'rgba(0, 0, 0, 0.3)',
                        borderRadius: 'var(--radius-sm)',
                        display: 'flex',
                        gap: '8px',
                      }}
                    >
                      <input
                        type="text"
                        placeholder={`e.g. C:\\Models\\${model.file_name}`}
                        value={pathInput}
                        onChange={(e) => setPathInput(e.target.value)}
                        style={{
                          flex: 1,
                          background: 'rgba(255, 255, 255, 0.05)',
                          border: '1px solid var(--border-medium)',
                          borderRadius: 'var(--radius-sm)',
                          padding: '6px 10px',
                          color: '#fff',
                          fontSize: '0.8rem',
                          fontFamily: 'var(--font-mono)',
                        }}
                      />
                      <button
                        className="btn btn-accent btn-sm"
                        onClick={() => handleAssignPath(model.id)}
                        disabled={isBusy}
                      >
                        Save Path
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {/* TAB 2: LIBRARIES & FFMPEG */}
          {activeTab === 'libs' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* FFmpeg Status */}
              <div className="glass-card" style={{ padding: '14px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <HardDrive size={18} color="var(--primary)" />
                    <span style={{ fontWeight: 600 }}>FFmpeg Media Engine</span>
                  </div>
                  <span className={`badge ${ffmpeg.available ? 'badge-success' : 'badge-rose'}`}>
                    {ffmpeg.available ? 'Installed & Ready' : 'Not Found'}
                  </span>
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Binary Path: <code style={{ color: '#818cf8' }}>{ffmpeg.ffmpeg_path}</code>
                </div>
                {!ffmpeg.available && (
                  <div style={{ fontSize: '0.75rem', color: '#fbbf24', marginTop: '6px' }}>
                    {ffmpeg.instructions}
                  </div>
                )}
              </div>

              {/* Libraries List */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <h4 style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Python Dependencies
                </h4>
                {libs.map((lib) => (
                  <div
                    key={lib.name}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '8px 12px',
                      background: 'rgba(255, 255, 255, 0.02)',
                      border: '1px solid var(--border-subtle)',
                      borderRadius: 'var(--radius-sm)',
                      fontSize: '0.82rem',
                    }}
                  >
                    <div>
                      <span style={{ fontWeight: 600, marginRight: '8px' }}>{lib.name}</span>
                      <span style={{ color: 'var(--text-dim)', fontSize: '0.75rem' }}>({lib.purpose})</span>
                    </div>
                    <div>
                      {lib.installed ? (
                        <span style={{ color: '#34d399', display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <CheckCircle2 size={14} />
                          {lib.version || 'OK'}
                        </span>
                      ) : (
                        <span style={{ color: lib.required ? '#f43f5e' : '#fbbf24', display: 'flex', alignItems: 'center', gap: '4px' }}>
                          <AlertCircle size={14} />
                          {lib.required ? 'Required' : 'Optional AI'}
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 3: HARDWARE */}
          {activeTab === 'hardware' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div className="glass-card" style={{ padding: '16px' }}>
                <h4 style={{ marginBottom: '10px' }}>System Diagnostics</h4>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', fontSize: '0.85rem' }}>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Operating System:</span>
                    <div style={{ fontWeight: 600 }}>{hw.os || 'Windows'}</div>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Python Runtime:</span>
                    <div style={{ fontWeight: 600 }}>{hw.python_version || '3.11+'}</div>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>Compute Device:</span>
                    <div style={{ fontWeight: 600 }}>{hw.device_name || 'CPU Mode'}</div>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)' }}>System RAM:</span>
                    <div style={{ fontWeight: 600 }}>{hw.ram_total_gb ? `${hw.ram_total_gb} GB` : '4+ GB'}</div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div
          style={{
            padding: '14px 24px',
            borderTop: '1px solid var(--border-subtle)',
            background: 'var(--bg-surface-raised)',
            display: 'flex',
            justifyContent: 'flex-end',
          }}
        >
          <button className="btn btn-secondary" onClick={closeModal}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
