"""
notification_batcher.py – Smart notification batching
Queues normal alerts and delivers a digest every 15 minutes.
Security/high-priority alerts bypass the queue immediately.
"""
import time
from database import queue_notification, get_pending_notifications, mark_notifications_delivered

BATCH_INTERVAL = 15 * 60   # 15 minutes in seconds


def add_notification(title: str, message: str, priority: str = "normal"):
    """
    priority='high'   → emitted immediately by server.py
    priority='normal' → queued for batch delivery
    """
    queue_notification(title, message, priority)


def notification_batcher_loop(socket_instance):
    print("[Batcher] Notification batcher thread started.")
    while True:
        try:
            time.sleep(BATCH_INTERVAL)
            pending = [n for n in get_pending_notifications() if n.get("priority") != "high"]
            if pending:
                mark_notifications_delivered()
                socket_instance.emit("notification_digest", {
                    "count":         len(pending),
                    "notifications": pending,
                    "message":       f"You have {len(pending)} notification(s) from the last 15 minutes.",
                })
                print(f"[Batcher] Delivered digest of {len(pending)} notifications.")
        except Exception as e:
            print(f"[Batcher] Error: {e}")
