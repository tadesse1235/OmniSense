"""
database.py  –  MongoDB Atlas persistence layer for OmniSense
Collections:
  app_usage       – time spent per app
  mood_log        – per-window sentiment history
  distraction_log – focus violations
  snippets        – text snippet expander
  meeting_notes   – whisper transcripts + summaries
  notifications   – batched notification queue
"""

from pymongo import MongoClient, DESCENDING
from datetime import datetime, date, timedelta
import os

# ── Connection ─────────────────────────────────────────────────────────────────
# Set your Atlas URI in the environment variable MONGO_URI
# e.g. mongodb+srv://user:pass@cluster.mongodb.net/omnisense?retryWrites=true&w=majority
MONGO_URI = os.environ.get(
    "MONGO_URI",
    "mongodb://localhost:27017/omnisense"   # fallback to local MongoDB
    # To use Atlas, set env var:
    # set MONGO_URI=mongodb+srv://USER:PASS@cluster0.XXXXX.mongodb.net/omnisense?retryWrites=true&w=majority
)

_client = None
_db = None

def get_db():
    global _client, _db
    if _db is None:
        try:
            _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            _client.admin.command("ping")          # verify connection
            _db = _client["omnisense"]
            _ensure_indexes()
            print("[DB] Connected to MongoDB Atlas ✅")
        except Exception as e:
            print(f"[DB] MongoDB connection failed: {e}")
            print("[DB] Falling back to in-memory mode.")
            _db = _InMemoryDB()
    return _db


def _ensure_indexes():
    db = _db
    db["app_usage"].create_index([("started_at", DESCENDING)])
    db["mood_log"].create_index([("timestamp", DESCENDING)])
    db["distraction_log"].create_index([("timestamp", DESCENDING)])
    db["snippets"].create_index([("trigger", 1)], unique=True)
    db["meeting_notes"].create_index([("timestamp", DESCENDING)])
    db["notifications"].create_index([("timestamp", DESCENDING)])


# ── In-memory fallback (if Atlas unreachable) ──────────────────────────────────
class _InMemoryCollection:
    def __init__(self):
        self._data = []

    def insert_one(self, doc):
        self._data.insert(0, doc)

    def find(self, query=None, sort=None, limit=0):
        results = list(self._data)
        if limit:
            results = results[:limit]
        return results

    def find_one(self, query):
        for d in self._data:
            if all(d.get(k) == v for k, v in query.items()):
                return d
        return None

    def delete_one(self, query):
        for i, d in enumerate(self._data):
            if all(d.get(k) == v for k, v in query.items()):
                self._data.pop(i)
                return

    def replace_one(self, query, doc, upsert=False):
        for i, d in enumerate(self._data):
            if all(d.get(k) == v for k, v in query.items()):
                self._data[i] = doc
                return
        if upsert:
            self._data.insert(0, doc)

    def count_documents(self, query=None):
        return len(self._data)

    def create_index(self, *args, **kwargs):
        pass


class _InMemoryDB:
    def __init__(self):
        self._cols = {}

    def __getitem__(self, name):
        if name not in self._cols:
            self._cols[name] = _InMemoryCollection()
        return self._cols[name]


# ── App Usage ──────────────────────────────────────────────────────────────────
_current_session = {"app": None, "title": None, "started": None, "sentiment": "neutral"}


def start_app_session(app_name, title, sentiment="neutral"):
    global _current_session
    end_app_session()
    _current_session = {
        "app": app_name,
        "title": title,
        "started": datetime.utcnow(),
        "sentiment": sentiment,
    }


def end_app_session():
    global _current_session
    if not _current_session["app"]:
        return
    duration = int((datetime.utcnow() - _current_session["started"]).total_seconds())
    if duration < 2:
        _current_session = {"app": None, "title": None, "started": None, "sentiment": "neutral"}
        return
    try:
        get_db()["app_usage"].insert_one({
            "app_name": _current_session["app"],
            "window_title": _current_session["title"],
            "started_at": _current_session["started"],
            "ended_at": datetime.utcnow(),
            "duration_seconds": duration,
            "sentiment_label": _current_session["sentiment"],
        })
    except Exception as e:
        print(f"[DB] end_app_session error: {e}")
    _current_session = {"app": None, "title": None, "started": None, "sentiment": "neutral"}


def get_usage_today():
    try:
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        pipeline = [
            {"$match": {"started_at": {"$gte": today_start}}},
            {"$group": {"_id": "$app_name", "total_seconds": {"$sum": "$duration_seconds"}}},
            {"$sort": {"total_seconds": -1}},
            {"$limit": 10},
        ]
        rows = list(get_db()["app_usage"].aggregate(pipeline))
        return [{"app": r["_id"], "seconds": r["total_seconds"]} for r in rows]
    except Exception as e:
        print(f"[DB] get_usage_today error: {e}")
        return []


def get_usage_week():
    try:
        week_start = datetime.utcnow() - timedelta(days=7)
        pipeline = [
            {"$match": {"started_at": {"$gte": week_start}}},
            {"$group": {
                "_id": {
                    "app": "$app_name",
                    "day": {"$dateToString": {"format": "%Y-%m-%d", "date": "$started_at"}}
                },
                "total_seconds": {"$sum": "$duration_seconds"}
            }},
            {"$sort": {"total_seconds": -1}},
        ]
        rows = list(get_db()["app_usage"].aggregate(pipeline))
        return [{"app": r["_id"]["app"], "day": r["_id"]["day"], "seconds": r["total_seconds"]} for r in rows]
    except Exception as e:
        print(f"[DB] get_usage_week error: {e}")
        return []


