import time, threading, re, random, os, shutil, ctypes, subprocess
import pyautogui, psutil, pyperclip, pyttsx3
from flask import Flask, jsonify, request
from flask_socketio import SocketIO
from flask_cors import CORS

from window_tracker       import get_active_window_info
from sentiment_analyzer   import analyze_sentiment
from ocr_scanner          import background_ocr_loop
from database             import (
    get_db, start_app_session, end_app_session,
    get_usage_today, get_usage_week,
    log_mood, get_mood_today, get_mood_history,
    log_distraction, get_distraction_streak, get_distraction_count_today,
    add_snippet, delete_snippet, get_all_snippets, find_snippet,
    save_meeting_note, get_recent_meeting_notes,
    queue_notification, get_pending_notifications, mark_notifications_delivered,
)
from face_lock            import face_lock_loop, set_enabled as set_face_lock, is_enabled as face_lock_on
from meeting_transcriber  import transcription_loop, set_transcribing, is_transcribing
from process_monitor      import process_monitor_loop, kill_process, get_system_snapshot
from kde_connect          import phone_bridge_loop, set_enabled as set_phone_bridge
from window_layout        import capture_layout, restore_layout, get_all_layouts, delete_layout
from keystroke_monitor    import keystroke_monitor_loop, set_enabled as set_keystroke_monitor
from notification_batcher import notification_batcher_loop, add_notification
from location_tracker     import location_tracker_loop, get_current_location, get_today_journey
from deep_work_score      import calculate_deep_work_score, get_weekly_scores
from goal_tracker         import set_goal, delete_goal, get_all_goals, evaluate_goals, goal_monitor_loop
from network_monitor      import network_monitor_loop, get_active_connections
from smart_meeting_prep   import meeting_prep_loop
from screen_privacy       import screen_privacy_loop, set_enabled as set_screen_privacy, is_enabled as screen_privacy_on
from clipboard_sanitizer  import check_clipboard_safety
from weekly_report        import generate_html_report, save_report_html, weekly_report_loop
from telegram_bot         import telegram_bot_loop, set_callbacks as set_telegram_callbacks, send_message as tg_send
from phone_presence       import phone_presence_loop, set_enabled as set_presence, is_enabled as presence_on
from ntfy_push            import (push_security_alert, push_focus_violation, push_battery_low,
                                   push_meeting_prep, push_presence_away, push_presence_back,
                                   push_weekly_report, push_posture_reminder, push_network_alert,
                                   push_privacy_alert, push_custom)
from cloudflare_tunnel    import tunnel_loop, get_tunnel_url, stop_tunnel
from screen_privacy       import screen_privacy_loop, set_enabled as set_screen_privacy, is_enabled as screen_privacy_on
from clipboard_sanitizer  import check_clipboard_safety
from weekly_report        import generate_html_report, save_report_html, weekly_report_loop

db = get_db()

tts_engine = pyttsx3.init()
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading", logger=True, engineio_logger=True)

# ── Ollama LLM ─────────────────────────────────────────────────────────────────
def llm_smart_reply(context, message):
    try:
        import requests as req
        payload = {
            "model": "llama3",
            "prompt": (
                f"User is using: {context}. They received: \"{message}\". "
                f"Suggest 3 short natural reply options, one per line, no numbering."
            ),
            "stream": False,
        }
        r = req.post("http://localhost:11434/api/generate", json=payload, timeout=5)
        if r.status_code == 200:
            replies = [l.strip() for l in r.json().get("response","").strip().split("\n") if l.strip()][:3]
            if replies: return replies
    except Exception:
        pass
    return analyze_sentiment(message).get("smart_replies", ["Ok", "Got it", "On my way"])

# ── State ──────────────────────────────────────────────────────────────────────
current_window       = None
clients              = 0
focus_mode           = False
pomodoro_active      = False
pomodoro_time        = 0
focus_sessions_today = 0
clipboard_history    = []
rules                = []
communication_logs   = []
dnd_mode             = False
active_duration_secs = 0
battery_warning_msg  = None

