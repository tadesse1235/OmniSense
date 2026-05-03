"""
ntfy_push.py – Push notifications to phone via ntfy.sh
Free, no account needed. Install ntfy app on Android/iOS.
Subscribe to your topic and get instant PC alerts on your phone.

Setup:
  1. Install ntfy app: https://ntfy.sh
  2. Subscribe to topic: omnisense-YOUR_NAME (change NTFY_TOPIC below)
  3. Alerts from OmniSense appear instantly on your phone

Or self-host: https://docs.ntfy.sh/install/
"""
import requests
import os

NTFY_TOPIC   = os.environ.get("NTFY_TOPIC", "omnisense-alerts")
NTFY_SERVER  = os.environ.get("NTFY_SERVER", "https://ntfy.sh")

PRIORITY_MAP = {
    "low":      1,
    "normal":   3,
    "high":     4,
    "urgent":   5,
}

EMOJI_MAP = {
    "security":    "🚨",
    "focus":       "🎯",
    "lock":        "🔒",
    "battery":     "⚡",
    "meeting":     "📅",
    "presence":    "👋",
    "report":      "📊",
    "posture":     "🧘",
    "network":     "🌐",
    "privacy":     "👁",
    "info":        "ℹ️",
}


def push(title: str, message: str, priority: str = "normal",
         category: str = "info", tags: list = None, click_url: str = None):
    """
    Send a push notification to your phone via ntfy.sh.

    Args:
        title:     Notification title
        message:   Notification body
        priority:  low | normal | high | urgent
        category:  security | focus | lock | battery | meeting | etc.
        tags:      List of emoji tags (e.g. ["warning", "computer"])
        click_url: URL to open when notification is tapped
    """
    try:
        emoji  = EMOJI_MAP.get(category, "📱")
        headers = {
            "Title":    f"{emoji} {title}",
            "Priority": str(PRIORITY_MAP.get(priority, 3)),
            "Tags":     ",".join(tags) if tags else category,
        }
        if click_url:
            headers["Click"] = click_url

        url = f"{NTFY_SERVER}/{NTFY_TOPIC}"
        r   = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=5)
        if r.status_code == 200:
            print(f"[ntfy] Pushed: {title}")
        else:
            print(f"[ntfy] Push failed: {r.status_code}")
    except Exception as e:
        print(f"[ntfy] Error: {e}")


# ── Convenience wrappers ───────────────────────────────────────────────────────

def push_security_alert(message: str):
    push("Security Alert", message, priority="urgent", category="security", tags=["warning", "rotating_light"])

def push_focus_violation(app: str):
    push("Focus Violation", f"Closed {app} — stay focused!", priority="high", category="focus", tags=["no_entry"])

def push_battery_low(percent: float):
    push("Battery Low", f"Battery at {percent}% — plug in!", priority="high", category="battery", tags=["battery"])

def push_meeting_prep(title: str, minutes: int):
    push("Meeting Soon", f"'{title}' starts in {minutes} minutes. DND enabled.", priority="high", category="meeting", tags=["calendar"])

def push_presence_away():
    push("You Left", "PC locked — phone left the network.", priority="normal", category="presence", tags=["lock"])

def push_presence_back():
    push("Welcome Back", "Your phone is back on the network!", priority="low", category="presence", tags=["wave"])

def push_weekly_report(path: str):
    push("Weekly Report Ready", "Your productivity report has been generated.", priority="normal", category="report",
         tags=["chart_increasing"], click_url="http://localhost:5000/api/report/html")

def push_posture_reminder():
    push("Break Time", "You've been active for a while. Take a 20-second break!", priority="low", category="posture", tags=["person_in_lotus_position"])

def push_network_alert(process: str, ip: str):
    push("Network Alert", f"Unknown process '{process}' connecting to {ip}", priority="high", category="network", tags=["globe_with_meridians"])

def push_privacy_alert(faces: int):
    push("Privacy Alert", f"{faces} faces detected — someone may be watching your screen!", priority="urgent", category="privacy", tags=["eyes"])

def push_custom(title: str, message: str):
    push(title, message, priority="normal", category="info")
