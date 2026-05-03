"""
screen_privacy.py – Screen Privacy Guard
Detects a second face in webcam frame (someone looking over your shoulder).
Emits privacy alert and can trigger screen blur/lock.
"""
import time
import ctypes
import threading

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

_enabled = False
_lock    = threading.Lock()


def set_enabled(enabled: bool):
    global _enabled
    with _lock:
        _enabled = enabled
    print(f"[ScreenPrivacy] {'Enabled' if enabled else 'Disabled'}")


def is_enabled():
    return _enabled


def _count_faces() -> int:
    """Returns number of faces detected in webcam frame."""
    if not CV2_AVAILABLE:
        return 0
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return 0
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return 0
        gray    = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))
        return len(faces)
    except Exception as e:
        print(f"[ScreenPrivacy] Detection error: {e}")
        return 0


def screen_privacy_loop(socket_instance):
    """Background thread: checks for shoulder-surfers every 5 seconds."""
    print("[ScreenPrivacy] Thread started.")
    shoulder_surfer_count = 0

    while True:
        try:
            if _enabled:
                face_count = _count_faces()

                if face_count >= 2:
                    shoulder_surfer_count += 1
                    if shoulder_surfer_count >= 2:  # 2 consecutive detections = real alert
                        socket_instance.emit('privacy_alert', {
                            'faces':   face_count,
                            'message': f'Someone is looking at your screen! ({face_count} faces detected)',
                        })
                        # Optionally lock screen on persistent shoulder surfing
                        if shoulder_surfer_count >= 5:
                            ctypes.windll.user32.LockWorkStation()
                            shoulder_surfer_count = 0
                else:
                    shoulder_surfer_count = max(0, shoulder_surfer_count - 1)

        except Exception as e:
            print(f"[ScreenPrivacy] Error: {e}")
        time.sleep(5)
