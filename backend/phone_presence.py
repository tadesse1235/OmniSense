"""
phone_presence.py – Phone Presence Detection
Pings your phone's IP on the local network every 30 seconds.
  - Phone disappears → you've left → auto-lock PC + notify
  - Phone reappears  → you're back → welcome notification
No app needed on the phone. Works via ARP/ping.
"""
import time
import subprocess
import threading
import ctypes
from datetime import datetime

# ── Config ─────────────────────────────────────────────────────────────────────
# Set your phone's local IP here, or set env var PHONE_IP
import os
PHONE_IP = os.environ.get("PHONE_IP", "")   # e.g. "192.168.1.105"

CHECK_INTERVAL   = 30    # seconds between pings
MISS_THRESHOLD   = 3     # consecutive misses before "away" declared
AUTO_LOCK        = True  # lock PC when phone disappears

_enabled         = False
_phone_present   = None  # None = unknown, True = present, False = away
_miss_count      = 0
_lock            = threading.Lock()


def set_enabled(enabled: bool, phone_ip: str = ""):
    global _enabled, _phone_present, _miss_count
    with _lock:
        _enabled       = enabled
        _phone_present = None
        _miss_count    = 0
        if phone_ip:
            global PHONE_IP
            PHONE_IP = phone_ip
    print(f"[Presence] {'Enabled' if enabled else 'Disabled'} (Phone IP: {PHONE_IP or 'not set'})")


def is_enabled():
    return _enabled


def _ping(ip: str) -> bool:
    """Returns True if the IP responds to ping."""
    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "1000", ip],
            capture_output=True, timeout=3
        )
        return result.returncode == 0
    except Exception:
        return False


def _arp_check(ip: str) -> bool:
    """Check ARP table for the IP (faster than ping, works even if ping is blocked)."""
    try:
        result = subprocess.run(["arp", "-a", ip], capture_output=True, text=True, timeout=3)
        return ip in result.stdout and "dynamic" in result.stdout.lower()
    except Exception:
        return False


def _is_phone_present(ip: str) -> bool:
    """Try ping first, fall back to ARP."""
    if not ip:
        return True  # no IP configured, assume present
    return _ping(ip) or _arp_check(ip)


def phone_presence_loop(socket_instance):
    """Background thread: monitors phone presence."""
    global _phone_present, _miss_count

    print("[Presence] Phone presence detector started.")
    if not PHONE_IP:
        print("[Presence] No PHONE_IP set. Set env var PHONE_IP=192.168.x.x")
        print("[Presence] Thread idle until IP is configured.")

    while True:
        try:
            if _enabled and PHONE_IP:
                present = _is_phone_present(PHONE_IP)

                if present:
                    _miss_count = 0
                    if _phone_present is False:
                        # Phone came back → user returned
                        _phone_present = True
                        print(f"[Presence] Phone detected — user returned!")
                        socket_instance.emit("presence_update", {
                            "present": True,
                            "message": "Welcome back! Your phone is detected on the network.",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                        # Notify via Telegram
                        try:
                            from telegram_bot import send_message
                            send_message("👋 Welcome back! OmniSense detected your phone.")
                        except Exception:
                            pass
                    elif _phone_present is None:
                        _phone_present = True
                        socket_instance.emit("presence_update", {"present": True, "message": "Phone detected on network."})
                else:
                    _miss_count += 1
                    if _miss_count >= MISS_THRESHOLD and _phone_present is not False:
                        # Phone gone → user left
                        _phone_present = False
                        print(f"[Presence] Phone not detected — user away!")
                        socket_instance.emit("presence_update", {
                            "present": False,
                            "message": "Your phone left the network. Locking PC...",
                            "timestamp": datetime.utcnow().isoformat()
                        })
                        if AUTO_LOCK:
                            ctypes.windll.user32.LockWorkStation()
                        # Notify via Telegram
                        try:
                            from telegram_bot import send_message
                            send_message("🔒 You left — PC locked automatically.")
                        except Exception:
                            pass
                    elif _miss_count < MISS_THRESHOLD:
                        # Warn but don't lock yet
                        socket_instance.emit("presence_warning", {
                            "misses": _miss_count,
                            "threshold": MISS_THRESHOLD,
                            "message": f"Phone not responding ({_miss_count}/{MISS_THRESHOLD})..."
                        })

        except Exception as e:
            print(f"[Presence] Error: {e}")
        time.sleep(CHECK_INTERVAL)
