import React, { useState } from 'react';

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

export default function ProcessManager({ snapshot = {}, onKillProcess, batteryWarning }) {
  const [confirmPid, setConfirmPid] = useState(null);

  const { cpu = 0, ram = 0, ram_used_gb = 0, ram_total_gb = 0,
          disk_percent = 0, disk_free_gb = 0, battery = null,
          top_processes = [] } = snapshot;

  const handleKill = (pid) => {
    if (confirmPid === pid) {
      onKillProcess(pid);
      setConfirmPid(null);
    } else {
      setConfirmPid(pid);
      setTimeout(() => setConfirmPid(null), 3000);
    }
  };

  const barColor = (val) => val > 85 ? 'var(--danger)' : val > 60 ? 'var(--warning)' : 'var(--success)';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* Battery Warning Banner */}
      {batteryWarning && (
        <div style={{
          background: 'rgba(245,158,11,0.15)', border: '1px solid rgba(245,158,11,0.4)',
          borderRadius: '12px', padding: '12px 16px', color: '#f59e0b', fontWeight: 'bold', fontSize: '13px'
        }}>
          ⚡ {batteryWarning}
        </div>
      )}

      {/* System Stats */}
      <div style={{ ...panel, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
        {[
          { label: 'CPU', value: cpu, suffix: '%' },
          { label: 'RAM', value: ram, suffix: `% (${ram_used_gb}/${ram_total_gb} GB)` },
          { label: 'Disk', value: disk_percent, suffix: `% (${disk_free_gb} GB free)` },
          battery ? { label: 'Battery', value: battery.percent, suffix: `% ${battery.plugged ? '🔌' : '🔋'}` } : null,
        ].filter(Boolean).map((stat, i) => (
          <div key={i}>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', textTransform: 'uppercase', marginBottom: '4px' }}>{stat.label}</div>
            <div style={{ fontSize: '18px', fontWeight: 'bold', color: barColor(stat.value), marginBottom: '4px' }}>
              {stat.value}{stat.suffix}
            </div>
            <div style={{ background: 'rgba(255,255,255,0.05)', borderRadius: '4px', height: '4px', overflow: 'hidden' }}>
              <div style={{ width: `${Math.min(stat.value, 100)}%`, height: '100%', background: barColor(stat.value), transition: 'width 0.5s ease', borderRadius: '4px' }} />
            </div>
          </div>
        ))}
      </div>

      {/* Process List */}
      <div style={panel}>
        <div style={{ fontSize: '12px', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '12px', fontWeight: '600' }}>
          🔧 Top Processes
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
          {/* Header */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 60px 60px 80px', gap: '8px', padding: '0 4px' }}>
            {['Process', 'CPU%', 'RAM%', ''].map((h, i) => (
              <span key={i} style={{ fontSize: '10px', color: 'var(--text-dim)', textTransform: 'uppercase', textAlign: i > 0 ? 'right' : 'left' }}>{h}</span>
            ))}
          </div>
          {top_processes.map((proc) => (
            <div key={proc.pid} style={{
              display: 'grid', gridTemplateColumns: '1fr 60px 60px 80px', gap: '8px',
              padding: '8px', borderRadius: '8px',
              background: proc.cpu > 50 ? 'rgba(239,68,68,0.08)' : 'rgba(255,255,255,0.03)',
              alignItems: 'center'
            }}>
              <span style={{ fontSize: '12px', color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {proc.name}
              </span>
              <span style={{ fontSize: '12px', fontWeight: 'bold', color: barColor(proc.cpu), textAlign: 'right' }}>
                {proc.cpu}%
              </span>
              <span style={{ fontSize: '12px', color: barColor(proc.ram), textAlign: 'right' }}>
                {proc.ram}%
              </span>
              <button
                onClick={() => handleKill(proc.pid)}
                style={{
                  background: confirmPid === proc.pid ? 'var(--danger)' : 'rgba(239,68,68,0.1)',
                  border: '1px solid rgba(239,68,68,0.3)',
                  color: confirmPid === proc.pid ? 'white' : 'var(--danger)',
                  borderRadius: '6px', padding: '4px 8px', fontSize: '11px',
                  cursor: 'pointer', fontWeight: 'bold', transition: 'all 0.2s'
                }}
              >
                {confirmPid === proc.pid ? 'Confirm?' : 'Kill'}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
