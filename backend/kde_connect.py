"""
kde_connect.py – Phone bridge: KDE Connect REST API or ntfy.sh polling
Feeds real phone notifications into OmniSense Comm Hub.
"""
import time
import json
import requests

KDE_BASE   = "http://localhost:1716"
NTFY_TOPIC = "omnisense-phone"
NTFY_URL   = f"https://ntfy.sh/{NTFY_TOPIC}/json"

_enabled      = False
_mode         = "kde"   # "kde" | "ntfy"
_last_ntfy_id = None


def set_enabled(enabled: bool, mode: str = "kde"):
    global _enabled, _mode
    _enabled = enabled
    _mode    = mode
    print(f"[PhoneBridge] {'Enabled' if enabled else 'Disabled'} ({mode})")


def is_enabled():
    return _enabled


def _poll_kde(socket_instance):
    try:
        r = requests.get(f"{KDE_BASE}/devices", timeout=2)
        if r.status_code != 200:
            return
        devices = r.json()
        if not devices:
            return
        device_id = devices[0].get("id", "")
        r2 = requests.get(f"{KDE_BASE}/devices/{device_id}/notifications", timeout=2)
        if r2.status_code != 200:
            return
        for notif in r2.json():
            app   = notif.get("app", "Phone")
            title = notif.get("title", "")
            text  = notif.get("text", "")
            ntype = "call" if "call" in (app + title).lower() else "sms"
            socket_instance.emit("phone_notification", {
                "id":      notif.get("id", ""),
                "type":    ntype,
                "app":     app,
                "title":   title,
                "message": text,
                "source":  "kde_connect",
            })
    except Exception as e:
        print(f"[PhoneBridge] KDE poll error: {e}")


def _poll_ntfy(socket_instance):
    global _last_ntfy_id
    try:
        params = {"poll": "1"}
        if _last_ntfy_id:
            params["since"] = _last_ntfy_id
        r = requests.get(NTFY_URL, params=params, timeout=5)
        if r.status_code != 200:
            return
        for line in r.text.strip().split("\n"):
            if not line:
                continue
            try:
                msg           = json.loads(line)
                _last_ntfy_id = msg.get("id", _last_ntfy_id)
                socket_instance.emit("phone_notification", {
                    "id":      msg.get("id"),
                    "type":    "sms",
                    "app":     "ntfy",
                    "title":   msg.get("title", "Phone"),
                    "message": msg.get("message", ""),
                    "source":  "ntfy",
                })
            except Exception:
                pass
    except Exception as e:
        print(f"[PhoneBridge] ntfy poll error: {e}")


def phone_bridge_loop(socket_instance):
    print("[PhoneBridge] Thread started.")
    while True:
        try:
            if _enabled:
                if _mode == "kde":
                    _poll_kde(socket_instance)
                elif _mode == "ntfy":
                    _poll_ntfy(socket_instance)
        except Exception as e:
            print(f"[PhoneBridge] Loop error: {e}")
        time.sleep(5)
