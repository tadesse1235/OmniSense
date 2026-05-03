import React, { useState } from "react";
import AnalyticsPanel from "./AnalyticsPanel";
import ProcessManager from "./ProcessManager";
import MeetingPanel from "./MeetingPanel";
import SnippetManager from "./SnippetManager";
import WindowLayoutPanel from "./WindowLayoutPanel";
import PhoneBridgePanel from "./PhoneBridgePanel";
import PhoneConnectPanel from "./PhoneConnectPanel";
import JourneyPanel from "./JourneyPanel";
import GoalTracker from "./GoalTracker";
import DeepWorkScore from "./DeepWorkScore";
import NetworkPanel from "./NetworkPanel";

const TABS = [
  { id: "home",      label: "🏠 Home" },
  { id: "score",     label: "🎯 Score" },
  { id: "analytics", label: "📊 Analytics" },
  { id: "goals",     label: "🏆 Goals" },
  { id: "journey",   label: "🗺 Journey" },
  { id: "processes", label: "🔧 Processes" },
  { id: "network",   label: "🌐 Network" },
  { id: "meeting",   label: "🎙 Meeting" },
  { id: "snippets",  label: "⚡ Snippets" },
  { id: "layouts",   label: "🗂 Layouts" },
  { id: "phone",     label: "📱 Phone" },
  { id: "connect",   label: "🔗 Connect" },
  { id: "security",  label: "🔒 Security" },
];

const panel = {
  background: "var(--panel-bg)", borderRadius: "16px", padding: "16px",
  border: "1px solid rgba(255,255,255,0.05)",
};

