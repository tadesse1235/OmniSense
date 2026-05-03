"""
deep_work_score.py – Daily Deep Work Score (0-100)
Calculates score based on: focus sessions, distractions, productive app time vs entertainment.
"""
from datetime import datetime, timedelta

PRODUCTIVE_APPS = [
    'code', 'vscode', 'pycharm', 'intellij', 'sublime', 'vim', 'notepad',
    'word', 'excel', 'powerpoint', 'notion', 'obsidian', 'figma', 'photoshop',
    'terminal', 'cmd', 'powershell', 'python', 'node', 'postman', 'chrome devtools'
]
ENTERTAINMENT_APPS = [
    'youtube', 'netflix', 'spotify', 'tiktok', 'instagram', 'twitter',
    'facebook', 'reddit', 'twitch', 'discord', 'steam', 'epic games'
]


def calculate_deep_work_score(usage_today: list, distraction_count: int, focus_sessions: int) -> dict:
    """
    Returns score dict with breakdown.
    usage_today: [{'app': str, 'seconds': int}]
    """
    total_seconds = sum(u['seconds'] for u in usage_today) or 1

    productive_seconds = sum(
        u['seconds'] for u in usage_today
        if any(p in u['app'].lower() for p in PRODUCTIVE_APPS)
    )
    entertainment_seconds = sum(
        u['seconds'] for u in usage_today
        if any(e in u['app'].lower() for e in ENTERTAINMENT_APPS)
    )

    # Score components (each out of 100, weighted)
    productivity_ratio = min(productive_seconds / total_seconds, 1.0)
    entertainment_penalty = min(entertainment_seconds / total_seconds, 1.0)
    distraction_penalty = min(distraction_count * 5, 40)  # each violation = -5 pts, max -40
    focus_bonus = min(focus_sessions * 10, 30)             # each session = +10 pts, max +30

    raw_score = (
        (productivity_ratio * 50) +          # up to 50 pts for productive time
        focus_bonus +                         # up to 30 pts for focus sessions
        20 -                                  # base 20 pts
        (entertainment_penalty * 20) -        # up to -20 for entertainment
        distraction_penalty                   # up to -40 for violations
    )

    score = max(0, min(100, int(raw_score)))

    if score >= 80:
        grade, message = 'A', 'Outstanding focus day! 🔥'
    elif score >= 60:
        grade, message = 'B', 'Solid productive day 💪'
    elif score >= 40:
        grade, message = 'C', 'Average day — room to improve 📈'
    elif score >= 20:
        grade, message = 'D', 'Lots of distractions today 😬'
    else:
        grade, message = 'F', 'Very distracted day — reset tomorrow 🔄'

    return {
        'score': score,
        'grade': grade,
        'message': message,
        'productive_minutes': int(productive_seconds / 60),
        'entertainment_minutes': int(entertainment_seconds / 60),
        'distraction_count': distraction_count,
        'focus_sessions': focus_sessions,
        'breakdown': {
            'productivity_pts': int(productivity_ratio * 50),
            'focus_pts': focus_bonus,
            'entertainment_penalty': int(entertainment_penalty * 20),
            'distraction_penalty': distraction_penalty,
        }
    }


def get_weekly_scores(db) -> list:
    """Pull last 7 days of data and compute daily scores."""
    scores = []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        day_str = day.strftime('%Y-%m-%d')
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)

        try:
            pipeline = [
                {"$match": {"started_at": {"$gte": day_start, "$lt": day_end}}},
                {"$group": {"_id": "$app_name", "total_seconds": {"$sum": "$duration_seconds"}}},
            ]
            usage = [{"app": r["_id"], "seconds": r["total_seconds"]}
                     for r in db["app_usage"].aggregate(pipeline)]

            distractions = db["distraction_log"].count_documents({
                "timestamp": {"$gte": day_start, "$lt": day_end}
            })

            focus_sessions = db["focus_sessions"].count_documents({
                "completed_at": {"$gte": day_start, "$lt": day_end}
            }) if "focus_sessions" in db.list_collection_names() else 0

            result = calculate_deep_work_score(usage, distractions, focus_sessions)
            result['day'] = day_str
            scores.append(result)
        except Exception as e:
            scores.append({'day': day_str, 'score': 0, 'grade': '?', 'message': str(e)})

    return scores