contact_list = [
    {"id":1,"name":"Alice Smith","app":"WhatsApp","status":"Online","avatar":"👩"},
    {"id":2,"name":"Boss","app":"Teams","status":"Busy","avatar":"👨‍💼"},
    {"id":3,"name":"Mom","app":"SMS","status":"Offline","avatar":"👵"},
    {"id":4,"name":"Delivery Guy","app":"Phone","status":"Unknown","avatar":"🛵"},
]
calendar_events = [
    {"time":"10:00 AM","title":"Daily Standup"},
    {"time":"1:00 PM","title":"Lunch Break"},
    {"time":"3:30 PM","title":"Sync with Client"},
]
dnd_apps = ["zoom","teams","discord","meet"]

# ── Socket: connect ────────────────────────────────────────────────────────────
@socketio.on("connect")
def handle_connect(auth=None):
    global clients
    clients += 1
    socketio.emit("status", {"message": "Connected to OmniSense"})
    if current_window: socketio.emit("window_changed", current_window)
    socketio.emit("snippets_update",   get_all_snippets())
    socketio.emit("layouts_update",    get_all_layouts())
    socketio.emit("analytics_today",   get_usage_today())
    socketio.emit("mood_today",        get_mood_today())
    socketio.emit("goals_update",      evaluate_goals(db, get_usage_today()))
    socketio.emit("distraction_score", {"streak": get_distraction_streak(), "today": get_distraction_count_today()})
    socketio.emit("location_update",   get_current_location())
    socketio.emit("journey_update",    get_today_journey(db))
    _emit_deep_work_score()

@socketio.on("disconnect")
def handle_disconnect():
    global clients
    clients -= 1
    end_app_session()

def _emit_deep_work_score():
    usage = get_usage_today()
    score = calculate_deep_work_score(usage, get_distraction_count_today(), focus_sessions_today)
    socketio.emit("deep_work_score", score)

# ── Socket: focus ──────────────────────────────────────────────────────────────
@socketio.on("toggle_focus_mode")
def handle_focus_toggle(data):
    global focus_mode, pomodoro_active, pomodoro_time, focus_sessions_today
    focus_mode = data.get("enabled", False)
    if focus_mode:
        pomodoro_active = True
        pomodoro_time   = 25 * 60
    else:
        pomodoro_active = False
        pomodoro_time   = 0
        if focus_mode is False:
            focus_sessions_today += 1

@socketio.on("add_rule")
def handle_add_rule(data): rules.append(data)

@socketio.on("remove_rule")
def handle_remove_rule(data):
    global rules
    rules = [r for r in rules if r.get("id") != data.get("id")]

# ── Socket: security ───────────────────────────────────────────────────────────
@socketio.on("toggle_face_lock")
def handle_face_lock(data):
    set_face_lock(data.get("enabled", False))
    socketio.emit("face_lock_status", {"enabled": data.get("enabled", False)})

@socketio.on("toggle_screen_privacy")
def handle_screen_privacy(data):
    set_screen_privacy(data.get("enabled", False))
    socketio.emit("screen_privacy_status", {"enabled": data.get("enabled", False)})

@socketio.on("toggle_keystroke_monitor")
def handle_keystroke(data):
    set_keystroke_monitor(data.get("enabled", False))
    socketio.emit("keystroke_monitor_status", {"enabled": data.get("enabled", False)})

# ── Socket: transcription ──────────────────────────────────────────────────────
@socketio.on("toggle_transcription")
def handle_transcription(data):
    set_transcribing(data.get("enabled", False))
    socketio.emit("transcription_status", {"enabled": data.get("enabled", False)})

@socketio.on("get_meeting_notes")
def handle_get_notes(_): socketio.emit("meeting_notes", get_recent_meeting_notes())

# ── Socket: phone bridge ───────────────────────────────────────────────────────
@socketio.on("toggle_phone_bridge")
def handle_phone_bridge(data):
    set_phone_bridge(data.get("enabled", False), data.get("mode", "kde"))
    socketio.emit("phone_bridge_status", {"enabled": data.get("enabled", False), "mode": data.get("mode","kde")})

# ── Socket: processes ──────────────────────────────────────────────────────────
@socketio.on("kill_process")
def handle_kill_process(data):
    if data.get("pid"):
        socketio.emit("kill_result", kill_process(int(data["pid"])))

# ── Socket: layouts ────────────────────────────────────────────────────────────
@socketio.on("save_layout")
def handle_save_layout(data):
    socketio.emit("layout_saved",   capture_layout(data.get("name","default")))
    socketio.emit("layouts_update", get_all_layouts())

