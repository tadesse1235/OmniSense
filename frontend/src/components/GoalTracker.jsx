import React, { useState } from "react";

const panel = { background:"var(--panel-bg)", borderRadius:"16px", padding:"16px", border:"1px solid rgba(255,255,255,0.05)" };

export default function GoalTracker({ goals = [], onAdd, onDelete }) {
  const [form, setForm] = useState({ goal_type:"min_time", target_app:"", target_minutes:60, label:"" });

  const handleAdd = () => {
    if (form.target_app.trim()) {
      onAdd({ ...form, label: form.label || form.target_app });
      setForm({ goal_type:"min_time", target_app:"", target_minutes:60, label:"" });
    }
  };

  const goalTypeLabels = { min_time:"Spend at least", max_time:"Spend no more than", avoid_before:"Avoid before hour" };
  const barColor = (g) => g.completed ? "var(--success)" : g.progress > 60 ? "var(--accent)" : g.progress > 30 ? "var(--warning)" : "var(--danger)";

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>Add Goal</div>
        <div style={{ display:"flex", flexDirection:"column", gap:"8px" }}>
          <select value={form.goal_type} onChange={e => setForm({...form, goal_type:e.target.value})} style={{ padding:"8px", borderRadius:"8px", background:"rgba(255,255,255,0.08)", color:"white", border:"none", fontSize:"13px" }}>
            <option value="min_time">Spend at least X minutes on app</option>
            <option value="max_time">Spend no more than X minutes on app</option>
            <option value="avoid_before">Avoid app before hour (24h)</option>
          </select>
          <input value={form.target_app} onChange={e => setForm({...form, target_app:e.target.value})} placeholder="App name (e.g. code, youtube, chrome)" style={{ padding:"9px 12px", borderRadius:"8px", border:"none", background:"rgba(255,255,255,0.08)", color:"white", fontSize:"13px", outline:"none" }} />
          <div style={{ display:"flex", gap:"8px" }}>
            <input type="number" value={form.target_minutes} onChange={e => setForm({...form, target_minutes:parseInt(e.target.value)||0})} placeholder="Minutes / Hour" style={{ flex:1, padding:"9px 12px", borderRadius:"8px", border:"none", background:"rgba(255,255,255,0.08)", color:"white", fontSize:"13px", outline:"none" }} />
            <input value={form.label} onChange={e => setForm({...form, label:e.target.value})} placeholder="Label (optional)" style={{ flex:2, padding:"9px 12px", borderRadius:"8px", border:"none", background:"rgba(255,255,255,0.08)", color:"white", fontSize:"13px", outline:"none" }} />
          </div>
          <button onClick={handleAdd} style={{ padding:"10px", borderRadius:"8px", background:"rgba(16,185,129,0.15)", color:"var(--success)", border:"1px solid rgba(16,185,129,0.3)", fontWeight:"bold", cursor:"pointer", fontSize:"13px" }}>
            + Add Goal
          </button>
        </div>
      </div>

      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          Today's Goals ({goals.filter(g=>g.completed).length}/{goals.length} done)
        </div>
        {goals.length === 0 ? (
          <p style={{ color:"var(--text-dim)", fontSize:"12px" }}>No goals set. Add one above!</p>
        ) : (
          <div style={{ display:"flex", flexDirection:"column", gap:"12px" }}>
            {goals.map((g, i) => (
              <div key={i} style={{ padding:"12px", background: g.completed ? "rgba(16,185,129,0.08)" : "rgba(255,255,255,0.03)", borderRadius:"10px", border:`1px solid ${g.completed ? "rgba(16,185,129,0.3)" : "rgba(255,255,255,0.05)"}` }}>
                <div style={{ display:"flex", justifyContent:"space-between", marginBottom:"8px" }}>
                  <div>
                    <span style={{ fontSize:"13px", fontWeight:"600", color:"var(--text-main)" }}>{g.label}</span>
                    <span style={{ fontSize:"11px", color:"var(--text-dim)", marginLeft:"8px" }}>{g.status_msg}</span>
                  </div>
                  <div style={{ display:"flex", alignItems:"center", gap:"8px" }}>
                    {g.completed && <span style={{ fontSize:"16px" }}>✅</span>}
                    <button onClick={() => onDelete(g.id)} style={{ background:"transparent", border:"none", color:"var(--danger)", cursor:"pointer", fontSize:"14px" }}>✕</button>
                  </div>
                </div>
                <div style={{ background:"rgba(255,255,255,0.05)", borderRadius:"4px", height:"8px", overflow:"hidden" }}>
                  <div style={{ width:`${g.progress}%`, height:"100%", background:barColor(g), borderRadius:"4px", transition:"width 0.5s ease" }} />
                </div>
                <div style={{ fontSize:"11px", color:"var(--text-dim)", marginTop:"4px", textAlign:"right" }}>{g.progress}%</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}