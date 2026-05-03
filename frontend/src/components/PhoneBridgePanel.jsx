import React, { useState } from 'react';

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

export default function PhoneBridgePanel({
  bridgeStatus,
  phoneNotifications = [],
  onToggle,
  onAction,
}) {
  const [mode, setMode] = useState('kde');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* Connection Card */}
      <div style={panel}>
        <div style={{ fontSize: '14px', fontWeight: '700', color: 'var(--text-main)', marginBottom: '4px' }}>
          📱 Phone Bridge
        </div>
        <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginBottom: '14px' }}>
          Receive real SMS, calls & notifications from your Android phone.
        </div>

        {/* Mode selector */}
        <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
          {['kde', 'ntfy'].map(m => (
            <button key={m} onClick={() => setMode(m)} style={{
              flex: 1, padding: '8px', borderRadius: '8px', border: 'none', cursor: 'pointer',
              background: mode === m ? 'rgba(59,130,246,0.2)' : 'rgba(255,255,255,0.05)',
              color: mode === m ? 'var(--accent)' : 'var(--text-dim)',
              fontWeight: 'bold', fontSize: '12px'
            }}>
              {m === 'kde' ? '🔗 KDE Connect' : '📡 ntfy.sh'}
            </button>
          ))}
        </div>

        {/* Setup instructions */}
        <div style={{
          background: 'rgba(255,255,255,0.03)', borderRadius: '8px',
          padding: '10px 12px', marginBottom: '12px', fontSize: '11px',
          color: 'var(--text-dim)', lineHeight: '1.7'
        }}>
          {mode === 'kde' ? (
            <>
              <strong style={{ color: 'var(--text-main)' }}>Setup:</strong><br />
              1. Install <em>KDE Connect</em> on your Android phone<br />
              2. Install <em>KDE Connect</em> on this PC<br />
              3. Pair both devices on the same Wi-Fi<br />
              4. Enable bridge below
            </>
          ) : (
            <>
              <strong style={{ color: 'var(--text-main)' }}>Setup:</strong><br />
              1. Install <em>ntfy</em> app on your Android phone<br />
              2. Subscribe to topic: <code style={{ color: 'var(--accent)' }}>omnisense-phone</code><br />
              3. Send notifications from phone to that topic<br />
              4. Enable bridge below
            </>
          )}
        </div>

        <button onClick={() => onToggle(!bridgeStatus?.enabled, mode)} style={{
          width: '100%', padding: '10px', borderRadius: '10px', border: 'none', cursor: 'pointer',
          background: bridgeStatus?.enabled ? 'rgba(239,68,68,0.15)' : 'rgba(16,185,129,0.15)',
          color: bridgeStatus?.enabled ? 'var(--danger)' : 'var(--success)',
          fontWeight: 'bold', fontSize: '13px', transition: 'all 0.2s'
        }}>
          {bridgeStatus?.enabled ? '⏹ Disconnect Bridge' : '▶ Connect Bridge'}
        </button>

        {bridgeStatus?.enabled && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '8px' }}>
            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--success)', animation: 'pulseGlow 1.5s infinite' }} />
            <span style={{ fontSize: '11px', color: 'var(--success)', fontWeight: 'bold' }}>
              Connected via {bridgeStatus.mode?.toUpperCase()}
            </span>
          </div>
        )}
      </div>

      {/* Incoming Notifications */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '10px', fontWeight: '600' }}>
          📬 Phone Notifications ({phoneNotifications.length})
        </div>
        {phoneNotifications.length === 0 ? (
          <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>
            {bridgeStatus?.enabled ? 'Waiting for phone notifications…' : 'Connect bridge to receive notifications.'}
          </p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '300px', overflowY: 'auto' }}>
            {phoneNotifications.map((n, i) => (
              <div key={i} style={{
                padding: '10px 12px', borderRadius: '10px',
                background: n.type === 'call' ? 'rgba(16,185,129,0.08)' : 'rgba(59,130,246,0.08)',
                borderLeft: `3px solid ${n.type === 'call' ? 'var(--success)' : 'var(--accent)'}`,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 'bold', color: 'var(--text-main)' }}>
                    {n.type === 'call' ? '📞' : '💬'} {n.title || n.app}
                  </span>
                  <span style={{ fontSize: '10px', color: 'var(--text-dim)' }}>{n.source}</span>
                </div>
                {n.message && (
                  <div style={{ fontSize: '13px', color: 'var(--text-main)', lineHeight: '1.4' }}>
                    {n.message}
                  </div>
                )}
                {n.type === 'sms' && (
                  <button onClick={() => onAction(`type_reply|`)} style={{
                    marginTop: '6px', background: 'rgba(59,130,246,0.15)',
                    border: '1px solid rgba(59,130,246,0.3)', color: 'var(--accent)',
                    borderRadius: '6px', padding: '4px 10px', cursor: 'pointer', fontSize: '11px'
                  }}>
                    Reply
                  </button>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