@socketio.on("restore_layout")
def handle_restore_layout(data):
    socketio.emit("layout_restored", restore_layout(data.get("name")))

@socketio.on("delete_layout")
def handle_delete_layout(data):
    delete_layout(data.get("name"))
    socketio.emit("layouts_update", get_all_layouts())

# ── Socket: snippets ───────────────────────────────────────────────────────────
@socketio.on("add_snippet")
def handle_add_snippet(data):
    t, e = data.get("trigger","").strip(), data.get("expansion","").strip()
    if t and e:
        add_snippet(t, e)
        socketio.emit("snippets_update", get_all_snippets())

@socketio.on("delete_snippet")
def handle_delete_snippet(data):
    if data.get("trigger"):
        delete_snippet(data["trigger"])
        socketio.emit("snippets_update", get_all_snippets())

@socketio.on("expand_snippet")
def handle_expand_snippet(data):
    expansion = find_snippet(data.get("trigger",""))
    if expansion:
        socketio.emit("snippet_expanded", {"trigger": data["trigger"], "expansion": expansion})
        try: pyperclip.copy(expansion); time.sleep(0.1); pyautogui.hotkey("ctrl","v")
        except Exception as e: print(f"[Snippet] {e}")

# ── Socket: goals ──────────────────────────────────────────────────────────────
@socketio.on("add_goal")
def handle_add_goal(data):
    set_goal(db, data.get("goal_type","min_time"), data.get("target_app",""), data.get("target_minutes",60), data.get("label",""))
    socketio.emit("goals_update", evaluate_goals(db, get_usage_today()))

@socketio.on("delete_goal")
def handle_delete_goal(data):
    delete_goal(db, data.get("id",""))
    socketio.emit("goals_update", evaluate_goals(db, get_usage_today()))

# ── Socket: analytics ─────────────────────────────────────────────────────────
@socketio.on("get_analytics")
def handle_get_analytics(_):
    socketio.emit("analytics_today",   get_usage_today())
    socketio.emit("analytics_week",    get_usage_week())
    socketio.emit("mood_today",        get_mood_today())
    socketio.emit("mood_history",      get_mood_history())
    socketio.emit("distraction_score", {"streak": get_distraction_streak(), "today": get_distraction_count_today()})
    _emit_deep_work_score()
    socketio.emit("weekly_scores",     get_weekly_scores(db))

# ── Socket: journey ────────────────────────────────────────────────────────────
@socketio.on("get_journey")
def handle_get_journey(_):
    socketio.emit("journey_update",  get_today_journey(db))
    socketio.emit("location_update", get_current_location())

# ── Socket: report ─────────────────────────────────────────────────────────────
@socketio.on("generate_report")
def handle_generate_report(_):
    try:
        html = generate_html_report(db)
        path = save_report_html(html)
        push_weekly_report(path)
        tg_send(f"📊 Weekly report ready! View at: http://localhost:5000/api/report/html")
        socketio.emit("weekly_report_ready", {"message": "Report generated!", "path": path, "html": html})
    except Exception as e:
        socketio.emit("weekly_report_ready", {"error": str(e)})

# ── Socket: phone presence ─────────────────────────────────────────────────────
@socketio.on("toggle_presence")
def handle_presence(data):
    enabled  = data.get("enabled", False)
    phone_ip = data.get("phone_ip", "")
    set_presence(enabled, phone_ip)
    socketio.emit("presence_status", {"enabled": enabled, "phone_ip": phone_ip})

# ── Socket: tunnel ─────────────────────────────────────────────────────────────
@socketio.on("get_tunnel_url")
def handle_get_tunnel(_):
    socketio.emit("tunnel_url", {"url": get_tunnel_url(), "active": bool(get_tunnel_url())})

# ── Socket: push notification test ────────────────────────────────────────────
@socketio.on("test_push")
def handle_test_push(_):
    push_custom("OmniSense Test", "Push notifications are working!")
    tg_send("🔔 Test notification from OmniSense!")
    socketio.emit("push_test_result", {"success": True})

