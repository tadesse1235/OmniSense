import React, { useState } from 'react';

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

const PRESETS = ['Work Mode', 'Gaming Mode', 'Study Mode', 'Presentation'];

export default function WindowLayoutPanel({ layouts = [], onSave, onRestore, onDelete, lastResult }) {
  const [newName, setNewName] = useState('');

  const handleSave = (name) => {
    if (name.trim()) {
      onSave(name.trim());
      setNewName('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* Result feedback */}
      {lastResult && (
        <div style={{
          background: lastResult.error ? 'rgba(239,68,68,0.1)' : 'rgba(16,185,129,0.1)',
          border: `1px solid ${lastResult.error ? 'rgba(239,68,68,0.3)' : 'rgba(16,185,129,0.3)'}`,
          borderRadius: '10px', padding: '10px 14px',
          color: lastResult.error ? 'var(--danger)' : 'var(--success)',
          fontSize: '13px', fontWeight: 'bold'
        }}>
          {lastResult.error
            ? `❌ ${lastResult.error}`
            : lastResult.restored !== undefined
              ? `✅ Restored ${lastResult.restored} windows`
              : `✅ Saved "${lastResult.name}" (${lastResult.count} windows)`
          }
        </div>
      )}

      {/* Save new layout */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          📸 Capture Current Layout
        </div>
        <div style={{ display: 'flex', gap: '8px', marginBottom: '10px' }}>
          <input
            value={newName}
            onChange={e => setNewName(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSave(newName)}
            placeholder="Layout name..."
            style={{
              flex: 1, padding: '9px 12px', borderRadius: '8px',
              border: '1px solid rgba(255,255,255,0.08)',
              background: 'rgba(255,255,255,0.06)', color: 'white', fontSize: '13px', outline: 'none'
            }}
          />
          <button onClick={() => handleSave(newName)} style={{
            background: 'rgba(59,130,246,0.2)', border: '1px solid rgba(59,130,246,0.4)',
            color: 'var(--accent)', borderRadius: '8px', padding: '0 14px',
            cursor: 'pointer', fontWeight: 'bold', fontSize: '13px'
          }}>
            Save
          </button>
        </div>
        {/* Quick preset buttons */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
          {PRESETS.map(p => (
            <button key={p} onClick={() => handleSave(p)} style={{
              background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)',
              color: 'var(--text-dim)', borderRadius: '6px', padding: '5px 10px',
              cursor: 'pointer', fontSize: '11px', transition: 'all 0.2s'
            }}>
              {p}
            </button>
          ))}
        </div>
      </div>

      {/* Saved layouts */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          🗂 Saved Layouts ({layouts.length})
        </div>
        {layouts.length === 0 ? (
          <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>No layouts saved yet. Capture one above!</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {layouts.map((layout, i) => (
              <div key={i} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                padding: '10px 12px', background: 'rgba(255,255,255,0.04)', borderRadius: '10px'
              }}>
                <div>
                  <div style={{ fontSize: '13px', fontWeight: '600', color: 'var(--text-main)' }}>{layout.name}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text-dim)' }}>{layout.count} windows</div>
                </div>
                <div style={{ display: 'flex', gap: '6px' }}>
                  <button onClick={() => onRestore(layout.name)} style={{
                    background: 'rgba(16,185,129,0.15)', border: '1px solid rgba(16,185,129,0.3)',
                    color: 'var(--success)', borderRadius: '6px', padding: '5px 10px',
                    cursor: 'pointer', fontSize: '12px', fontWeight: 'bold'
                  }}>Restore</button>
                  <button onClick={() => onDelete(layout.name)} style={{
                    background: 'rgba(239,68,68,0.1)', border: 'none',
                    color: 'var(--danger)', borderRadius: '6px', padding: '5px 8px',
                    cursor: 'pointer', fontSize: '12px'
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
