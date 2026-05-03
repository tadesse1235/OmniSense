import React from "react";

const panel = { background:"var(--panel-bg)", borderRadius:"16px", padding:"16px", border:"1px solid rgba(255,255,255,0.05)" };

export default function NetworkPanel({ networkData = {}, networkAlert }) {
  const { connections = [], stats = {} } = networkData;
  const unknown = connections.filter(c => !c.trusted);
  const trusted = connections.filter(c => c.trusted);

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

      {networkAlert && (
        <div style={{ background:"rgba(239,68,68,0.12)", border:"1px solid rgba(239,68,68,0.4)", borderRadius:"12px", padding:"12px 16px" }}>
          <strong style={{ color:"var(--danger)", fontSize:"13px" }}>🚨 {networkAlert}</strong>
        </div>
      )}

      <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:"10px" }}>
        <div style={{ ...panel, textAlign:"center" }}>
          <div style={{ fontSize:"20px", fontWeight:"bold", color:"var(--accent)" }}>{stats.mb_recv || 0} MB</div>
          <div style={{ fontSize:"11px", color:"var(--text-dim)" }}>Downloaded</div>
        </div>
        <div style={{ ...panel, textAlign:"center" }}>
          <div style={{ fontSize:"20px", fontWeight:"bold", color:"var(--success)" }}>{stats.mb_sent || 0} MB</div>
          <div style={{ fontSize:"11px", color:"var(--text-dim)" }}>Uploaded</div>
        </div>
      </div>

      {unknown.length > 0 && (
        <div style={panel}>
          <div style={{ fontSize:"12px", color:"var(--danger)", textTransform:"uppercase", marginBottom:"10px", fontWeight:"600" }}>
            Unknown Connections ({unknown.length})
          </div>
          {unknown.map((c,i) => (
            <div key={i} style={{ padding:"8px 10px", background:"rgba(239,68,68,0.08)", borderRadius:"8px", marginBottom:"6px", fontSize:"12px" }}>
              <div style={{ fontWeight:"bold", color:"var(--danger)" }}>{c.process}</div>
              <div style={{ color:"var(--text-dim)", marginTop:"2px" }}>{c.remote_ip}:{c.remote_port}</div>
            </div>
          ))}
        </div>
      )}

      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"10px", fontWeight:"600" }}>
          Active Connections ({connections.length})
        </div>
        <div style={{ maxHeight:"240px", overflowY:"auto", display:"flex", flexDirection:"column", gap:"6px" }}>
          {connections.slice(0,15).map((c,i) => (
            <div key={i} style={{ display:"flex", justifyContent:"space-between", alignItems:"center", padding:"7px 10px", background:"rgba(255,255,255,0.03)", borderRadius:"6px" }}>
              <div>
                <span style={{ fontSize:"12px", fontWeight:"600", color: c.trusted ? "var(--text-main)" : "var(--danger)" }}>{c.process}</span>
                <span style={{ fontSize:"11px", color:"var(--text-dim)", marginLeft:"8px" }}>{c.remote_ip}</span>
              </div>
              <span style={{ fontSize:"10px", padding:"2px 6px", borderRadius:"4px", background: c.trusted ? "rgba(16,185,129,0.1)" : "rgba(239,68,68,0.1)", color: c.trusted ? "var(--success)" : "var(--danger)" }}>
                {c.trusted ? "trusted" : "unknown"}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}