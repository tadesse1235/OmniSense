import React from 'react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16'];

const panel = {
  background: 'var(--panel-bg)',
  borderRadius: '16px',
  padding: '16px',
  border: '1px solid rgba(255,255,255,0.05)',
};

const label = {
  fontSize: '12px',
  color: 'var(--text-dim)',
  textTransform: 'uppercase',
  letterSpacing: '1px',
  marginBottom: '12px',
  fontWeight: '600',
};

function fmtSeconds(s) {
  if (!s) return '0s';
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s / 60)}m`;
  return `${Math.floor(s / 3600)}h ${Math.floor((s % 3600) / 60)}m`;
}

const CustomTooltip = ({ active, payload, label: lbl }) => {
  if (active && payload && payload.length) {
    return (
      <div style={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', padding: '8px 12px' }}>
        <p style={{ color: 'var(--text-dim)', fontSize: '11px', marginBottom: '4px' }}>{lbl}</p>
        {payload.map((p, i) => (
          <p key={i} style={{ color: p.color, fontSize: '13px', fontWeight: 'bold' }}>
            {p.name}: {fmtSeconds(p.value)}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function AnalyticsPanel({ analyticsToday = [], moodToday = {}, distractionScore = {} }) {
  // Prepare bar chart data
  const barData = analyticsToday.slice(0, 8).map(d => ({
    name: d.app.length > 10 ? d.app.slice(0, 10) + '…' : d.app,
    seconds: d.seconds,
  }));

  // Prepare mood pie data
  const moodData = Object.entries(moodToday).map(([label, count]) => ({ name: label, value: count }));
  const moodColors = { positive: '#10b981', neutral: '#3b82f6', negative: '#ef4444' };

  const streak = distractionScore.streak ?? 0;
  const todayDistractions = distractionScore.today ?? 0;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>

      {/* App Usage Bar Chart */}
      <div style={panel}>
        <div style={label}>📊 App Usage Today</div>
        {barData.length === 0 ? (
          <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>No data yet — start using apps!</p>
        ) : (
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={barData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <YAxis tickFormatter={fmtSeconds} tick={{ fill: '#94a3b8', fontSize: 10 }} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="seconds" radius={[4, 4, 0, 0]}>
                {barData.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Mood Pie + Distraction Score side by side */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>

        {/* Mood Pie */}
        <div style={panel}>
          <div style={label}>🧠 Mood Today</div>
          {moodData.length === 0 ? (
            <p style={{ color: 'var(--text-dim)', fontSize: '12px' }}>No mood data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height={140}>
              <PieChart>
                <Pie data={moodData} cx="50%" cy="50%" innerRadius={35} outerRadius={55} paddingAngle={3} dataKey="value">
                  {moodData.map((entry, i) => (
                    <Cell key={i} fill={moodColors[entry.name] || COLORS[i]} />
                  ))}
                </Pie>
                <Legend
                  formatter={(val) => <span style={{ color: 'var(--text-dim)', fontSize: '11px' }}>{val}</span>}
                />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                  labelStyle={{ color: 'white' }}
                />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Distraction Score */}
        <div style={panel}>
          <div style={label}>🎯 Focus Score</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '8px' }}>
            <div style={{ textAlign: 'center' }}>
              <div style={{
                fontSize: '42px', fontWeight: 'bold',
                color: streak >= 3 ? 'var(--success)' : streak >= 1 ? 'var(--warning)' : 'var(--danger)'
              }}>
                {streak}
              </div>
              <div style={{ fontSize: '11px', color: 'var(--text-dim)' }}>day streak 🔥</div>
            </div>
            <div style={{
              background: todayDistractions === 0 ? 'rgba(16,185,129,0.1)' : 'rgba(239,68,68,0.1)',
              border: `1px solid ${todayDistractions === 0 ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)'}`,
              borderRadius: '8px', padding: '8px', textAlign: 'center'
            }}>
              <span style={{
                fontSize: '18px', fontWeight: 'bold',
                color: todayDistractions === 0 ? 'var(--success)' : 'var(--danger)'
              }}>
                {todayDistractions}
              </span>
              <div style={{ fontSize: '10px', color: 'var(--text-dim)' }}>violations today</div>
            </div>
          </div>
        </div>
      </div>

      {/* Top apps list */}
      {analyticsToday.length > 0 && (
        <div style={panel}>
          <div style={label}>⏱ Time Breakdown</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {analyticsToday.slice(0, 6).map((item, i) => {
              const total = analyticsToday.reduce((s, a) => s + a.seconds, 0);
              const pct = total > 0 ? Math.round((item.seconds / total) * 100) : 0;
              return (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <span style={{ fontSize: '12px', color: 'var(--text-main)', minWidth: '80px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {item.app}
                  </span>
                  <div style={{ flex: 1, background: 'rgba(255,255,255,0.05)', borderRadius: '4px', height: '6px', overflow: 'hidden' }}>
                    <div style={{ width: `${pct}%`, height: '100%', background: COLORS[i % COLORS.length], borderRadius: '4px', transition: 'width 0.5s ease' }} />
                  </div>
                  <span style={{ fontSize: '11px', color: 'var(--text-dim)', minWidth: '36px', textAlign: 'right' }}>
                    {fmtSeconds(item.seconds)}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