# ── Socket: macros ─────────────────────────────────────────────────────────────
@socketio.on("execute_macro")
def handle_macro(data):
    global focus_mode, pomodoro_active, pomodoro_time
    action = data.get("action","")
    try:
        if action == "play_pause":          pyautogui.press("playpause")
        elif action == "copy_url":          pyautogui.hotkey("ctrl","l"); time.sleep(0.1); pyautogui.hotkey("ctrl","c")
        elif action.startswith("type_reply|"): pyautogui.write(action.split("|",1)[1]); pyautogui.press("enter")
        elif action == "kill_heavy_apps":
            snap = get_system_snapshot()
            for p in snap["top_processes"][:3]:
                if p["cpu"] > 20: kill_process(p["pid"])
        elif action == "volume_up":         pyautogui.press("volumeup")
        elif action == "volume_down":       pyautogui.press("volumedown")
        elif action == "next_track":        pyautogui.press("nexttrack")
        elif action == "prev_track":        pyautogui.press("prevtrack")
        elif action == "lock_pc":           ctypes.windll.user32.LockWorkStation()
        elif action.startswith("speak|"):   tts_engine.say(action.split("|",1)[1]); tts_engine.runAndWait()
        elif action.startswith("launch|"):
            apps = {"calc":"calc.exe","notepad":"notepad.exe","explorer":"explorer.exe"}
            a = action.split("|",1)[1]
            if a in apps: subprocess.Popen(apps[a])
        elif action.startswith("snippet|"):
            exp = find_snippet(action.split("|",1)[1])
            if exp: pyperclip.copy(exp); time.sleep(0.1); pyautogui.hotkey("ctrl","v")
        elif action.startswith("omni|"):
            cmd = action.split("|",1)[1].lower()
            if "lock"     in cmd: ctypes.windll.user32.LockWorkStation()
            elif "speak"  in cmd: tts_engine.say(cmd.replace("speak","").strip()); tts_engine.runAndWait()
            elif "google" in cmd or "search" in cmd:
                q = cmd.replace("google","").replace("search","").strip()
                subprocess.Popen(f"start https://www.google.com/search?q={q}", shell=True)
            elif "calc"   in cmd: subprocess.Popen("calc.exe")
            elif "focus"  in cmd:
                focus_mode = True; pomodoro_active = True; pomodoro_time = 25*60
                socketio.emit("focus_status", {"enabled": True})
            elif "report" in cmd:
                html = generate_html_report(db)
                path = save_report_html(html)
                socketio.emit("weekly_report_ready", {"message":"Report ready!","path":path,"html":html})
    except Exception as e:
        print(f"Macro error: {e}")
    socketio.emit("action_response", {"status":"success","action":action})

# ── Background threads ─────────────────────────────────────────────────────────
def background_monitor():
    global current_window, dnd_mode
    print("Window monitor started.")
    while True:
        if clients > 0:
            info      = get_active_window_info()
            app_lower = info.get("app_name","").lower()
            new_dnd   = any(d in app_lower for d in dnd_apps) or focus_mode
            if new_dnd != dnd_mode:
                dnd_mode = new_dnd
                socketio.emit("dnd_status", {"enabled": dnd_mode})
            if focus_mode:
                bad = ["youtube","tiktok","twitter","instagram","facebook"]
                if any(w in info.get("title","").lower() for w in bad):
                    log_distraction(info.get("app_name"), info.get("title"))
                    socketio.emit("focus_violation", {"app": info.get("app_name","Unknown")})
                    pyautogui.hotkey("ctrl","w")
                    socketio.emit("distraction_score", {"streak":get_distraction_streak(),"today":get_distraction_count_today()})
                    _emit_deep_work_score()
            title_changed = not current_window or info.get("title") != current_window.get("title")
            if title_changed:
                sentiment = analyze_sentiment(info.get("title",""))
                info["sentiment"] = sentiment
                log_mood(sentiment["label"], sentiment["score"], source="window")
                start_app_session(info.get("app_name","Unknown"), info.get("title",""), sentiment["label"])
                current_window = info
                socketio.emit("window_changed", info)
                socketio.emit("analytics_today", get_usage_today())
                socketio.emit("mood_today",      get_mood_today())
                _emit_deep_work_score()
        time.sleep(1)

def health_monitor_loop():
    global active_duration_secs
    print("Health monitor started.")
    while True:
        try:
            if clients > 0:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory().percent
                socketio.emit("health_vitals", {"cpu":cpu,"ram":ram})
                active_duration_secs += 1
                if active_duration_secs % 60 == 0:
                    add_notification("Posture Reminder","Take a 20-second break!","normal")
                    socketio.emit("posture_alert",{"message":"You've been active for a while! Take a 20-second break."})
                for rule in rules:
                    if rule.get("trigger") == "cpu_high" and cpu > 85:
                        if rule.get("action") == "kill_apps":
                            snap = get_system_snapshot()
                            for p in snap["top_processes"][:2]:
                                if p["cpu"] > 30: kill_process(p["pid"])
            else:
                active_duration_secs = 0; time.sleep(1)
        except Exception as e:
            print(f"Health error: {e}"); time.sleep(1)

