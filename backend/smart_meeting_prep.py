"""
smart_meeting_prep.py – Auto Meeting Preparation
5 minutes before a calendar event:
  - Enables DND
  - Closes distracting apps
  - Starts transcription
  - Emits prep notification
"""
import time
import subprocess
import psutil
from datetime import datetime, timedelta

DISTRACTION_APPS = ['youtube', 'netflix', 'spotify', 'steam', 'discord', 'reddit', 'tiktok']
MEETING_APPS     = ['zoom', 'teams', 'meet', 'webex', 'skype', 'whereby']


def _kill_distraction_apps():
    """Kill known distraction apps before a meeting."""
    killed = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            name = proc.info['name'].lower().replace('.exe', '')
            if any(d in name for d in DISTRACTION_APPS):
                proc.terminate()
                killed.append(name)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return killed


def _parse_time(time_str: str) -> datetime:
    """Parse '10:00 AM' style time to today's datetime."""
    try:
        today = datetime.now().date()
        t     = datetime.strptime(time_str.strip(), '%I:%M %p')
        return datetime.combine(today, t.time())
    except Exception:
        return None


def meeting_prep_loop(socket_instance, get_calendar_fn, set_dnd_fn, set_transcribing_fn):
    """Background thread: checks calendar every minute for upcoming meetings."""
    print("[MeetingPrep] Auto-prep scheduler started.")
    notified_events = set()

    while True:
        try:
            events = get_calendar_fn()
            now    = datetime.now()

            for event in events:
                event_time = _parse_time(event.get('time', ''))
                if not event_time:
                    continue

                minutes_until = (event_time - now).total_seconds() / 60
                event_key     = f"{event.get('title')}_{event.get('time')}"

                # 5-minute warning
                if 4 <= minutes_until <= 6 and event_key not in notified_events:
                    notified_events.add(event_key)
                    title = event.get('title', 'Meeting')
                    print(f"[MeetingPrep] Preparing for: {title}")

                    # Kill distractions
                    killed = _kill_distraction_apps()

                    # Enable DND
                    set_dnd_fn(True)

                    # Start transcription if it's a meeting app
                    set_transcribing_fn(True)

                    socket_instance.emit('meeting_prep', {
                        'title':        title,
                        'time':         event.get('time'),
                        'minutes_until': int(minutes_until),
                        'killed_apps':  killed,
                        'message':      f"Preparing for '{title}' in ~5 minutes. DND enabled, distractions closed.",
                    })

                # Clean up old notifications (events more than 2 hours past)
                if minutes_until < -120:
                    notified_events.discard(event_key)

        except Exception as e:
            print(f"[MeetingPrep] Error: {e}")
        time.sleep(60)
