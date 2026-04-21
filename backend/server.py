import time
import threading
import pyautogui
import psutil
from flask import Flask, jsonify
from flask_socketio import SocketIO
from flask_cors import CORS
from window_tracker import get_active_window_info
from sentiment_analyzer import analyze_sentiment
from ocr_scanner import background_ocr_loop
import ctypes
import subprocess
import pyttsx3
import pyperclip

tts_engine = pyttsx3.init()

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def home():
    return "<h1>OmniSense Backend is Running</h1><p>Please visit the frontend at <a href='http://localhost:5173'>http://localhost:5173</a></p>"

# State
current_window = None
clients = 0
focus_mode = False
pomodoro_active = False
pomodoro_time = 0
clipboard_history = []
rules = []

@socketio.on('connect')
def handle_connect():
    global clients
    clients += 1
    print(f"Client connected. Total clients: {clients}")
    socketio.emit('status', {'message': 'Connected to OmniSense PC Server'})
    if current_window:
        socketio.emit('window_changed', current_window)

@socketio.on('disconnect')
def handle_disconnect():
    global clients
    clients -= 1
    print(f"Client disconnected. Total clients: {clients}")

@socketio.on('toggle_focus_mode')
def handle_focus_toggle(data):
    global focus_mode, pomodoro_active, pomodoro_time
    focus_mode = data.get('enabled', False)
    if focus_mode:
        pomodoro_active = True
        pomodoro_time = 25 * 60
    else:
        pomodoro_active = False
        pomodoro_time = 0
    print(f"Focus mode is now: {focus_mode}, Pomodoro active: {pomodoro_active}")

@socketio.on('add_rule')
def handle_add_rule(data):
    global rules
    rules.append(data)
    print("Added rule:", data)

@socketio.on('remove_rule')
def handle_remove_rule(data):
    global rules
    rules = [r for r in rules if r.get('id') != data.get('id')]
    print("Removed rule:", data.get('id'))

@socketio.on('execute_macro')
def handle_macro(data):
    action = data.get('action')
    print(f"Executing macro: {action}")
    try:
        if action == 'play_pause':
            pyautogui.press('playpause') # Media play/pause global hook
        elif action == 'copy_url':
            pyautogui.hotkey('ctrl', 'l') # Select URL bar
            time.sleep(0.1)
            pyautogui.hotkey('ctrl', 'c') # Copy text
        elif action.startswith('type_reply|'):
            reply_text = action.split('|', 1)[1]
            pyautogui.write(reply_text)
            pyautogui.press('enter')
        elif action == 'quick_reply_on_it': # Fallback legacy
            pyautogui.write('On it!')
            pyautogui.press('enter')
        elif action == 'quick_reply_later': # Fallback legacy
            pyautogui.write('Call u later')
            pyautogui.press('enter')
        elif action == 'open_link':
            pyautogui.hotkey('ctrl', 't') 
        elif action == 'kill_heavy_apps':
            print("Force quitting heavy apps.. (Mocked for safety)")
            # Simulated: in reality we'd do psutil.Process(pid).kill()
        elif action == 'volume_up':
            pyautogui.press('volumeup')
        elif action == 'volume_down':
            pyautogui.press('volumedown')
        elif action == 'next_track':
            pyautogui.press('nexttrack')
        elif action == 'prev_track':
            pyautogui.press('prevtrack')
        elif action == 'lock_pc':
            print("Locking PC securely...")
            ctypes.windll.user32.LockWorkStation()
        elif action.startswith('speak|'):
            speak_text = action.split('|', 1)[1]
            print(f"Speaking: {speak_text}")
            tts_engine.say(speak_text)
            tts_engine.runAndWait()
        elif action.startswith('launch|'):
            app_to_launch = action.split('|', 1)[1]
            if app_to_launch == 'calc':
                subprocess.Popen("calc.exe")
            elif app_to_launch == 'notepad':
                subprocess.Popen("notepad.exe")
            elif app_to_launch == 'explorer':
                subprocess.Popen("explorer.exe")
        elif action.startswith('omni|'):
            cmd = action.split('|', 1)[1].lower()
            if 'lock' in cmd:
                ctypes.windll.user32.LockWorkStation()
            elif 'speak' in cmd:
                speak_text = cmd.replace('speak', '').strip()
                tts_engine.say(speak_text)
                tts_engine.runAndWait()
            elif 'google' in cmd or 'search' in cmd:
                query = cmd.replace('google', '').replace('search', '').strip()
                subprocess.Popen(f"start https://www.google.com/search?q={query}", shell=True)
            elif 'calc' in cmd:
                subprocess.Popen("calc.exe")
            elif 'focus' in cmd:
                global focus_mode, pomodoro_active, pomodoro_time
                focus_mode = True
                pomodoro_active = True
                pomodoro_time = 25 * 60
                socketio.emit('focus_status', {'enabled': True})
    except Exception as e:
        print(f"Error acting on macro: {e}")

    socketio.emit('action_response', {'status': 'success', 'action': action})