def copy_type_detector(text):
    if re.match(r"^https?://", text): return "url"
    if "@" in text and "." in text:   return "email"
    if re.match(r"^\+?\d{10,14}$", text.replace("-","").replace(" ","")): return "phone"
    return "text"

def clipboard_monitor_loop():
    global clipboard_history
    print("Clipboard monitor started.")
    last = ""
    while True:
        try:
            if clients > 0:
                cur = pyperclip.paste()
                if cur and cur != last:
                    last = cur
                    if not any(isinstance(i,dict) and i.get("text")==cur for i in clipboard_history):
                        itype   = copy_type_detector(cur)
                        snippet = find_snippet(cur.strip())
                        safety  = check_clipboard_safety(cur)
                        item    = {"text":cur,"type":itype,"snippet":snippet,"safe":safety["is_safe"],"warnings":safety["findings"]}
                        clipboard_history.insert(0, item)
                        if len(clipboard_history) > 10: clipboard_history.pop()
                        socketio.emit("clipboard_update", clipboard_history)
                        if not safety["is_safe"]:
                            socketio.emit("clipboard_security_alert", {"message":safety["message"],"findings":safety["findings"]})
            time.sleep(1)
        except Exception: time.sleep(1)

def pomodoro_tick_loop():
    global pomodoro_time, pomodoro_active, focus_mode, focus_sessions_today
    print("Pomodoro started.")
    while True:
        if pomodoro_active and pomodoro_time > 0:
            pomodoro_time -= 1
            socketio.emit("pomodoro_tick", {"remaining":pomodoro_time})
            if pomodoro_time <= 0:
                pomodoro_active = False; focus_mode = False
                focus_sessions_today += 1
                socketio.emit("focus_status",  {"enabled":False})
                socketio.emit("pomodoro_done", {"message":"Pomodoro complete! Take a 5-minute break."})
                _emit_deep_work_score()
        time.sleep(1)

def communications_monitor_loop():
    global communication_logs
    print("Comms monitor started.")
    communication_logs = [
        {"id":"log_1","type":"sms","contact":"Alice Smith","message":"Are we still on for lunch?","timestamp":"10:30 AM","replies":["Yes!","Running late","Can we reschedule?"],"sentiment":"neutral"},
        {"id":"log_2","type":"call","contact":"Mom","status":"Missed","timestamp":"9:15 AM"},
    ]
    while True:
        if clients > 0:
            socketio.emit("communications_update", {"logs":communication_logs,"contacts":contact_list})
            socketio.emit("calendar_update", calendar_events)
            if random.random() < 0.1 and not dnd_mode:
                is_sms  = random.random() < 0.7
                contact = random.choice([c for c in contact_list if c["name"] != "Delivery Guy"])["name"]
                if is_sms:
                    msg     = random.choice(["Where are you?","Can you check that doc?","Sounds good!","Call me when free.","I am so mad right now!"])
                    replies = llm_smart_reply(current_window.get("app_name","") if current_window else "", msg)
                    sent    = analyze_sentiment(msg)
                    new_item = {"id":f"log_{random.randint(1000,9999)}","type":"sms","contact":contact,"message":msg,"timestamp":"Just now","replies":replies,"sentiment":sent.get("label","neutral")}
                else:
                    new_item = {"id":f"log_{random.randint(1000,9999)}","type":"call","contact":contact,"status":"Missed","timestamp":"Just now"}
                communication_logs.insert(0, new_item)
                if len(communication_logs) > 20: communication_logs.pop()
                socketio.emit("communications_update", {"logs":communication_logs,"contacts":contact_list})
        time.sleep(5)

