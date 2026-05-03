"""
face_lock.py – Webcam face detection auto-lock
If no face detected for LOCK_TIMEOUT seconds → locks the PC.
"""
import time
import ctypes
import threading

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[FaceLock] opencv-python not installed. Run: pip install opencv-python")

LOCK_TIMEOUT   = 60   # seconds without face before locking
CHECK_INTERVAL = 3    # seconds between checks

_enabled        = False
_last_face_seen = time.time()
_lock           = threading.Lock()


def set_enabled(enabled: bool):
    global _enabled, _last_face_seen
    with _lock:
        _enabled        = enabled
        _last_face_seen = time.time()
    print(f"[FaceLock] {'Enabled' if enabled else 'Disabled'}")


def is_enabled():
    return _enabled


def _detect_face() -> bool:
    if not CV2_AVAILABLE:
        return True
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return True
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return True
        gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
        return len(faces) > 0
    except Exception as e:
        print(f"[FaceLock] Detection error: {e}")
        return True


def face_lock_loop(socket_instance):
    global _last_face_seen
    print("[FaceLock] Thread started.")
    while True:
        try:
            if _enabled:
                face_present = _detect_face()
                now          = time.time()
                if face_present:
                    with _lock:
                        _last_face_seen = now
                else:
                    elapsed   = now - _last_face_seen
                    remaining = max(0, LOCK_TIMEOUT - int(elapsed))
                    if elapsed >= LOCK_TIMEOUT:
                        print("[FaceLock] No face — locking PC!")
                        socket_instance.emit("face_lock_triggered", {
                            "message": "No face detected. PC locked for security."
                        })
                        ctypes.windll.user32.LockWorkStation()
                        with _lock:
                            _last_face_seen = time.time()
                    else:
                        socket_instance.emit("face_lock_warning", {
                            "remaining": remaining,
                            "message":   f"No face detected. Locking in {remaining}s…"
                        })
        except Exception as e:
            print(f"[FaceLock] Error: {e}")
        time.sleep(CHECK_INTERVAL)
