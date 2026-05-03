"""
keystroke_monitor.py – Keystroke anomaly detection
Tracks typing speed (WPM) over a rolling window.
If WPM deviates drastically from baseline → emits anomaly alert.
"""
import time
import threading
import collections

try:
    from pynput import keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("[Keystroke] pynput not installed. Run: pip install pynput")

_enabled        = False
_timestamps     = collections.deque(maxlen=200)   # last 200 keystrokes
_baseline_wpm   = None
_lock           = threading.Lock()
WINDOW_SECONDS  = 30    # measure WPM over last 30 seconds
ANOMALY_FACTOR  = 2.5   # flag if WPM > 2.5x or < 0.3x baseline


def set_enabled(enabled: bool):
    global _enabled
    _enabled = enabled
    print(f"[Keystroke] {'Enabled' if enabled else 'Disabled'}")


def _on_press(key):
    if _enabled:
        with _lock:
            _timestamps.append(time.time())


def _current_wpm() -> float:
    now    = time.time()
    cutoff = now - WINDOW_SECONDS
    with _lock:
        recent = [t for t in _timestamps if t >= cutoff]
    if len(recent) < 5:
        return 0.0
    # WPM ≈ keystrokes / 5 / minutes
    elapsed = max(recent[-1] - recent[0], 1)
    return (len(recent) / 5) / (elapsed / 60)


def keystroke_monitor_loop(socket_instance):
    global _baseline_wpm
    print("[Keystroke] Thread started.")

    if not PYNPUT_AVAILABLE:
        print("[Keystroke] pynput missing — thread idle.")
        while True:
            time.sleep(10)

    # Start pynput listener in non-blocking mode
    listener = keyboard.Listener(on_press=_on_press)
    listener.start()

    samples = []
    while True:
        try:
            if _enabled:
                wpm = _current_wpm()
                if wpm > 0:
                    samples.append(wpm)
                    # Build baseline from first 10 samples
                    if _baseline_wpm is None and len(samples) >= 10:
                        _baseline_wpm = sum(samples) / len(samples)
                        print(f"[Keystroke] Baseline WPM: {_baseline_wpm:.1f}")

                    if _baseline_wpm and _baseline_wpm > 0:
                        ratio = wpm / _baseline_wpm
                        if ratio > ANOMALY_FACTOR or (ratio < (1 / ANOMALY_FACTOR) and wpm > 5):
                            socket_instance.emit("keystroke_anomaly", {
                                "current_wpm":  round(wpm, 1),
                                "baseline_wpm": round(_baseline_wpm, 1),
                                "ratio":        round(ratio, 2),
                                "message":      f"Unusual typing pattern detected! WPM: {wpm:.0f} (baseline: {_baseline_wpm:.0f})",
                            })
        except Exception as e:
            print(f"[Keystroke] Error: {e}")
        time.sleep(10)