def file_organizer_loop():
    print("File organizer started.")
    base = os.path.join(os.path.expanduser("~"),"Desktop","OmniDownloads")
    dirs = {"Images":[".jpg",".jpeg",".png",".gif",".webp"],"Docs":[".pdf",".docx",".txt",".xlsx",".pptx"],"Installers":[".exe",".msi"],"Videos":[".mp4",".mkv",".avi",".mov"],"Audio":[".mp3",".wav",".flac"],"Archives":[".zip",".rar",".7z"]}
    os.makedirs(base, exist_ok=True)
    for d in dirs: os.makedirs(os.path.join(base,d), exist_ok=True)
    while True:
        try:
            for item in os.listdir(base):
                path = os.path.join(base,item)
                if os.path.isfile(path):
                    _,ext = os.path.splitext(item); ext = ext.lower()
                    moved = False
                    for dname,exts in dirs.items():
                        if ext in exts: shutil.move(path,os.path.join(base,dname,item)); moved=True; break
                    if not moved and ext: os.makedirs(os.path.join(base,"Others"),exist_ok=True); shutil.move(path,os.path.join(base,"Others",item))
        except Exception as e: print(f"File organizer error: {e}")
        time.sleep(5)

# ── REST API ───────────────────────────────────────────────────────────────────
@app.route("/")
def home(): return "<h1>OmniSense Backend</h1><a href='http://localhost:5173'>Dashboard</a>"

@app.route("/api/analytics")
def api_analytics():
    return jsonify({"today":get_usage_today(),"week":get_usage_week(),"mood_today":get_mood_today(),"mood_history":get_mood_history(),"distraction_streak":get_distraction_streak(),"distraction_today":get_distraction_count_today(),"deep_work":calculate_deep_work_score(get_usage_today(),get_distraction_count_today(),focus_sessions_today),"weekly_scores":get_weekly_scores(db)})

@app.route("/api/journey")
def api_journey(): return jsonify({"today":get_today_journey(db),"current":get_current_location()})

@app.route("/api/goals")
def api_goals(): return jsonify(evaluate_goals(db, get_usage_today()))

@app.route("/api/network")
def api_network(): return jsonify(get_active_connections())

@app.route("/api/report")
def api_report():
    html = generate_html_report(db)
    path = save_report_html(html)
    return jsonify({"path":path,"generated":True})

@app.route("/api/report/html")
def api_report_html():
    html = generate_html_report(db)
    from flask import Response
    return Response(html, mimetype="text/html")

@app.route("/api/snippets")
def api_snippets(): return jsonify(get_all_snippets())

@app.route("/api/layouts")
def api_layouts(): return jsonify(get_all_layouts())

@app.route("/api/meeting-notes")
def api_meeting_notes(): return jsonify(get_recent_meeting_notes())

@app.route("/api/system")
def api_system(): return jsonify(get_system_snapshot())

@app.route("/api/sync", methods=["POST"])
def api_sync():
    global communication_logs
    data = request.json
    if not data: return jsonify({"error":"No data"}), 400
    msg_type = data.get("type","sms"); contact = data.get("contact","Unknown"); msg = data.get("message","")
    item = {"id":f"log_{random.randint(1000,9999)}","type":msg_type,"contact":contact,"timestamp":"Just now"}
    if msg_type == "sms":
        item["message"] = msg; item["replies"] = llm_smart_reply(contact,msg); item["sentiment"] = analyze_sentiment(msg).get("label","neutral")
    else: item["status"] = data.get("status","Missed")
    communication_logs.insert(0,item)
    if len(communication_logs) > 20: communication_logs.pop()
    socketio.emit("communications_update",{"logs":communication_logs,"contacts":contact_list})
    return jsonify({"status":"success","log_id":item["id"]})

# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    def _get_app(): return current_window.get("app_name","Unknown") if current_window else "Unknown"
    def _get_calendar(): return calendar_events
    def _set_dnd(v):
        global dnd_mode; dnd_mode = v; socketio.emit("dnd_status",{"enabled":v})
    def _set_transcribing(v): set_transcribing(v); socketio.emit("transcription_status",{"enabled":v})

    # ── Wire Telegram bot callbacks ────────────────────────────────────────────
    def _tg_get_status():
        snap = get_system_snapshot()
        loc  = get_current_location()
        return {
            "cpu":      snap.get("cpu", 0),
            "ram":      snap.get("ram", 0),
            "app":      current_window.get("app_name","Unknown") if current_window else "Unknown",
            "title":    current_window.get("title","") if current_window else "",
            "focus":    focus_mode,
            "dnd":      dnd_mode,
            "location": f"{loc.get('display_name','?')} ({loc.get('city','?')})",
        }
    def _tg_lock():       ctypes.windll.user32.LockWorkStation()
    def _tg_start_focus():
        global focus_mode, pomodoro_active, pomodoro_time
        focus_mode = True; pomodoro_active = True; pomodoro_time = 25*60
        socketio.emit("focus_status", {"enabled": True})
    def _tg_stop_focus():
        global focus_mode, pomodoro_active, pomodoro_time
        focus_mode = False; pomodoro_active = False; pomodoro_time = 0
        socketio.emit("focus_status", {"enabled": False})
    def _tg_toggle_dnd():
        global dnd_mode; dnd_mode = not dnd_mode
        socketio.emit("dnd_status", {"enabled": dnd_mode})
        return dnd_mode
    def _tg_speak(text):  tts_engine.say(text); tts_engine.runAndWait()
    def _tg_run_omni(cmd): socketio.emit("action_response", {"action": f"omni|{cmd}"})
    def _tg_get_location(): return {"current": get_current_location(), "journey": get_today_journey(db)}
    def _tg_get_score():    return calculate_deep_work_score(get_usage_today(), get_distraction_count_today(), focus_sessions_today)
    def _tg_get_goals():    return evaluate_goals(db, get_usage_today())
    def _tg_generate_report():
        html = generate_html_report(db)
        return save_report_html(html)
    def _tg_save_note(text):
        try:
            db["notes"].insert_one({"text": text, "timestamp": __import__("datetime").datetime.utcnow()})
        except Exception: pass

    set_telegram_callbacks({
        "get_status":      _tg_get_status,
        "lock":            _tg_lock,
        "start_focus":     _tg_start_focus,
        "stop_focus":      _tg_stop_focus,
        "toggle_dnd":      _tg_toggle_dnd,
        "speak":           _tg_speak,
        "run_omni":        _tg_run_omni,
        "get_location":    _tg_get_location,
        "get_score":       _tg_get_score,
        "get_goals":       _tg_get_goals,
        "generate_report": _tg_generate_report,
        "save_note":       _tg_save_note,
    })

    threads = [
        threading.Thread(target=background_monitor,                                                    daemon=True),
        threading.Thread(target=background_ocr_loop,          args=(socketio,),                       daemon=True),
        threading.Thread(target=health_monitor_loop,                                                   daemon=True),
        threading.Thread(target=clipboard_monitor_loop,                                                daemon=True),
        threading.Thread(target=pomodoro_tick_loop,                                                    daemon=True),
        threading.Thread(target=communications_monitor_loop,                                           daemon=True),
        threading.Thread(target=file_organizer_loop,                                                   daemon=True),
        threading.Thread(target=face_lock_loop,               args=(socketio,),                       daemon=True),
        threading.Thread(target=transcription_loop,           args=(socketio, _get_app),              daemon=True),
        threading.Thread(target=process_monitor_loop,         args=(socketio,),                       daemon=True),
        threading.Thread(target=phone_bridge_loop,            args=(socketio,),                       daemon=True),
        threading.Thread(target=keystroke_monitor_loop,       args=(socketio,),                       daemon=True),
        threading.Thread(target=notification_batcher_loop,    args=(socketio,),                       daemon=True),
        threading.Thread(target=location_tracker_loop,        args=(socketio, db),                    daemon=True),
        threading.Thread(target=goal_monitor_loop,            args=(socketio, db, get_usage_today),   daemon=True),
        threading.Thread(target=network_monitor_loop,         args=(socketio,),                       daemon=True),
        threading.Thread(target=meeting_prep_loop,            args=(socketio,_get_calendar,_set_dnd,_set_transcribing), daemon=True),
        threading.Thread(target=screen_privacy_loop,          args=(socketio,),                       daemon=True),
        threading.Thread(target=weekly_report_loop,           args=(socketio, db),                    daemon=True),
        threading.Thread(target=phone_presence_loop,          args=(socketio,),                       daemon=True),
        threading.Thread(target=telegram_bot_loop,            args=(socketio,),                       daemon=True),
        threading.Thread(target=tunnel_loop,                  args=(socketio, 5000),                  daemon=True),
    ]
    for t in threads: t.start()
    print("🚀 OmniSense server running on http://localhost:5000")
    socketio.run(app, host="0.0.0.0", port=5000, allow_unsafe_werkzeug=True)