# ── Mood Tracking ──────────────────────────────────────────────────────────────
def log_mood(label, score, source="window"):
    try:
        get_db()["mood_log"].insert_one({
            "timestamp": datetime.utcnow(),
            "sentiment_label": label,
            "sentiment_score": score,
            "source": source,
        })
    except Exception as e:
        print(f"[DB] log_mood error: {e}")


def get_mood_today():
    try:
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        pipeline = [
            {"$match": {"timestamp": {"$gte": today_start}}},
            {"$group": {"_id": "$sentiment_label", "count": {"$sum": 1}}},
        ]
        rows = list(get_db()["mood_log"].aggregate(pipeline))
        return {r["_id"]: r["count"] for r in rows}
    except Exception as e:
        print(f"[DB] get_mood_today error: {e}")
        return {}


def get_mood_history(days=7):
    try:
        since = datetime.utcnow() - timedelta(days=days)
        pipeline = [
            {"$match": {"timestamp": {"$gte": since}}},
            {"$group": {
                "_id": {
                    "day": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}},
                    "label": "$sentiment_label"
                },
                "count": {"$sum": 1}
            }},
            {"$sort": {"_id.day": 1}},
        ]
        rows = list(get_db()["mood_log"].aggregate(pipeline))
        return [{"day": r["_id"]["day"], "label": r["_id"]["label"], "count": r["count"]} for r in rows]
    except Exception as e:
        print(f"[DB] get_mood_history error: {e}")
        return []


# ── Distraction Tracking ───────────────────────────────────────────────────────
def log_distraction(app_name, title):
    try:
        get_db()["distraction_log"].insert_one({
            "timestamp": datetime.utcnow(),
            "app_name": app_name,
            "window_title": title,
        })
    except Exception as e:
        print(f"[DB] log_distraction error: {e}")


def get_distraction_streak():
    try:
        pipeline = [
            {"$group": {
                "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}}
            }},
            {"$sort": {"_id": -1}},
        ]
        distraction_days = {r["_id"] for r in get_db()["distraction_log"].aggregate(pipeline)}
        streak = 0
        check = date.today()
        for _ in range(31):
            if check.isoformat() not in distraction_days:
                streak += 1
                check -= timedelta(days=1)
            else:
                break
        return streak
    except Exception as e:
        print(f"[DB] get_distraction_streak error: {e}")
        return 0


def get_distraction_count_today():
    try:
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        return get_db()["distraction_log"].count_documents({"timestamp": {"$gte": today_start}})
    except Exception as e:
        print(f"[DB] get_distraction_count_today error: {e}")
        return 0


# ── Snippets ───────────────────────────────────────────────────────────────────
def add_snippet(trigger, expansion):
    try:
        get_db()["snippets"].replace_one(
            {"trigger": trigger},
            {"trigger": trigger, "expansion": expansion, "created_at": datetime.utcnow()},
            upsert=True,
        )
    except Exception as e:
        print(f"[DB] add_snippet error: {e}")


def delete_snippet(trigger):
    try:
        get_db()["snippets"].delete_one({"trigger": trigger})
    except Exception as e:
        print(f"[DB] delete_snippet error: {e}")


def get_all_snippets():
    try:
        rows = list(get_db()["snippets"].find({}, {"_id": 0, "trigger": 1, "expansion": 1}))
        return rows
    except Exception as e:
        print(f"[DB] get_all_snippets error: {e}")
        return []


def find_snippet(trigger):
    try:
        row = get_db()["snippets"].find_one({"trigger": trigger})
        return row["expansion"] if row else None
    except Exception as e:
        print(f"[DB] find_snippet error: {e}")
        return None


# ── Meeting Notes ──────────────────────────────────────────────────────────────
def save_meeting_note(app_name, transcript, summary):
    try:
        get_db()["meeting_notes"].insert_one({
            "timestamp": datetime.utcnow(),
            "app_name": app_name,
            "transcript": transcript,
            "summary": summary,
        })
    except Exception as e:
        print(f"[DB] save_meeting_note error: {e}")


def get_recent_meeting_notes(limit=5):
    try:
        rows = list(
            get_db()["meeting_notes"]
            .find({}, {"_id": 0})
            .sort("timestamp", DESCENDING)
            .limit(limit)
        )
        # Convert datetime to string for JSON
        for r in rows:
            if isinstance(r.get("timestamp"), datetime):
                r["timestamp"] = r["timestamp"].isoformat()
        return rows
    except Exception as e:
        print(f"[DB] get_recent_meeting_notes error: {e}")
        return []


# ── Notification Queue (batching) ──────────────────────────────────────────────
def queue_notification(title, message, priority="normal"):
    """priority: 'normal' | 'high' (high = security threats, bypass batching)"""
    try:
        get_db()["notifications"].insert_one({
            "timestamp": datetime.utcnow(),
            "title": title,
            "message": message,
            "priority": priority,
            "delivered": False,
        })
    except Exception as e:
        print(f"[DB] queue_notification error: {e}")


def get_pending_notifications():
    try:
        rows = list(
            get_db()["notifications"]
            .find({"delivered": False}, {"_id": 0})
            .sort("timestamp", DESCENDING)
            .limit(20)
        )
        for r in rows:
            if isinstance(r.get("timestamp"), datetime):
                r["timestamp"] = r["timestamp"].isoformat()
        return rows
    except Exception as e:
        print(f"[DB] get_pending_notifications error: {e}")
        return []


def mark_notifications_delivered():
    try:
        get_db()["notifications"].update_many(
            {"delivered": False},
            {"$set": {"delivered": True}}
        )
    except Exception as e:
        print(f"[DB] mark_notifications_delivered error: {e}")
