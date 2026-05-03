import React from "react";

const panel = { background:"var(--panel-bg)", borderRadius:"16px", padding:"16px", border:"1px solid rgba(255,255,255,0.05)" };

export default function JourneyPanel({ currentLocation = {}, journey = [], onRefresh }) {
  const { emoji="📍", display_name="Unknown", city="", country="", place_type="unknown", ssid="", timezone="" } = currentLocation;

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

      <div style={{ ...panel, background:"rgba(59,130,246,0.08)", border:"1px solid rgba(59,130,246,0.2)" }}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"10px", fontWeight:"600" }}>Current Location</div>
        <div style={{ display:"flex", alignItems:"center", gap:"14px" }}>
          <div style={{ fontSize:"48px" }}>{emoji}</div>
          <div>
            <div style={{ fontSize:"20px", fontWeight:"800", color:"var(--text-main)" }}>{display_name}</div>
            <div style={{ fontSize:"13px", color:"var(--text-dim)", marginTop:"2px" }}>{city}{city && country ? ", " : ""}{country}</div>
            {ssid && <div style={{ fontSize:"11px", color:"var(--accent)", marginTop:"2px" }}>WiFi: {ssid}</div>}
            {timezone && <div style={{ fontSize:"11px", color:"var(--text-dim)", marginTop:"2px" }}>🕐 {timezone}</div>}
          </div>
        </div>
        <button onClick={onRefresh} style={{ marginTop:"12px", width:"100%", padding:"8px", borderRadius:"8px", border:"1px solid rgba(59,130,246,0.3)", background:"rgba(59,130,246,0.1)", color:"var(--accent)", cursor:"pointer", fontSize:"12px", fontWeight:"bold" }}>
          Refresh Location
        </button>
      </div>

      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          Today's Journey ({journey.length} stops)
        </div>
        {journey.length === 0 ? (
          <p style={{ color:"var(--text-dim)", fontSize:"12px" }}>No journey data yet. Location is tracked every 2 minutes.</p>
        ) : (
          <div style={{ position:"relative" }}>
            <div style={{ position:"absolute", left:"20px", top:0, bottom:0, width:"2px", background:"rgba(59,130,246,0.2)" }} />
            <div style={{ display:"flex", flexDirection:"column", gap:"12px" }}>
              {journey.map((stop, i) => {
                const time = stop.logged_at ? new Date(stop.logged_at).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"}) : "";
                return (
                  <div key={i} style={{ display:"flex", gap:"14px", alignItems:"flex-start", paddingLeft:"4px" }}>
                    <div style={{ width:"32px", height:"32px", borderRadius:"50%", background: i===0 ? "var(--accent)" : "rgba(59,130,246,0.2)", display:"flex", alignItems:"center", justifyContent:"center", fontSize:"16px", flexShrink:0, zIndex:1 }}>
                      {stop.emoji || "📍"}
                    </div>
                    <div style={{ flex:1, paddingTop:"4px" }}>
                      <div style={{ fontSize:"13px", fontWeight:"600", color:"var(--text-main)" }}>{stop.display_name || stop.city}</div>
                      <div style={{ fontSize:"11px", color:"var(--text-dim)", marginTop:"2px" }}>
                        {stop.city}{stop.city && stop.country ? ", " : ""}{stop.country}
                        {time ? ` · ${time}` : ""}
                      </div>
                      {stop.ssid && <div style={{ fontSize:"10px", color:"var(--accent)", marginTop:"1px" }}>📶 {stop.ssid}</div>}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}