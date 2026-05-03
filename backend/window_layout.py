"""
window_layout.py – Save & restore named window layout snapshots
Uses win32gui to capture/restore window positions and sizes.
Layouts stored in MongoDB Atlas via database.py
"""
import json

try:
    import win32gui
    import win32con
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    print("[WindowLayout] pywin32 not available.")


def _enum_windows():
    windows = []
    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title and len(title) > 1:
                try:
                    rect = win32gui.GetWindowRect(hwnd)
                    windows.append({"hwnd": hwnd, "title": title, "rect": list(rect)})
                except Exception:
                    pass
    win32gui.EnumWindows(callback, None)
    return windows


def capture_layout(name: str) -> dict:
    if not WIN32_AVAILABLE:
        return {"error": "win32gui not available"}
    windows = _enum_windows()
    try:
        from database import get_db
        from datetime import datetime
        get_db()["window_layouts"].replace_one(
            {"name": name},
            {"name": name, "windows": windows, "count": len(windows), "saved_at": datetime.utcnow()},
            upsert=True,
        )
    except Exception as e:
        print(f"[WindowLayout] DB save error: {e}")
    print(f"[WindowLayout] Saved '{name}' ({len(windows)} windows)")
    return {"success": True, "name": name, "count": len(windows)}


def restore_layout(name: str) -> dict:
    if not WIN32_AVAILABLE:
        return {"error": "win32gui not available"}
    try:
        from database import get_db
        doc = get_db()["window_layouts"].find_one({"name": name})
        if not doc:
            return {"error": f"Layout '{name}' not found"}
        restored = 0
        for win in doc.get("windows", []):
            try:
                hwnd = win["hwnd"]
                l, t, r, b = win["rect"]
                if win32gui.IsWindow(hwnd):
                    win32gui.MoveWindow(hwnd, l, t, r - l, b - t, True)
                    restored += 1
            except Exception:
                pass
        return {"success": True, "name": name, "restored": restored}
    except Exception as e:
        return {"error": str(e)}


def get_all_layouts() -> list:
    try:
        from database import get_db
        rows = list(get_db()["window_layouts"].find({}, {"_id": 0, "name": 1, "count": 1}))
        return rows
    except Exception as e:
        print(f"[WindowLayout] get_all_layouts error: {e}")
        return []


def delete_layout(name: str) -> dict:
    try:
        from database import get_db
        get_db()["window_layouts"].delete_one({"name": name})
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}