def background_monitor():
    global current_window, focus_mode
    print("Background Window monitor started.")
    while True:
        if clients > 0:
            window_info = get_active_window_info()
            
            # --- IDEA 1: FOCUS SHIELD ---
            if focus_mode:
                bad_words = ['youtube', 'tiktok', 'twitter', 'instagram', 'facebook']
                title_lower = window_info.get('title', '').lower()
                if any(w in title_lower for w in bad_words):
                    print("FOCUS VIOLATION DETECTED! Closing tab...")
                    socketio.emit('focus_violation', {'app': window_info.get('app_name', 'Unknown')})
                    pyautogui.hotkey('ctrl', 'w') # Close tab out from underneath them
            
            title_changed = not current_window or window_info.get('title') != current_window.get('title')
            
            if title_changed:
                current_window = window_info
                text_content = window_info.get('title', '')
                sentiment = analyze_sentiment(text_content)
                window_info['sentiment'] = sentiment
                socketio.emit('window_changed', window_info)
                
        time.sleep(1)

def health_monitor_loop(socket_instance):
    print("Health monitor thread started.")
    while True:
        try:
            if clients > 0:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory().percent
                socket_instance.emit('health_vitals', {'cpu': cpu, 'ram': ram})
                
                # Check Rules
                for rule in rules:
                    if rule.get('trigger') == 'cpu_high' and cpu > 85:
                        if rule.get('action') == 'kill_apps':
                            print("Rule Action: Killing heavy apps")
            else:
                time.sleep(1)
        except Exception as e:
            print(f"Health monitor error: {e}")
            time.sleep(1)

def clipboard_monitor_loop(socket_instance):
    global clipboard_history
    print("Clipboard monitor started.")
    last_paste = ""
    while True:
        try:
            if clients > 0:
                current_paste = pyperclip.paste()
                if current_paste and current_paste != last_paste:
                    last_paste = current_paste
                    if current_paste not in clipboard_history:
                        clipboard_history.insert(0, current_paste)
                        if len(clipboard_history) > 10:
                            clipboard_history.pop()
                        socket_instance.emit('clipboard_update', clipboard_history)
            time.sleep(1)
        except:
            time.sleep(1)

def pomodoro_tick_loop(socket_instance):
    global pomodoro_time, pomodoro_active, focus_mode
    print("Pomodoro tracker started.")
    while True:
        if pomodoro_active and pomodoro_time > 0:
            pomodoro_time -= 1
            socket_instance.emit('pomodoro_tick', {'remaining': pomodoro_time})
            if pomodoro_time <= 0:
                pomodoro_active = False
                focus_mode = False
                socket_instance.emit('focus_status', {'enabled': False})
        time.sleep(1)

if __name__ == '__main__':
    monitor_thread = threading.Thread(target=background_monitor, daemon=True)
    monitor_thread.start()
    
    ocr_thread = threading.Thread(target=background_ocr_loop, args=(socketio,), daemon=True)
    ocr_thread.start()
    
    health_thread = threading.Thread(target=health_monitor_loop, args=(socketio,), daemon=True)
    health_thread.start()
    
    clip_thread = threading.Thread(target=clipboard_monitor_loop, args=(socketio,), daemon=True)
    clip_thread.start()
    
    pom_thread = threading.Thread(target=pomodoro_tick_loop, args=(socketio,), daemon=True)
    pom_thread.start()
    
    print("Starting OmniSense server on port 5000...")
    socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True) 
