"""
goal_tracker.py – Daily Goal Tracking
Users set goals like "2 hours coding" or "no YouTube before 5pm".
Progress tracked in real-time from MongoDB usage data.
"""
from datetime import datetime, timedelta


def set_goal(db, goal_type: str, target_app: str, target_minutes: int, label: str):
    """Save a daily goal to MongoDB."""
    db['goals'].replace_one(
        {'goal_type': goal_type, 'target_app': target_app},
        {
            'goal_type':      goal_type,       # 'min_time' | 'max_time' | 'avoid_before'
            'target_app':     target_app,
            'target_minutes': target_minutes,
            'label':          label,
            'created_at':     datetime.utcnow(),
            'active':         True,
        },
        upsert=True
    )


def delete_goal(db, goal_id: str):
    from bson import ObjectId
    try:
        db['goals'].delete_one({'_id': ObjectId(goal_id)})
    except Exception:
        db['goals'].delete_one({'label': goal_id})


def get_all_goals(db) -> list:
    try:
        goals = list(db['goals'].find({'active': True}, {'_id': 1, 'goal_type': 1,
                                       'target_app': 1, 'target_minutes': 1, 'label': 1}))
        for g in goals:
            g['id'] = str(g.pop('_id'))
        return goals
    except Exception:
        return []


def evaluate_goals(db, usage_today: list) -> list:
    """
    Evaluate each goal against today's usage.
    Returns list of goal progress dicts.
    """
    goals   = get_all_goals(db)
    results = []
    now     = datetime.utcnow()

    for goal in goals:
        gtype   = goal.get('goal_type', 'min_time')
        app     = goal.get('target_app', '').lower()
        target  = goal.get('target_minutes', 60)
        label   = goal.get('label', app)

        # Find actual usage for this app today
        actual_seconds = sum(
            u['seconds'] for u in usage_today
            if app in u['app'].lower()
        )
        actual_minutes = actual_seconds // 60

        if gtype == 'min_time':
            # Goal: spend AT LEAST X minutes on app
            progress = min(int((actual_minutes / max(target, 1)) * 100), 100)
            completed = actual_minutes >= target
            status_msg = f"{actual_minutes}/{target} min"
        elif gtype == 'max_time':
            # Goal: spend NO MORE than X minutes on app
            progress = min(int((actual_minutes / max(target, 1)) * 100), 100)
            completed = actual_minutes <= target
            status_msg = f"{actual_minutes}/{target} min used"
        elif gtype == 'avoid_before':
            # Goal: don't use app before target_minutes (treated as hour, e.g. 17 = 5pm)
            hour_limit = target
            completed  = actual_minutes == 0 or now.hour < hour_limit
            progress   = 100 if completed else 0
            status_msg = f"Avoided until {hour_limit}:00" if completed else f"Used before {hour_limit}:00!"
        else:
            progress, completed, status_msg = 0, False, "Unknown goal type"

        results.append({
            'id':         goal.get('id', ''),
            'label':      label,
            'goal_type':  gtype,
            'target_app': app,
            'target':     target,
            'actual':     actual_minutes,
            'progress':   progress,
            'completed':  completed,
            'status_msg': status_msg,
        })

    return results


def goal_monitor_loop(socket_instance, db, get_usage_fn):
    """Background thread: evaluates goals every 60 seconds."""
    import time
    print("[Goals] Goal tracker started.")
    while True:
        try:
            usage   = get_usage_fn()
            results = evaluate_goals(db, usage)
            if results:
                socket_instance.emit('goals_update', results)
        except Exception as e:
            print(f"[Goals] Error: {e}")
        time.sleep(60)
