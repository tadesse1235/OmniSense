"""
location_tracker.py – Environment & Location Detector
Detects WHERE you are based on:
  1. WiFi network name (SSID) → "Home", "Office", "Coffee Shop"
  2. IP geolocation (city/country) for travel detection
  3. Logs every location change to MongoDB as a "journey"
  4. Builds a daily journey timeline: "9am Home → 11am Coffee Shop → 2pm Office"
"""
import time
import subprocess
import threading
import requests
from datetime import datetime

_current_location = None
_journey_log = []
_lock = threading.Lock()

# Map SSIDs to friendly names — user can customize these
SSID_MAP = {
    # Add your own: 'YourWiFiName': 'Home'
}

KNOWN_PLACE_KEYWORDS = {
    'home':         ['home', 'house', 'flat', 'apartment', 'residence'],
    'office':       ['office', 'work', 'corp', 'company', 'hq', 'ltd', 'inc'],
    'cafe':         ['cafe', 'coffee', 'starbucks', 'costa', 'nero', 'pret'],
    'library':      ['library', 'lib', 'study'],
    'gym':          ['gym', 'fitness', 'sport', 'crossfit'],
    'hotel':        ['hotel', 'inn', 'lodge', 'marriott', 'hilton', 'hyatt'],
    'airport':      ['airport', 'terminal', 'lounge', 'gate'],
    'university':   ['university', 'college', 'campus', 'student', 'uni'],
    'restaurant':   ['restaurant', 'diner', 'bistro', 'grill', 'kitchen'],
    'hospital':     ['hospital', 'clinic', 'medical', 'health', 'nhs'],
}


def _get_wifi_ssid() -> str:
    """Get current WiFi SSID on Windows."""
    try:
        result = subprocess.run(
            ['netsh', 'wlan', 'show', 'interfaces'],
            capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.split('\n'):
            if 'SSID' in line and 'BSSID' not in line:
                parts = line.split(':', 1)
                if len(parts) == 2:
                    return parts[1].strip()
    except Exception:
        pass
    return None


def _get_ip_location() -> dict:
    """Get city/country from IP geolocation (free, no API key needed)."""
    try:
        r = requests.get('http://ip-api.com/json/', timeout=5)
        if r.status_code == 200:
            data = r.json()
            return {
                'city':        data.get('city', 'Unknown'),
                'region':      data.get('regionName', ''),
                'country':     data.get('country', ''),
                'country_code':data.get('countryCode', ''),
                'lat':         data.get('lat', 0),
                'lon':         data.get('lon', 0),
                'isp':         data.get('isp', ''),
                'ip':          data.get('query', ''),
                'timezone':    data.get('timezone', ''),
            }
    except Exception:
        pass
    return {'city': 'Unknown', 'country': 'Unknown', 'lat': 0, 'lon': 0}


def _classify_place(ssid: str) -> str:
    """Classify place type from SSID name."""
    if not ssid:
        return 'unknown'
    # Check user-defined map first
    if ssid in SSID_MAP:
        return SSID_MAP[ssid]
    ssid_lower = ssid.lower()
    for place_type, keywords in KNOWN_PLACE_KEYWORDS.items():
        if any(kw in ssid_lower for kw in keywords):
            return place_type
    return 'unknown'


def _get_environment_context(ssid: str, ip_data: dict) -> dict:
    """Build full environment context."""
    place_type = _classify_place(ssid)
    city       = ip_data.get('city', 'Unknown')
    country    = ip_data.get('country', 'Unknown')

    # Friendly display name
    if ssid and ssid in SSID_MAP:
        display_name = SSID_MAP[ssid]
    elif ssid:
        display_name = ssid
    else:
        display_name = city

    # Environment emoji
    emojis = {
        'home': '🏠', 'office': '🏢', 'cafe': '☕', 'library': '📚',
        'gym': '💪', 'hotel': '🏨', 'airport': '✈️', 'university': '🎓',
        'restaurant': '🍽️', 'hospital': '🏥', 'unknown': '📍'
    }

    return {
        'ssid':         ssid,
        'place_type':   place_type,
        'display_name': display_name,
        'emoji':        emojis.get(place_type, '📍'),
        'city':         city,
        'region':       ip_data.get('region', ''),
        'country':      country,
        'country_code': ip_data.get('country_code', ''),
        'lat':          ip_data.get('lat', 0),
        'lon':          ip_data.get('lon', 0),
        'timezone':     ip_data.get('timezone', ''),
        'ip':           ip_data.get('ip', ''),
        'timestamp':    datetime.utcnow().isoformat(),
    }


def _log_journey_entry(location: dict, db=None):
    """Save location change to MongoDB journey log."""
    global _journey_log
    entry = {**location, 'logged_at': datetime.utcnow()}
    with _lock:
        _journey_log.insert(0, entry)
        if len(_journey_log) > 100:
            _journey_log.pop()
    if db:
        try:
            db['journey_log'].insert_one(entry)
        except Exception as e:
            print(f"[Location] DB log error: {e}")


def get_today_journey(db=None) -> list:
    """Get today's journey timeline from MongoDB."""
    if db is not None:
        try:
            from datetime import date
            today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            rows = list(
                db['journey_log']
                .find({'logged_at': {'$gte': today_start}}, {'_id': 0})
                .sort('logged_at', 1)
            )
            for r in rows:
                if isinstance(r.get('logged_at'), datetime):
                    r['logged_at'] = r['logged_at'].isoformat()
            return rows
        except Exception as e:
            print(f"[Location] get_today_journey error: {e}")
    with _lock:
        return list(_journey_log)


def get_current_location() -> dict:
    return _current_location or {}


def location_tracker_loop(socket_instance, db=None):
    """Background thread: checks location every 2 minutes."""
    global _current_location
    print("[Location] Environment tracker started.")
    last_ssid = None
    last_city = None
    # Get IP location once at start (rate limited)
    ip_data = _get_ip_location()

    while True:
        try:
            ssid = _get_wifi_ssid()
            # Refresh IP location every 30 minutes or on SSID change
            if ssid != last_ssid:
                ip_data = _get_ip_location()

            location = _get_environment_context(ssid, ip_data)
            city = location.get('city')

            # Emit on any change
            if ssid != last_ssid or city != last_city:
                print(f"[Location] Changed: {location['emoji']} {location['display_name']} ({city}, {location['country']})")
                _current_location = location
                _log_journey_entry(location, db)
                socket_instance.emit('location_update', location)
                socket_instance.emit('journey_update', get_today_journey(db))

                # Travel alert if country changed
                if last_city and city != last_city:
                    socket_instance.emit('travel_alert', {
                        'message': f"You've moved to {city}, {location['country']} {location['emoji']}",
                        'location': location
                    })

                last_ssid = ssid
                last_city = city

        except Exception as e:
            print(f"[Location] Error: {e}")
        time.sleep(120)  # check every 2 minutes
