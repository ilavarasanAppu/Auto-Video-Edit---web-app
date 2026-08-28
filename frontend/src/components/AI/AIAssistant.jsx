import React, { useState } from 'react';
import { useAppStore } from '../../stores/appStore';
import {
  Sparkles,
  Send,
  Wand2,
  Scissors,
  Music,
  Palette,
  Volume2,
} from 'lucide-react';

export const AIAssistant = () => {
  const { chatMessages, sendChatMessage, isChatLoading } = useAppStore();
  const [inputVal, setInputVal] = useState('');

  const quickPrompts = [
    { label: 'Cut dead air', icon: Scissors, prompt: 'Remove all dead air and silent pauses over 0.4s' },
    { label: 'More energetic', icon: Wand2, prompt: 'Make the pacing more energetic with 2-3s cuts' },
    { label: 'Add B-Roll', icon: Sparkles, prompt: 'Insert relevant B-Roll footage over dialogue' },
    { label: 'Sync to beat', icon: Music, prompt: 'Match clip transition points to beat drops' },
    { label: 'Teal & Orange', icon: Palette, prompt: 'Apply cinematic Teal & Orange LUT color grade' },
  ];

  const handleSend = () => {
    if (!inputVal.trim() || isChatLoading) return;
    sendChatMessage(inputVal);
    setInputVal('');
  };

  const handleQuickPrompt = (prompt) => {
    sendChatMessage(prompt);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', background: 'var(--bg-surface)' }}>
      {/* Header */}
      <div className="panel-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Sparkles size={14} color="var(--primary)" />
          <span>AI Director Assistant</span>
        </div>
        <span className="badge badge-primary" style={{ fontSize: '0.65rem' }}>Active</span>
      </div>

      {/* Messages Scroll Area */}
      <div style={{ flex: 1, padding: '14px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {chatMessages.map((msg) => {
          const isAI = msg.sender === 'ai';
          return (
            <div
              key={msg.id}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignSelf: isAI ? 'flex-start' : 'flex-end',
                maxWidth: '90%',
              }}
            >
              <div
                style={{
                  padding: '10px 14px',
                  borderRadius: isAI ? '4px 14px 14px 14px' : '14px 4px 14px 14px',
                  background: isAI ? 'rgba(99, 102, 241, 0.12)' : 'var(--gradient-brand)',
                  border: isAI ? '1px solid rgba(99, 102, 241, 0.25)' : 'none',
                  color: '#fff',
                  fontSize: '0.82rem',
                  lineHeight: '1.45',
                  boxShadow: '0 2px 8px rgba(0, 0, 0, 0.2)',
                }}
              >
                {msg.text}
              </div>
              <span style={{ fontSize: '0.65rem', color: 'var(--text-dim)', marginTop: '2px', alignSelf: isAI ? 'flex-start' : 'flex-end' }}>
                {msg.timestamp}
              </span>
            </div>
          );
        })}
        {isChatLoading && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
            <Sparkles size={13} className="spin" />
            AI Director is refining the edit decisions...
          </div>
        )}
      </div>

      {/* Quick Prompt Chips */}
      <div
        style={{
          padding: '8px 12px',
          borderTop: '1px solid var(--border-subtle)',
          display: 'flex',
          gap: '6px',
          overflowX: 'auto',
          background: 'rgba(0, 0, 0, 0.2)',
        }}
      >
        {quickPrompts.map((qp, idx) => {
          const Icon = qp.icon;
          return (
            <button
              key={idx}
              className="btn btn-outline btn-sm"
              onClick={() => handleQuickPrompt(qp.prompt)}
              style={{ padding: '4px 8px', fontSize: '0.7rem', flexShrink: 0 }}
            >
              <Icon size={11} />
              {qp.label}
            </button>
          );
        })}
      </div>

      {/* Input Form */}
      <div
        style={{
          padding: '10px',
          borderTop: '1px solid var(--border-subtle)',
          background: 'var(--bg-surface-raised)',
          display: 'flex',
          gap: '8px',
        }}
      >
        <input
          type="text"
          placeholder="Instruct AI (e.g. Add lower thirds)..."
          value={inputVal}
          onChange={(e) => setInputVal(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          style={{
            flex: 1,
            background: 'rgba(255, 255, 255, 0.05)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-sm)',
            padding: '8px 12px',
            color: '#fff',
            fontSize: '0.8rem',
            outline: 'none',
          }}
        />
        <button
          className="btn btn-primary btn-sm"
          onClick={handleSend}
          disabled={isChatLoading || !inputVal.trim()}
          style={{ padding: '0 12px' }}
        >
          <Send size={14} />
        </button>
      </div>
    </div>
  );
};
