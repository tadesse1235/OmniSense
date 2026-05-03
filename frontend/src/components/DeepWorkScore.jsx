import React from "react";
import { RadialBarChart, RadialBar, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from "recharts";

const panel = { background:"var(--panel-bg)", borderRadius:"16px", padding:"16px", border:"1px solid rgba(255,255,255,0.05)" };

export default function DeepWorkScore({ score = {}, weeklyScores = [] }) {
  const { score:val=0, grade="?", message="", productive_minutes=0, entertainment_minutes=0, distraction_count=0, focus_sessions=0, breakdown={} } = score;

  const scoreColor = val >= 80 ? "#10b981" : val >= 60 ? "#3b82f6" : val >= 40 ? "#f59e0b" : "#ef4444";
  const radialData = [{ name:"Score", value:val, fill:scoreColor }];

  const barData = weeklyScores.map(s => ({
    day: s.day ? s.day.slice(5) : "",
    score: s.score,
    grade: s.grade,
  }));

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

      <div style={{ ...panel, textAlign:"center" }}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"8px", fontWeight:"600" }}>Today's Deep Work Score</div>
        <div style={{ position:"relative", height:"160px" }}>
          <ResponsiveContainer width="100%" height="100%">
            <RadialBarChart cx="50%" cy="80%" innerRadius="60%" outerRadius="90%" startAngle={180} endAngle={0} data={radialData}>
              <RadialBar dataKey="value" cornerRadius={8} background={{ fill:"rgba(255,255,255,0.05)" }} />
            </RadialBarChart>
          </ResponsiveContainer>
          <div style={{ position:"absolute", bottom:"10px", left:"50%", transform:"translateX(-50%)", textAlign:"center" }}>
            <div style={{ fontSize:"42px", fontWeight:"900", color:scoreColor, lineHeight:1 }}>{val}</div>
            <div style={{ fontSize:"20px", fontWeight:"bold", color:scoreColor }}>{grade}</div>
          </div>
        </div>
        <div style={{ fontSize:"13px", color:"var(--text-main)", marginTop:"8px" }}>{message}</div>
      </div>

      <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:"10px" }}>
        {[
          { label:"Productive", value:`${productive_minutes}m`, color:"var(--success)" },
          { label:"Entertainment", value:`${entertainment_minutes}m`, color:"var(--danger)" },
          { label:"Distractions", value:distraction_count, color:"var(--warning)" },
          { label:"Focus Sessions", value:focus_sessions, color:"var(--accent)" },
        ].map((stat,i) => (
          <div key={i} style={{ ...panel, textAlign:"center", padding:"12px" }}>
            <div style={{ fontSize:"22px", fontWeight:"bold", color:stat.color }}>{stat.value}</div>
            <div style={{ fontSize:"11px", color:"var(--text-dim)", marginTop:"2px" }}>{stat.label}</div>
          </div>
        ))}
      </div>

      {weeklyScores.length > 0 && (
        <div style={panel}>
          <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>7-Day Score History</div>
          <ResponsiveContainer width="100%" height={120}>
            <BarChart data={barData} margin={{ top:4, right:4, left:-20, bottom:0 }}>
              <XAxis dataKey="day" tick={{ fill:"#94a3b8", fontSize:10 }} />
              <YAxis domain={[0,100]} tick={{ fill:"#94a3b8", fontSize:10 }} />
              <Tooltip contentStyle={{ background:"#1e293b", border:"1px solid rgba(255,255,255,0.1)", borderRadius:"8px" }} labelStyle={{ color:"white" }} />
              <Bar dataKey="score" radius={[4,4,0,0]}>
                {barData.map((d,i) => (
                  <Cell key={i} fill={d.score>=60?"#10b981":d.score>=40?"#f59e0b":"#ef4444"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}