export default function Dashboard(props) {
  const {
    isConnected = false, windowInfo = {}, onAction = () => {},
    focusMode = false, onToggleFocus = () => {},
    healthVitals = { cpu: 0, ram: 0 }, smartReplies = null,
    clipboardHistory = [], pomodoroTime = 0, onAddRule = () => {},
    communications = { logs: [], contacts: [] }, dndMode = false,
    calendarEvents = [], analyticsToday = [], moodToday = {},
    distractionScore = {}, systemSnapshot = {}, batteryWarning = null,
    snippets = [], layouts = [], layoutResult = null,
    onSaveLayout = () => {}, onRestoreLayout = () => {}, onDeleteLayout = () => {},
    onAddSnippet = () => {}, onDeleteSnippet = () => {}, onExpandSnippet = () => {},
    onGetAnalytics = () => {}, isTranscribing = false,
    onToggleTranscription = () => {}, transcriptionData = null,
    meetingNotes = [], onGetMeetingNotes = () => {},
    phoneNotifications = [], phoneBridgeStatus = { enabled: false },
    onTogglePhoneBridge = () => {}, faceLockEnabled = false,
    onToggleFaceLock = () => {}, keystrokeEnabled = false,
    onToggleKeystroke = () => {}, screenPrivacyEnabled = false,
    onToggleScreenPrivacy = () => {}, onKillProcess = () => {},
    currentLocation = {}, journey = [], onGetJourney = () => {},
    deepWorkScore = {}, weeklyScores = [],
    goals = [], onAddGoal = () => {}, onDeleteGoal = () => {},
    networkData = {}, networkAlert = null,
    onGenerateReport = () => {},
    presenceStatus = {}, tunnelInfo = {}, onTogglePresence = () => {},
    onTestPush = () => {}, onGetTunnel = () => {},
  } = props;

  const [tab, setTab] = useState("home");
  const [speakText, setSpeakText] = useState("");
  const [omniCmd, setOmniCmd] = useState("");
  const [ruleForm, setRuleForm] = useState({ trigger: "cpu_high", action: "kill_apps" });
  const [commTab, setCommTab] = useState("logs");

  const { title = "", app_name = "", sentiment } = windowInfo;
  const isNegative = sentiment && sentiment.label === "negative";
  const cpuHigh = healthVitals.cpu > 85;
  const ramHigh = healthVitals.ram > 85;

  const fmt = (s) => {
    if (!s) return "";
    return `${Math.floor(s / 60)}:${(s % 60).toString().padStart(2, "0")}`;
  };

  const TabBar = () => (
    <div style={{ display: "flex", gap: "4px", flexWrap: "wrap", marginBottom: "20px" }}>
      {TABS.map((t) => (
        <button key={t.id}
          onClick={() => { setTab(t.id); if (t.id === "analytics") onGetAnalytics(); if (t.id === "meeting") onGetMeetingNotes(); }}
          style={{
            padding: "7px 12px", borderRadius: "10px", border: "none", cursor: "pointer",
            background: tab === t.id ? "rgba(59,130,246,0.25)" : "rgba(255,255,255,0.05)",
            color: tab === t.id ? "var(--accent)" : "var(--text-dim)",
            fontWeight: tab === t.id ? "700" : "500", fontSize: "12px",
          }}>
          {t.label}
        </button>
      ))}
    </div>
  );

  if (tab === "analytics") return <div><TabBar /><AnalyticsPanel analyticsToday={analyticsToday} moodToday={moodToday} distractionScore={distractionScore} /></div>;
  if (tab === "score")     return <div><TabBar /><DeepWorkScore score={deepWorkScore} weeklyScores={weeklyScores} /></div>;
  if (tab === "goals")     return <div><TabBar /><GoalTracker goals={goals} onAdd={onAddGoal} onDelete={onDeleteGoal} /></div>;
  if (tab === "journey")   return <div><TabBar /><JourneyPanel currentLocation={currentLocation} journey={journey} onRefresh={onGetJourney} /></div>;
  if (tab === "processes") return <div><TabBar /><ProcessManager snapshot={systemSnapshot} onKillProcess={onKillProcess} batteryWarning={batteryWarning} /></div>;
  if (tab === "network")   return <div><TabBar /><NetworkPanel networkData={networkData} networkAlert={networkAlert} /></div>;
  if (tab === "meeting")   return <div><TabBar /><MeetingPanel isTranscribing={isTranscribing} onToggleTranscription={onToggleTranscription} transcriptionData={transcriptionData} meetingNotes={meetingNotes} onGetNotes={onGetMeetingNotes} /></div>;
  if (tab === "snippets")  return <div><TabBar /><SnippetManager snippets={snippets} onAdd={onAddSnippet} onDelete={onDeleteSnippet} onExpand={onExpandSnippet} /></div>;
  if (tab === "layouts")   return <div><TabBar /><WindowLayoutPanel layouts={layouts} onSave={onSaveLayout} onRestore={onRestoreLayout} onDelete={onDeleteLayout} lastResult={layoutResult} /></div>;
  if (tab === "phone")     return <div><TabBar /><PhoneBridgePanel bridgeStatus={phoneBridgeStatus} phoneNotifications={phoneNotifications} onToggle={onTogglePhoneBridge} onAction={onAction} /></div>;
  if (tab === "connect")   return <div><TabBar /><PhoneConnectPanel presenceStatus={presenceStatus} tunnelInfo={tunnelInfo} onTogglePresence={onTogglePresence} onTestPush={onTestPush} onGetTunnel={onGetTunnel} /></div>;

  if (tab === "security") return (
    <div>
      <TabBar />
      <div style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
        <div style={panel}>
          <div style={{ fontSize: "12px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "14px", fontWeight: "600" }}>Security Controls</div>
          {[
            { label: "👁 Face-Based Auto-Lock", desc: "Locks PC if no face detected for 60s", enabled: faceLockEnabled, toggle: onToggleFaceLock },
            { label: "⌨️ Keystroke Anomaly Detection", desc: "Alerts on unusual typing patterns", enabled: keystrokeEnabled, toggle: onToggleKeystroke },
            { label: "🕵️ Screen Privacy Guard", desc: "Alerts if someone looks over your shoulder", enabled: screenPrivacyEnabled, toggle: onToggleScreenPrivacy },
          ].map((item, i) => (
            <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "12px", background: "rgba(255,255,255,0.03)", borderRadius: "10px", marginBottom: "8px" }}>
              <div>
                <div style={{ fontWeight: "600", fontSize: "14px" }}>{item.label}</div>
                <div style={{ fontSize: "11px", color: "var(--text-dim)", marginTop: "2px" }}>{item.desc}</div>
              </div>
              <button onClick={item.toggle} style={{ padding: "8px 16px", borderRadius: "8px", border: "none", cursor: "pointer", fontWeight: "bold", fontSize: "12px", background: item.enabled ? "rgba(239,68,68,0.2)" : "rgba(16,185,129,0.2)", color: item.enabled ? "var(--danger)" : "var(--success)" }}>
                {item.enabled ? "Disable" : "Enable"}
              </button>
            </div>
          ))}
          <button onClick={() => onAction("lock_pc")} style={{ width: "100%", padding: "12px", borderRadius: "10px", border: "1px solid rgba(239,68,68,0.4)", background: "rgba(239,68,68,0.1)", color: "var(--danger)", cursor: "pointer", fontWeight: "bold", fontSize: "14px", marginTop: "4px" }}>
            🔒 Panic Lock PC Now
          </button>
          <button onClick={onGenerateReport} style={{ width: "100%", padding: "12px", borderRadius: "10px", border: "1px solid rgba(16,185,129,0.4)", background: "rgba(16,185,129,0.1)", color: "var(--success)", cursor: "pointer", fontWeight: "bold", fontSize: "14px", marginTop: "8px" }}>
            📊 Generate Weekly Report
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px", opacity: isConnected ? 1 : 0.6 }}>
      <TabBar />

      {dndMode && (
        <div style={{ background: "rgba(245,158,11,0.15)", color: "#f59e0b", padding: "10px 14px", borderRadius: "10px", fontWeight: "bold", fontSize: "13px", border: "1px solid rgba(245,158,11,0.3)" }}>
          🌙 Auto-DND Active
        </div>
      )}

      <div style={{ display: "flex", background: "var(--panel-bg)", borderRadius: "14px", padding: "6px", border: "1px solid rgba(255,255,255,0.05)" }}>
        <input type="text" value={omniCmd} onChange={(e) => setOmniCmd(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && omniCmd) { onAction(`omni|${omniCmd}`); setOmniCmd(""); } }}
          placeholder="🔎 Omni Command... (lock, speak Hello, google react, focus)"
          style={{ flex: 1, padding: "10px 14px", borderRadius: "10px", border: "none", background: "rgba(255,255,255,0.05)", color: "white", fontSize: "14px", outline: "none" }} />
      </div>

      <div style={{ display: "flex", justifyContent: "center", gap: "10px", ...panel }}>
        {[["⏮️","prev_track"],["🔉","volume_down"],["⏯️","play_pause"],["🔊","volume_up"],["⏭️","next_track"]].map(([icon, act]) => (
          <button key={act} onClick={() => onAction(act)} style={{ background: "rgba(255,255,255,0.05)", border: "none", color: "white", fontSize: "20px", padding: "10px 14px", borderRadius: "8px", cursor: "pointer" }}>{icon}</button>
        ))}
      </div>

      <div style={{ display: "flex", justifyContent: "space-around", ...panel }}>
        {[["🧮 Calc","launch|calc"],["📝 Notes","launch|notepad"],["📁 Files","launch|explorer"]].map(([label, act]) => (
          <button key={act} onClick={() => onAction(act)} style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", color: "var(--text-main)", fontSize: "13px", padding: "8px 16px", borderRadius: "8px", cursor: "pointer" }}>{label}</button>
        ))}
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", ...panel, background: cpuHigh || ramHigh ? "rgba(239,68,68,0.08)" : "var(--panel-bg)", border: `1px solid ${cpuHigh || ramHigh ? "var(--danger)" : "rgba(255,255,255,0.05)"}` }}>
        <div><div style={{ fontSize: "11px", color: "var(--text-dim)" }}>CPU</div><div style={{ fontSize: "22px", fontWeight: "bold", color: cpuHigh ? "var(--danger)" : "var(--success)" }}>{healthVitals.cpu}%</div></div>
        <div><div style={{ fontSize: "11px", color: "var(--text-dim)" }}>RAM</div><div style={{ fontSize: "22px", fontWeight: "bold", color: ramHigh ? "var(--danger)" : "var(--accent)" }}>{healthVitals.ram}%</div></div>
        {(cpuHigh || ramHigh) && <button onClick={() => onAction("kill_heavy_apps")} style={{ background: "var(--danger)", color: "white", border: "none", borderRadius: "8px", padding: "0 12px", fontSize: "12px", cursor: "pointer", fontWeight: "bold" }}>Kill Heavy Apps</button>}
      </div>

      <div style={{ ...panel, border: `1px solid ${isNegative ? "var(--danger)" : "rgba(255,255,255,0.05)"}`, position: "relative", overflow: "hidden" }}>
        <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "3px", background: isNegative ? "var(--danger)" : "linear-gradient(90deg,#3b82f6,#10b981)" }} />
        <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "8px" }}>Active Window</div>
        <div style={{ fontSize: "20px", fontWeight: "700", marginBottom: "4px" }}>{app_name || "—"}</div>
        <div style={{ fontSize: "13px", color: "var(--text-main)", opacity: 0.85, lineHeight: "1.5", wordBreak: "break-word" }}>{title || "No window detected"}</div>
        {sentiment && <div style={{ marginTop: "6px", fontSize: "11px", color: isNegative ? "var(--danger)" : sentiment.label === "positive" ? "var(--success)" : "var(--text-dim)" }}>Mood: {sentiment.label}</div>}
      </div>

      <div style={panel}>
        <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "10px" }}>Voice Spoofer</div>
        <div style={{ display: "flex", gap: "8px" }}>
          <input type="text" value={speakText} onChange={(e) => setSpeakText(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter" && speakText) { onAction(`speak|${speakText}`); setSpeakText(""); } }}
            placeholder="Type to speak aloud..."
            style={{ flex: 1, padding: "9px 12px", borderRadius: "8px", border: "none", background: "rgba(255,255,255,0.08)", color: "white", fontSize: "13px", outline: "none" }} />
          <button onClick={() => { if (speakText) { onAction(`speak|${speakText}`); setSpeakText(""); } }}
            style={{ background: "var(--accent)", color: "white", border: "none", borderRadius: "8px", padding: "0 16px", cursor: "pointer", fontWeight: "bold" }}>Speak</button>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
        <button onClick={onToggleFocus} style={{ gridColumn: "span 2", padding: "16px", borderRadius: "14px", border: `1px solid ${focusMode ? "var(--danger)" : "rgba(59,130,246,0.4)"}`, background: focusMode ? "rgba(239,68,68,0.12)" : "rgba(59,130,246,0.08)", color: focusMode ? "var(--danger)" : "var(--accent)", cursor: "pointer", fontWeight: "700", fontSize: "15px" }}>
          {focusMode ? `🛡️ DISARM Focus (${fmt(pomodoroTime)} left)` : "🚀 LOCK IN — Pomodoro 25m"}
        </button>
        <button onClick={() => onAction("lock_pc")} style={{ gridColumn: "span 2", padding: "14px", borderRadius: "14px", border: "1px solid rgba(239,68,68,0.4)", background: "rgba(239,68,68,0.1)", color: "var(--danger)", cursor: "pointer", fontWeight: "700", fontSize: "14px" }}>
          🔒 PANIC: LOCK PC
        </button>
        {smartReplies && smartReplies.map((r, i) => (
          <button key={i} onClick={() => onAction(`type_reply|${r}`)} style={{ padding: "12px", borderRadius: "12px", border: "1px solid rgba(59,130,246,0.3)", background: "rgba(59,130,246,0.1)", color: "var(--accent)", cursor: "pointer", fontSize: "13px" }}>
            🤖 {r}
          </button>
        ))}
      </div>

      <div style={panel}>
        <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "10px" }}>Rule Engine</div>
        <div style={{ display: "flex", gap: "8px", marginBottom: "8px" }}>
          <select value={ruleForm.trigger} onChange={(e) => setRuleForm({ ...ruleForm, trigger: e.target.value })} style={{ flex: 1, padding: "8px", borderRadius: "8px", background: "rgba(255,255,255,0.1)", color: "white", border: "none" }}>
            <option value="cpu_high">If CPU &gt; 85%</option>
            <option value="zoom_open">If App is Zoom</option>
          </select>
          <span style={{ color: "var(--text-dim)", alignSelf: "center" }}>then</span>
          <select value={ruleForm.action} onChange={(e) => setRuleForm({ ...ruleForm, action: e.target.value })} style={{ flex: 1, padding: "8px", borderRadius: "8px", background: "rgba(255,255,255,0.1)", color: "white", border: "none" }}>
            <option value="kill_apps">Kill Heavy Apps</option>
            <option value="lock_pc">Lock PC</option>
          </select>
        </div>
        <button onClick={() => onAddRule({ id: Date.now(), ...ruleForm })} style={{ width: "100%", padding: "9px", borderRadius: "8px", background: "rgba(16,185,129,0.15)", color: "var(--success)", border: "1px solid rgba(16,185,129,0.3)", fontWeight: "bold", cursor: "pointer" }}>+ Add Rule</button>
      </div>

      <div style={panel}>
        <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "10px" }}>Clipboard</div>
        <div style={{ display: "flex", flexDirection: "column", gap: "6px", maxHeight: "160px", overflowY: "auto" }}>
          {clipboardHistory.length === 0
            ? <span style={{ color: "var(--text-dim)", fontSize: "12px" }}>Listening for copied text…</span>
            : clipboardHistory.map((item, i) => {
                const text = typeof item === "string" ? item : item.text;
                const type = typeof item === "string" ? "text" : item.type;
                const icons = { url: "🌐", email: "✉️", phone: "📞", text: "📝" };
                return (
                  <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", background: "rgba(255,255,255,0.04)", borderRadius: "6px", fontSize: "12px" }}>
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", maxWidth: "88%" }}>{text}</span>
                    <span>{icons[type] || "📝"}</span>
                  </div>
                );
              })}
        </div>
      </div>

      <div style={panel}>
        <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", marginBottom: "10px" }}>Today's Schedule</div>
        {calendarEvents.length === 0
          ? <span style={{ color: "var(--text-dim)", fontSize: "12px" }}>No events.</span>
          : calendarEvents.map((ev, i) => (
            <div key={i} style={{ display: "flex", gap: "12px", padding: "8px 10px", background: "rgba(255,255,255,0.03)", borderRadius: "8px", marginBottom: "6px" }}>
              <span style={{ color: "var(--accent)", fontWeight: "bold", fontSize: "12px", minWidth: "65px" }}>{ev.time}</span>
              <span style={{ fontSize: "13px" }}>{ev.title}</span>
            </div>
          ))}
      </div>

      <div style={panel}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "12px" }}>
          <div style={{ fontSize: "11px", color: "var(--text-dim)", textTransform: "uppercase", fontWeight: "600" }}>Comm Hub</div>
          <div style={{ display: "flex", gap: "6px" }}>
            {["logs", "contacts"].map(t => (
              <button key={t} onClick={() => setCommTab(t)} style={{ padding: "5px 10px", borderRadius: "6px", border: "none", cursor: "pointer", fontSize: "11px", fontWeight: "bold", background: commTab === t ? "rgba(59,130,246,0.2)" : "transparent", color: commTab === t ? "var(--accent)" : "var(--text-dim)" }}>{t}</button>
            ))}
          </div>
        </div>
        <div style={{ maxHeight: "280px", overflowY: "auto" }}>
          {commTab === "contacts" && communications.contacts.map(c => (
            <div key={c.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px", background: "rgba(255,255,255,0.03)", borderRadius: "10px", marginBottom: "8px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
                <span style={{ fontSize: "22px" }}>{c.avatar}</span>
                <div>
                  <div style={{ fontSize: "13px", fontWeight: "600" }}>{c.name}</div>
                  <div style={{ fontSize: "11px", color: "var(--text-dim)" }}>{c.app} · {c.status}</div>
                </div>
              </div>
              <button onClick={() => onAction(`type_reply|Hi ${c.name}, `)} style={{ background: "rgba(59,130,246,0.1)", border: "none", color: "var(--accent)", borderRadius: "6px", padding: "6px 10px", cursor: "pointer", fontSize: "12px" }}>💬</button>
            </div>
          ))}
          {commTab === "logs" && (
            communications.logs.length === 0
              ? <div style={{ color: "var(--text-dim)", fontSize: "12px", textAlign: "center", padding: "20px" }}>No messages yet.</div>
              : communications.logs.map(log => (
                <div key={log.id} style={{ padding: "10px", background: log.sentiment === "negative" ? "rgba(239,68,68,0.08)" : "rgba(255,255,255,0.03)", borderRadius: "10px", marginBottom: "8px", borderLeft: `3px solid ${log.sentiment === "negative" ? "var(--danger)" : "var(--accent)"}` }}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "4px" }}>
                    <span style={{ fontSize: "12px", fontWeight: "bold", color: log.sentiment === "negative" ? "var(--danger)" : "var(--text-dim)" }}>
                      {log.type === "sms" ? "💬" : "📞"} {log.contact}
                    </span>
                    <span style={{ fontSize: "11px", color: "var(--text-dim)" }}>{log.timestamp}</span>
                  </div>
                  {log.message && <div style={{ fontSize: "13px", lineHeight: "1.4", marginBottom: "6px" }}>"{log.message}"</div>}
                  {log.replies && (
                    <div style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
                      {log.replies.slice(0, 3).map((r, i) => (
                        <button key={i} onClick={() => onAction(`type_reply|${r}`)} style={{ background: "rgba(59,130,246,0.12)", border: "1px solid rgba(59,130,246,0.25)", color: "var(--accent)", borderRadius: "5px", fontSize: "11px", padding: "3px 8px", cursor: "pointer" }}>{r}</button>
                      ))}
                    </div>
                  )}
                </div>
              ))
          )}
        </div>
      </div>
    </div>
  );
}
