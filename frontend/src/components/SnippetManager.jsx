import React, { useState } from 'react';

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

const inputStyle = {
  flex: 1, padding: '9px 12px', borderRadius: '8px',
  border: '1px solid rgba(255,255,255,0.08)',
  background: 'rgba(255,255,255,0.06)', color: 'white',
  fontSize: '13px', outline: 'none',
};

export default function SnippetManager({ snippets = [], onAdd, onDelete, onExpand }) {
  const [trigger, setTrigger] = useState('');
  const [expansion, setExpansion] = useState('');
  const [expandInput, setExpandInput] = useState('');

  const handleAdd = () => {
    if (trigger.trim() && expansion.trim()) {
      onAdd(trigger.trim(), expansion.trim());
      setTrigger('');
      setExpansion('');
    }
  };

  const handleExpand = () => {
    if (expandInput.trim()) {
      onExpand(expandInput.trim());
      setExpandInput('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* Quick Expand Bar */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          ⚡ Quick Expand
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <input
            style={inputStyle}
            value={expandInput}
            onChange={e => setExpandInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleExpand()}
            placeholder="Type snippet trigger (e.g. /email)"
          />
          <button onClick={handleExpand} style={{
            background: 'rgba(59,130,246,0.2)', border: '1px solid rgba(59,130,246,0.4)',
            color: 'var(--accent)', borderRadius: '8px', padding: '0 14px',
            cursor: 'pointer', fontWeight: 'bold', fontSize: '13px'
          }}>
            Expand
          </button>
        </div>
        <p style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '6px' }}>
          Pastes the expansion at your cursor position in any app.
        </p>
      </div>

      {/* Add Snippet */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          ➕ New Snippet
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <input
            style={inputStyle}
            value={trigger}
            onChange={e => setTrigger(e.target.value)}
            placeholder="Trigger (e.g. /email, /sig, /addr)"
          />
          <textarea
            style={{ ...inputStyle, resize: 'vertical', minHeight: '70px', fontFamily: 'inherit' }}
            value={expansion}
            onChange={e => setExpansion(e.target.value)}
            placeholder="Expansion text (what gets pasted)"
          />
          <button onClick={handleAdd} style={{
            background: 'rgba(16,185,129,0.15)', border: '1px solid rgba(16,185,129,0.4)',
            color: 'var(--success)', borderRadius: '8px', padding: '10px',
            cursor: 'pointer', fontWeight: 'bold', fontSize: '13px'
          }}>
            + Save Snippet
          </button>
        </div>
      </div>

      {/* Snippet List */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          📋 Saved Snippets ({snippets.length})
        </div>
        {snippets.length === 0 ? (
          <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>No snippets yet. Add one above!</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '240px', overflowY: 'auto' }}>
            {snippets.map((s, i) => (
              <div key={i} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start',
                padding: '10px 12px', background: 'rgba(255,255,255,0.04)',
                borderRadius: '10px', gap: '10px'
              }}>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <span style={{
                    display: 'inline-block', background: 'rgba(59,130,246,0.15)',
                    color: 'var(--accent)', borderRadius: '5px', padding: '2px 7px',
                    fontSize: '12px', fontWeight: 'bold', marginBottom: '4px', fontFamily: 'monospace'
                  }}>
                    {s.trigger}
                  </span>
                  <div style={{ fontSize: '12px', color: 'var(--text-dim)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {s.expansion}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '6px', flexShrink: 0 }}>
                  <button onClick={() => onExpand(s.trigger)} style={{
                    background: 'rgba(59,130,246,0.1)', border: 'none', color: 'var(--accent)',
                    borderRadius: '6px', padding: '4px 8px', cursor: 'pointer', fontSize: '12px'
                  }}>Use</button>
                  <button onClick={() => onDelete(s.trigger)} style={{
                    background: 'rgba(239,68,68,0.1)', border: 'none', color: 'var(--danger)',
                    borderRadius: '6px', padding: '4px 8px', cursor: 'pointer', fontSize: '12px'
                  }}>✕</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
