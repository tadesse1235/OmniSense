import { useEffect, useState } from "react";
import { io } from "socket.io-client";
import Dashboard from "./components/Dashboard";
import "./index.css";

const socket = io("http://localhost:5000", { autoConnect: false });

export default function App() {
  const [isConnected, setIsConnected] = useState(false);
  const [windowInfo, setWindowInfo] = useState({ title: "Waiting...", app_name: "None" });
  const [contentAlert, setContentAlert] = useState(null);
  const [securityAlert, setSecurityAlert] = useState(null);
  const [postureAlert, setPostureAlert] = useState(null);
  const [faceLockWarning, setFaceLockWarning] = useState(null);
  const [keystrokeAlert, setKeystrokeAlert] = useState(null);
  const [notifDigest, setNotifDigest] = useState(null);
  const [pomodoroAlert, setPomodoroAlert] = useState(null);
  const [meetingPrepAlert, setMeetingPrepAlert] = useState(null);
  const [privacyAlert, setPrivacyAlert] = useState(null);
  const [clipboardSecAlert, setClipboardSecAlert] = useState(null);
  const [travelAlert, setTravelAlert] = useState(null);
  const [networkAlert, setNetworkAlert] = useState(null);

  const [smartReplies, setSmartReplies] = useState(null);
  const [focusMode, setFocusMode] = useState(false);
  const [healthVitals, setHealthVitals] = useState({ cpu: 0, ram: 0 });
  const [clipboardHistory, setClipboardHistory] = useState([]);
  const [pomodoroTime, setPomodoroTime] = useState(0);
  const [communications, setCommunications] = useState({ logs: [], contacts: [] });
  const [dndMode, setDndMode] = useState(false);
  const [calendarEvents, setCalendarEvents] = useState([]);
  const [analyticsToday, setAnalyticsToday] = useState([]);
  const [analyticsWeek, setAnalyticsWeek] = useState([]);
  const [moodToday, setMoodToday] = useState({});
  const [moodHistory, setMoodHistory] = useState([]);
  const [distractionScore, setDistractionScore] = useState({ streak: 0, today: 0 });
  const [systemSnapshot, setSystemSnapshot] = useState({});
  const [batteryWarning, setBatteryWarning] = useState(null);
  const [snippets, setSnippets] = useState([]);
  const [layouts, setLayouts] = useState([]);
  const [layoutResult, setLayoutResult] = useState(null);
  const [transcriptionData, setTranscriptionData] = useState(null);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [meetingNotes, setMeetingNotes] = useState([]);
  const [phoneNotifications, setPhoneNotifications] = useState([]);
  const [phoneBridgeStatus, setPhoneBridgeStatus] = useState({ enabled: false, mode: "kde" });
  const [faceLockEnabled, setFaceLockEnabled] = useState(false);
  const [keystrokeEnabled, setKeystrokeEnabled] = useState(false);
  const [screenPrivacyEnabled, setScreenPrivacyEnabled] = useState(false);
  const [currentLocation, setCurrentLocation] = useState({});
  const [journey, setJourney] = useState([]);
  const [deepWorkScore, setDeepWorkScore] = useState({});
  const [weeklyScores, setWeeklyScores] = useState([]);
  const [goals, setGoals] = useState([]);
  const [networkData, setNetworkData] = useState({});
  const [weeklyReport, setWeeklyReport] = useState(null);
  const [presenceStatus, setPresenceStatus] = useState({ enabled: false });
  const [tunnelInfo, setTunnelInfo] = useState({ active: false, url: "" });

  useEffect(() => {
    socket.connect();
    socket.on("connect",    () => setIsConnected(true));
    socket.on("disconnect", () => setIsConnected(false));
    socket.on("window_changed",   setWindowInfo);
    socket.on("health_vitals",    setHealthVitals);
    socket.on("clipboard_update", setClipboardHistory);
    socket.on("pomodoro_tick",    d => setPomodoroTime(d.remaining));
    socket.on("communications_update", setCommunications);
    socket.on("calendar_update",  setCalendarEvents);
    socket.on("analytics_today",  setAnalyticsToday);
    socket.on("analytics_week",   setAnalyticsWeek);
    socket.on("mood_today",       setMoodToday);
    socket.on("mood_history",     setMoodHistory);
    socket.on("distraction_score",setDistractionScore);
    socket.on("system_snapshot",  setSystemSnapshot);
    socket.on("snippets_update",  setSnippets);
    socket.on("layouts_update",   setLayouts);
    socket.on("meeting_notes",    setMeetingNotes);
    socket.on("phone_bridge_status", setPhoneBridgeStatus);
    socket.on("location_update",  setCurrentLocation);
    socket.on("journey_update",   setJourney);
    socket.on("deep_work_score",  setDeepWorkScore);
    socket.on("weekly_scores",    setWeeklyScores);
    socket.on("goals_update",     setGoals);
    socket.on("network_update",   setNetworkData);
    socket.on("dnd_status",       d => setDndMode(d.enabled));
    socket.on("focus_status",     d => setFocusMode(d.enabled));
    socket.on("face_lock_status", d => setFaceLockEnabled(d.enabled));
    socket.on("screen_privacy_status", d => setScreenPrivacyEnabled(d.enabled));
    socket.on("keystroke_monitor_status", d => setKeystrokeEnabled(d.enabled));
    socket.on("transcription_status", d => setIsTranscribing(d.enabled));
    socket.on("transcription_update", setTranscriptionData);
    socket.on("layout_saved",    setLayoutResult);
    socket.on("layout_restored", setLayoutResult);
    socket.on("phone_notification", n => setPhoneNotifications(p => [n,...p].slice(0,30)));
    socket.on("weekly_report_ready", setWeeklyReport);
    socket.on("presence_update",  d => setPresenceStatus(p => ({ ...p, present: d.present, message: d.message })));
    socket.on("presence_status",  d => setPresenceStatus(p => ({ ...p, enabled: d.enabled })));
    socket.on("tunnel_url",       d => setTunnelInfo({ active: d.active, url: d.url || "" }));
    socket.on("content_alert", data => {
      if (data.is_negative) { setContentAlert(data.text); setTimeout(() => setContentAlert(null), 10000); }
      if (data.smart_replies) setSmartReplies(data.smart_replies);
      if (data.security_threat) { setSecurityAlert(data.security_threat); setTimeout(() => setSecurityAlert(null), 15000); }
    });
    socket.on("focus_violation", data => { setContentAlert(`FOCUS VIOLATION: Closed ${data.app}!`); setTimeout(() => setContentAlert(null), 10000); });
    socket.on("posture_alert",   data => { setPostureAlert(data.message); setTimeout(() => setPostureAlert(null), 15000); });
    socket.on("face_lock_warning", data => { setFaceLockWarning(data.message); setTimeout(() => setFaceLockWarning(null), 5000); });
    socket.on("keystroke_anomaly", data => { setKeystrokeAlert(data.message); setTimeout(() => setKeystrokeAlert(null), 12000); });
    socket.on("battery_warning", data => { setBatteryWarning(data.message); setTimeout(() => setBatteryWarning(null), 30000); });
    socket.on("notification_digest", data => { setNotifDigest(data); setTimeout(() => setNotifDigest(null), 20000); });
    socket.on("pomodoro_done", data => { setPomodoroAlert(data.message); setTimeout(() => setPomodoroAlert(null), 10000); });
    socket.on("meeting_prep", data => { setMeetingPrepAlert(data.message); setTimeout(() => setMeetingPrepAlert(null), 30000); });
    socket.on("privacy_alert", data => { setPrivacyAlert(data.message); setTimeout(() => setPrivacyAlert(null), 10000); });
    socket.on("clipboard_security_alert", data => { setClipboardSecAlert(data.message); setTimeout(() => setClipboardSecAlert(null), 15000); });
    socket.on("travel_alert", data => { setTravelAlert(data.message); setTimeout(() => setTravelAlert(null), 20000); });
    socket.on("network_alert", data => { setNetworkAlert(data.message); setTimeout(() => setNetworkAlert(null), 15000); });
    return () => socket.disconnect();
  }, []);

  const emit = (e, d) => socket.emit(e, d);
  const executeMacro    = a  => { emit("execute_macro", { action: a }); setSmartReplies(null); };
  const toggleFocus     = () => { const n = !focusMode; emit("toggle_focus_mode", { enabled: n }); setFocusMode(n); };
  const addRule         = r  => emit("add_rule", r);
  const killProcess     = p  => emit("kill_process", { pid: p });
  const saveLayout      = n  => emit("save_layout", { name: n });
  const restoreLayout   = n  => emit("restore_layout", { name: n });
  const deleteLayout    = n  => emit("delete_layout", { name: n });
  const addSnippet      = (t,e) => emit("add_snippet", { trigger: t, expansion: e });
  const deleteSnippet   = t  => emit("delete_snippet", { trigger: t });
  const expandSnippet   = t  => emit("expand_snippet", { trigger: t });
  const getAnalytics    = () => emit("get_analytics", {});
  const getMeetingNotes = () => emit("get_meeting_notes", {});
  const toggleTranscription = () => emit("toggle_transcription", { enabled: !isTranscribing });
  const togglePhoneBridge   = (en, mode) => emit("toggle_phone_bridge", { enabled: en, mode });
  const toggleFaceLock      = () => emit("toggle_face_lock", { enabled: !faceLockEnabled });
  const toggleKeystroke     = () => emit("toggle_keystroke_monitor", { enabled: !keystrokeEnabled });
  const toggleScreenPrivacy = () => emit("toggle_screen_privacy", { enabled: !screenPrivacyEnabled });
  const addGoal             = g  => emit("add_goal", g);
  const deleteGoal          = id => emit("delete_goal", { id });
  const getJourney          = () => emit("get_journey", {});
  const generateReport      = () => emit("generate_report", {});
  const togglePresence      = (en, ip) => emit("toggle_presence", { enabled: en, phone_ip: ip });
  const testPush            = () => emit("test_push", {});
  const getTunnel           = () => emit("get_tunnel_url", {});

  const alerts = [
    { show: securityAlert,   color:"red",    icon:"🚨", title:"SECURITY THREAT",    msg: securityAlert },
    { show: privacyAlert,    color:"red",    icon:"👁",  title:"Privacy Alert",      msg: privacyAlert },
    { show: clipboardSecAlert,color:"red",   icon:"📋", title:"Clipboard Warning",   msg: clipboardSecAlert },
    { show: networkAlert,    color:"red",    icon:"🌐", title:"Network Alert",       msg: networkAlert },
    { show: keystrokeAlert,  color:"red",    icon:"⌨️", title:"Keystroke Anomaly",   msg: keystrokeAlert },
    { show: contentAlert,    color:"orange", icon:"⚠️", title:"Alert",              msg: contentAlert },
    { show: faceLockWarning, color:"orange", icon:"👁",  title:"Face Lock",          msg: faceLockWarning },
    { show: batteryWarning,  color:"orange", icon:"⚡", title:"Battery Low",         msg: batteryWarning },
    { show: travelAlert,     color:"blue",   icon:"✈️", title:"Location Change",     msg: travelAlert },
    { show: meetingPrepAlert,color:"blue",   icon:"📅", title:"Meeting Prep",        msg: meetingPrepAlert },
    { show: postureAlert,    color:"blue",   icon:"🧘", title:"Break Time",          msg: postureAlert },
    { show: pomodoroAlert,   color:"green",  icon:"🎉", title:"Pomodoro Done",       msg: pomodoroAlert },
  ];

  const colors = {
    red:    { bg:"rgba(239,68,68,0.12)",  border:"rgba(239,68,68,0.4)",  text:"#ef4444" },
    orange: { bg:"rgba(245,158,11,0.12)", border:"rgba(245,158,11,0.4)", text:"#f59e0b" },
    blue:   { bg:"rgba(59,130,246,0.12)", border:"rgba(59,130,246,0.4)", text:"#3b82f6" },
    green:  { bg:"rgba(16,185,129,0.12)", border:"rgba(16,185,129,0.4)", text:"#10b981" },
  };

  return (
    <div style={{ padding:"20px", maxWidth:"700px", margin:"0 auto", fontFamily:"Inter,system-ui,sans-serif" }}>
      <header style={{ display:"flex", justifyContent:"space-between", alignItems:"center", marginBottom:"24px" }}>
        <h1 style={{ fontSize:"26px", fontWeight:"800", background:"linear-gradient(90deg,#3b82f6,#10b981)", WebkitBackgroundClip:"text", WebkitTextFillColor:"transparent", margin:0 }}>
          OmniSense
        </h1>
        <div style={{ display:"flex", alignItems:"center", gap:"8px", background:"rgba(255,255,255,0.05)", padding:"7px 14px", borderRadius:"20px", border:`1px solid ${isConnected?"rgba(16,185,129,0.3)":"rgba(239,68,68,0.3)"}` }}>
          <div style={{ width:"10px", height:"10px", borderRadius:"50%", background:isConnected?"var(--success)":"var(--danger)" }} />
          <span style={{ fontSize:"13px", fontWeight:"700", color:isConnected?"var(--success)":"var(--danger)" }}>{isConnected?"ONLINE":"OFFLINE"}</span>
        </div>
      </header>

      {alerts.filter(a => a.show).map((a, i) => {
        const c = colors[a.color] || colors.blue;
        return (
          <div key={i} style={{ background:c.bg, border:`1px solid ${c.border}`, borderRadius:"12px", padding:"12px 16px", marginBottom:"10px" }}>
            <strong style={{ color:c.text, fontSize:"13px" }}>{a.icon} {a.title}</strong>
            <p style={{ color:"var(--text-main)", fontSize:"13px", marginTop:"4px", lineHeight:"1.4" }}>{a.msg}</p>
          </div>
        );
      })}

      {notifDigest && (
        <div style={{ background:"rgba(59,130,246,0.1)", border:"1px solid rgba(59,130,246,0.3)", borderRadius:"12px", padding:"14px", marginBottom:"12px" }}>
          <strong style={{ color:"var(--accent)" }}>Notification Digest ({notifDigest.count})</strong>
          {notifDigest.notifications?.slice(0,5).map((n,i) => (
            <div key={i} style={{ fontSize:"12px", color:"var(--text-dim)", marginTop:"4px" }}>• {n.title}: {n.message}</div>
          ))}
        </div>
      )}

      {weeklyReport && (
        <div style={{ background:"rgba(16,185,129,0.1)", border:"1px solid rgba(16,185,129,0.3)", borderRadius:"12px", padding:"14px", marginBottom:"12px" }}>
          <strong style={{ color:"var(--success)" }}>Weekly Report Ready!</strong>
          <p style={{ fontSize:"12px", color:"var(--text-dim)", marginTop:"4px" }}>Saved to: {weeklyReport.path}</p>
          <button onClick={() => window.open("http://localhost:5000/api/report/html","_blank")} style={{ marginTop:"8px", padding:"6px 12px", borderRadius:"6px", background:"rgba(16,185,129,0.2)", border:"1px solid rgba(16,185,129,0.4)", color:"var(--success)", cursor:"pointer", fontSize:"12px", fontWeight:"bold" }}>
            View Report
          </button>
        </div>
      )}

      <Dashboard
        isConnected={isConnected} windowInfo={windowInfo} onAction={executeMacro}
        focusMode={focusMode} onToggleFocus={toggleFocus} healthVitals={healthVitals}
        smartReplies={smartReplies} clipboardHistory={clipboardHistory} pomodoroTime={pomodoroTime}
        onAddRule={addRule} communications={communications} dndMode={dndMode} calendarEvents={calendarEvents}
        analyticsToday={analyticsToday} analyticsWeek={analyticsWeek} moodToday={moodToday}
        moodHistory={moodHistory} distractionScore={distractionScore} systemSnapshot={systemSnapshot}
        batteryWarning={batteryWarning} snippets={snippets} layouts={layouts} layoutResult={layoutResult}
        onSaveLayout={saveLayout} onRestoreLayout={restoreLayout} onDeleteLayout={deleteLayout}
        onAddSnippet={addSnippet} onDeleteSnippet={deleteSnippet} onExpandSnippet={expandSnippet}
        onGetAnalytics={getAnalytics} isTranscribing={isTranscribing} onToggleTranscription={toggleTranscription}
        transcriptionData={transcriptionData} meetingNotes={meetingNotes} onGetMeetingNotes={getMeetingNotes}
        phoneNotifications={phoneNotifications} phoneBridgeStatus={phoneBridgeStatus} onTogglePhoneBridge={togglePhoneBridge}
        faceLockEnabled={faceLockEnabled} onToggleFaceLock={toggleFaceLock}
        keystrokeEnabled={keystrokeEnabled} onToggleKeystroke={toggleKeystroke}
        screenPrivacyEnabled={screenPrivacyEnabled} onToggleScreenPrivacy={toggleScreenPrivacy}
        onKillProcess={killProcess} currentLocation={currentLocation} journey={journey}
        onGetJourney={getJourney} deepWorkScore={deepWorkScore} weeklyScores={weeklyScores}
        goals={goals} onAddGoal={addGoal} onDeleteGoal={deleteGoal}
        networkData={networkData} networkAlert={networkAlert}
        onGenerateReport={generateReport}
        presenceStatus={presenceStatus}
        tunnelInfo={tunnelInfo}
        onTogglePresence={togglePresence}
        onTestPush={testPush}
        onGetTunnel={getTunnel}
      />
    </div>
  );
}