import React, { useState } from "react";

const panel = { background:"var(--panel-bg)", borderRadius:"16px", padding:"16px", border:"1px solid rgba(255,255,255,0.05)" };
const inp = { width:"100%", padding:"9px 12px", borderRadius:"8px", border:"1px solid rgba(255,255,255,0.08)", background:"rgba(255,255,255,0.06)", color:"white", fontSize:"13px", outline:"none", boxSizing:"border-box" };

export default function PhoneConnectPanel({ presenceStatus = {}, tunnelInfo = {}, onTogglePresence, onTestPush, onGetTunnel }) {
  const [phoneIp,    setPhoneIp]    = useState("");
  const [ntfyTopic,  setNtfyTopic]  = useState("omnisense-alerts");
  const [tgToken,    setTgToken]    = useState("");
  const [tgChatId,   setTgChatId]   = useState("");

  return (
    <div style={{ display:"flex", flexDirection:"column", gap:"16px" }}>

      <div style={{ ...panel, background:"rgba(59,130,246,0.06)", border:"1px solid rgba(59,130,246,0.2)" }}>
        <div style={{ fontSize:"14px", fontWeight:"800", color:"var(--text-main)", marginBottom:"4px" }}>📱 Phone Connection Hub</div>
        <div style={{ fontSize:"12px", color:"var(--text-dim)" }}>Control your PC from anywhere. Get alerts on your phone instantly.</div>
      </div>

      {/* Cloudflare Tunnel */}
      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          🌍 Cloudflare Tunnel — Access from Anywhere
        </div>
        {tunnelInfo.active ? (
          <div>
            <div style={{ background:"rgba(16,185,129,0.1)", border:"1px solid rgba(16,185,129,0.3)", borderRadius:"10px", padding:"12px", marginBottom:"8px" }}>
              <div style={{ fontSize:"11px", color:"var(--success)", fontWeight:"bold", marginBottom:"4px" }}>TUNNEL ACTIVE</div>
              <div style={{ fontSize:"13px", color:"var(--text-main)", wordBreak:"break-all" }}>{tunnelInfo.url}</div>
            </div>
            <div style={{ fontSize:"11px", color:"var(--text-dim)" }}>Open this URL on your phone to access OmniSense from anywhere in the world.</div>
          </div>
        ) : (
          <div>
            <div style={{ background:"rgba(255,255,255,0.03)", borderRadius:"8px", padding:"10px", marginBottom:"10px", fontSize:"12px", color:"var(--text-dim)", lineHeight:"1.8" }}>
              <strong style={{ color:"var(--text-main)" }}>Setup (one time):</strong><br/>
              1. Download <code style={{ color:"var(--accent)" }}>cloudflared.exe</code> from developers.cloudflare.com<br/>
              2. Place it in the <code style={{ color:"var(--accent)" }}>backend/</code> folder<br/>
              3. Restart backend — tunnel starts automatically and URL appears here
            </div>
            <button onClick={onGetTunnel} style={{ width:"100%", padding:"9px", borderRadius:"8px", background:"rgba(59,130,246,0.15)", color:"var(--accent)", border:"1px solid rgba(59,130,246,0.3)", cursor:"pointer", fontWeight:"bold", fontSize:"13px" }}>
              Check Tunnel Status
            </button>
          </div>
        )}
      </div>

      {/* Telegram Bot */}
      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          🤖 Telegram Bot — Remote Control
        </div>
        <div style={{ fontSize:"11px", color:"var(--text-dim)", lineHeight:"1.8", background:"rgba(255,255,255,0.03)", borderRadius:"8px", padding:"10px", marginBottom:"10px" }}>
          <strong style={{ color:"var(--text-main)" }}>Setup:</strong><br/>
          1. Message <code style={{ color:"var(--accent)" }}>@BotFather</code> → /newbot → copy token<br/>
          2. Message <code style={{ color:"var(--accent)" }}>@userinfobot</code> → copy your Chat ID<br/>
          3. Set env vars below and restart backend
        </div>
        <div style={{ display:"flex", flexDirection:"column", gap:"8px" }}>
          <input style={inp} value={tgToken} onChange={e => setTgToken(e.target.value)} placeholder="Bot Token (from @BotFather)" />
          <input style={inp} value={tgChatId} onChange={e => setTgChatId(e.target.value)} placeholder="Your Chat ID (from @userinfobot)" />
          {(tgToken || tgChatId) && (
            <div style={{ background:"rgba(59,130,246,0.08)", borderRadius:"8px", padding:"10px", fontSize:"11px", color:"var(--text-dim)" }}>
              <strong style={{ color:"var(--text-main)" }}>Run in backend terminal:</strong><br/>
              <code style={{ color:"var(--accent)", fontSize:"11px", display:"block", marginTop:"4px" }}>
                $env:TELEGRAM_TOKEN="{tgToken}"<br/>
                $env:TELEGRAM_CHAT_ID="{tgChatId}"
              </code>
            </div>
          )}
          <div style={{ fontSize:"11px", color:"var(--text-dim)", padding:"8px", background:"rgba(255,255,255,0.02)", borderRadius:"6px" }}>
            <strong style={{ color:"var(--text-main)" }}>Available commands:</strong><br/>
            /status /lock /focus /stopfocus /screenshot /report /where /score /goals /dnd /speak /run
          </div>
        </div>
      </div>

      {/* ntfy Push */}
      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          🔔 ntfy.sh — Push Notifications
        </div>
        <div style={{ fontSize:"11px", color:"var(--text-dim)", lineHeight:"1.8", background:"rgba(255,255,255,0.03)", borderRadius:"8px", padding:"10px", marginBottom:"10px" }}>
          <strong style={{ color:"var(--text-main)" }}>Setup (free, no account):</strong><br/>
          1. Install <strong>ntfy</strong> app on Android/iOS<br/>
          2. Subscribe to your topic name below<br/>
          3. Get instant PC alerts on your phone
        </div>
        <div style={{ display:"flex", flexDirection:"column", gap:"8px" }}>
          <input style={inp} value={ntfyTopic} onChange={e => setNtfyTopic(e.target.value)} placeholder="Topic name (e.g. omnisense-yourname)" />
          <div style={{ background:"rgba(59,130,246,0.08)", borderRadius:"8px", padding:"8px", fontSize:"11px", color:"var(--text-dim)" }}>
            <code style={{ color:"var(--accent)" }}>$env:NTFY_TOPIC="{ntfyTopic}"</code>
          </div>
          <button onClick={onTestPush} style={{ width:"100%", padding:"9px", borderRadius:"8px", background:"rgba(16,185,129,0.15)", color:"var(--success)", border:"1px solid rgba(16,185,129,0.3)", cursor:"pointer", fontWeight:"bold", fontSize:"13px" }}>
            Send Test Notification to Phone
          </button>
        </div>
      </div>

      {/* Phone Presence */}
      <div style={panel}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"12px", fontWeight:"600" }}>
          👋 Phone Presence Detection
        </div>
        <div style={{ fontSize:"11px", color:"var(--text-dim)", lineHeight:"1.8", background:"rgba(255,255,255,0.03)", borderRadius:"8px", padding:"10px", marginBottom:"10px" }}>
          Pings your phone every 30s on local WiFi.<br/>
          Phone leaves network → PC locks automatically.<br/>
          Phone returns → welcome notification sent.
        </div>
        <div style={{ display:"flex", flexDirection:"column", gap:"8px" }}>
          <input style={inp} value={phoneIp} onChange={e => setPhoneIp(e.target.value)} placeholder="Phone local IP (e.g. 192.168.1.105)" />
          <div style={{ fontSize:"11px", color:"var(--text-dim)" }}>Find it: Phone Settings → WiFi → tap your network → IP address</div>
          <button
            onClick={() => onTogglePresence(!presenceStatus.enabled, phoneIp)}
            style={{ width:"100%", padding:"9px", borderRadius:"8px", border:"none", cursor:"pointer", fontWeight:"bold", fontSize:"13px", background: presenceStatus.enabled ? "rgba(239,68,68,0.15)" : "rgba(16,185,129,0.15)", color: presenceStatus.enabled ? "var(--danger)" : "var(--success)" }}>
            {presenceStatus.enabled ? "Disable Presence Detection" : "Enable Presence Detection"}
          </button>
          {presenceStatus.enabled && (
            <div style={{ display:"flex", alignItems:"center", gap:"8px", padding:"8px 10px", background:"rgba(255,255,255,0.03)", borderRadius:"8px" }}>
              <div style={{ width:"10px", height:"10px", borderRadius:"50%", background: presenceStatus.present !== false ? "var(--success)" : "var(--danger)", flexShrink:0 }} />
              <span style={{ fontSize:"12px", fontWeight:"bold", color: presenceStatus.present !== false ? "var(--success)" : "var(--danger)" }}>
                Phone {presenceStatus.present !== false ? "detected on network" : "NOT detected — PC will lock"}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Local WiFi access */}
      <div style={{ ...panel, background:"rgba(255,255,255,0.02)" }}>
        <div style={{ fontSize:"12px", color:"var(--text-dim)", textTransform:"uppercase", marginBottom:"10px", fontWeight:"600" }}>
          📲 Mobile Dashboard (Same WiFi)
        </div>
        <div style={{ fontSize:"13px", color:"var(--text-main)", marginBottom:"8px" }}>Open on your phone browser while on the same WiFi:</div>
        <div style={{ background:"rgba(59,130,246,0.1)", border:"1px solid rgba(59,130,246,0.2)", borderRadius:"8px", padding:"12px", fontFamily:"monospace", fontSize:"15px", color:"var(--accent)", textAlign:"center", letterSpacing:"0.5px" }}>
          http://10.18.47.29:5173
        </div>
        <div style={{ fontSize:"11px", color:"var(--text-dim)", marginTop:"8px" }}>
          Tip: In Chrome, tap the menu → "Add to Home Screen" for a full PWA experience.
        </div>
      </div>

    </div>
  );
}
