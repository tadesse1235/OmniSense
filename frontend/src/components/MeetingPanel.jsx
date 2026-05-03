import React, { useState } from 'react';

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

export default function MeetingPanel({
  isTranscribing,
  onToggleTranscription,
  transcriptionData,
  meetingNotes = [],
  onGetNotes,
}) {
  const [tab, setTab] = useState('live'); // 'live' | 'notes'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* Header + Toggle */}
      <div style={{ ...panel, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <div style={{ fontSize: '14px', fontWeight: '700', color: 'var(--text-main)' }}>🎙 Meeting Transcriber</div>
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '2px' }}>
            Powered by Whisper (local, offline)
          </div>
        </div>
        <button
          onClick={onToggleTranscription}
          style={{
            background: isTranscribing ? 'rgba(239,68,68,0.15)' : 'rgba(16,185,129,0.15)',
            border: `1px solid ${isTranscribing ? 'rgba(239,68,68,0.4)' : 'rgba(16,185,129,0.4)'}`,
            color: isTranscribing ? 'var(--danger)' : 'var(--success)',
            borderRadius: '10px', padding: '8px 16px', cursor: 'pointer',
            fontWeight: 'bold', fontSize: '13px', transition: 'all 0.2s'
          }}
        >
          {isTranscribing ? '⏹ Stop' : '▶ Start'}
        </button>
      </div>

      {/* Live indicator */}
      {isTranscribing && (
        <div style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)',
          borderRadius: '10px', padding: '8px 14px'
        }}>
          <div style={{
            width: '8px', height: '8px', borderRadius: '50%',
            background: 'var(--danger)', animation: 'pulseGlow 1s infinite'
          }} />
          <span style={{ fontSize: '12px', color: 'var(--danger)', fontWeight: 'bold' }}>LIVE — Recording mic audio</span>
        </div>
      )}

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '8px' }}>
        {['live', 'notes'].map(t => (
          <button key={t} onClick={() => { setTab(t); if (t === 'notes') onGetNotes(); }}
            style={{
              flex: 1, padding: '8px', borderRadius: '8px', border: 'none', cursor: 'pointer',
              background: tab === t ? 'rgba(59,130,246,0.2)' : 'rgba(255,255,255,0.05)',
              color: tab === t ? 'var(--accent)' : 'var(--text-dim)',
              fontWeight: 'bold', fontSize: '12px', transition: 'all 0.2s'
            }}>
            {t === 'live' ? '🔴 Live' : '📝 Saved Notes'}
          </button>
        ))}
      </div>

      {/* Live Transcript */}
      {tab === 'live' && (
        <div style={panel}>
          {!transcriptionData ? (
            <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>
              {isTranscribing ? 'Listening… transcript will appear here.' : 'Start transcription to see live text.'}
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {transcriptionData.summary && (
                <div style={{
                  background: 'rgba(59,130,246,0.1)', border: '1px solid rgba(59,130,246,0.3)',
                  borderRadius: '10px', padding: '10px 14px'
                }}>
                  <div style={{ fontSize: '11px', color: 'var(--accent)', fontWeight: 'bold', marginBottom: '4px' }}>📌 SUMMARY</div>
                  <div style={{ fontSize: '13px', color: 'var(--text-main)', lineHeight: '1.5' }}>{transcriptionData.summary}</div>
                </div>
              )}
              <div>
                <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginBottom: '6px', textTransform: 'uppercase' }}>Latest chunk</div>
                <div style={{ fontSize: '13px', color: 'var(--text-main)', lineHeight: '1.6', fontStyle: 'italic' }}>
                  "{transcriptionData.chunk}"
                </div>
              </div>
              {transcriptionData.full && (
                <div style={{ maxHeight: '120px', overflowY: 'auto' }}>
                  <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginBottom: '6px', textTransform: 'uppercase' }}>Full transcript</div>
                  <div style={{ fontSize: '12px', color: 'var(--text-dim)', lineHeight: '1.6' }}>{transcriptionData.full}</div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Saved Notes */}
      {tab === 'notes' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {meetingNotes.length === 0 ? (
            <div style={{ ...panel, color: 'var(--text-dim)', fontSize: '12px' }}>No saved meeting notes yet.</div>
          ) : (
            meetingNotes.map((note, i) => (
              <div key={i} style={panel}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 'bold', color: 'var(--accent)' }}>{note.app_name}</span>
                  <span style={{ fontSize: '11px', color: 'var(--text-dim)' }}>{note.timestamp?.slice(0, 16)}</span>
                </div>
                {note.summary && (
                  <div style={{ fontSize: '13px', color: 'var(--text-main)', lineHeight: '1.5', marginBottom: '8px' }}>
                    📌 {note.summary}
                  </div>
                )}
                <details>
                  <summary style={{ fontSize: '11px', color: 'var(--text-dim)', cursor: 'pointer' }}>Full transcript</summary>
                  <div style={{ fontSize: '12px', color: 'var(--text-dim)', marginTop: '6px', lineHeight: '1.6' }}>{note.transcript}</div>
                </details>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
