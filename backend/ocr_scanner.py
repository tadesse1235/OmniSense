import time
import mss
import easyocr
import os
import threading
from sentiment_analyzer import analyze_sentiment

reader = None
last_analyzed = ""

def init_reader():
    global reader
    if reader is None:
        print("Initializing EasyOCR Model (This may take a minute)....")
        reader = easyocr.Reader(['en'], gpu=False)

import re

def detect_security_threats(text):
    """
    Scans text for common phishing/scam patterns.
    """
    t = text.lower()
    
    # 1. Look for common malicious keywords
    danger_keywords = ['hack', 'claim', 'free nitro', 'free gift', 'login to', 'verify account', 'password', 'urgent', 'winner']
    found_keywords = [w for w in danger_keywords if w in t]
    
    # 2. Look for suspicious link patterns
    # Matches common URL shorteners and naked IPs which are often used in phishing
    link_patterns = [
        r'bit\.ly/\S+', 
        r'tinyurl\.com/\S+', 
        r't\.co/\S+',
        r'https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', # IP address links
    ]
    
    found_links = []
    for pattern in link_patterns:
        found_links.extend(re.findall(pattern, text))
    
    # Risk calculation: keyword + link is high risk
    is_malicious = (len(found_keywords) > 0 and len(found_links) > 0) or (len(found_links) > 1)
    
    if is_malicious:
        return f"SUSPICIOUS CONTENT: Found {', '.join(found_keywords)} context with links: {', '.join(found_links)}"
    
    return None

def generate_smart_replies(text):
    t = text.lower()
    if 'where' in t or 'location' in t:
        return ["I'm at home!", "Almost there", "Send me a pin"]
    if 'how are' in t or "what's up" in t:
        return ["I'm good, you?", "A bit busy right now", "Doing amazing!"]
    if 'call' in t or 'talk' in t:
        return ["Calling you now!", "Give me 5 mins", "Can't talk, text me!"]
    if 'time' in t or 'when' in t:
        return ["ASAP", "In an hour", "Not sure yet"]
    if '?' in t:
        return ["Yes!", "No, unfortunately", "Let me check..."]
    return None

def capture_and_scan():
    global last_analyzed
    img_path = os.path.abspath("temp_ocr.png")
    try:
        init_reader()
        with mss.mss() as sct:
            sct.shot(mon=1, output=img_path)
            
        results = reader.readtext(img_path, detail=0)
        seen_text = " ".join(results)
        
        # We need a robust cache check because the screen mostly stays the same.
        if len(seen_text) > 10 and abs(len(seen_text) - len(last_analyzed)) > 20: 
            sentiment = analyze_sentiment(seen_text)
            last_analyzed = seen_text
            
            smart_replies = generate_smart_replies(seen_text)
            security_threat = detect_security_threats(seen_text)
            is_negative = sentiment['label'] == 'negative' and sentiment['score'] <= -0.1
            
            if is_negative or smart_replies or security_threat:
                return {
                    'text': seen_text[:200] + "...", 
                    'sentiment': sentiment,
                    'is_negative': is_negative,
                    'smart_replies': smart_replies,
                    'security_threat': security_threat
                }
        return None
    except Exception as e:
        print(f"OCR Error: {e}")
        return None

def background_ocr_loop(socket_instance):
    print("Background OCR scanner thread started.")
    time.sleep(5) # Delay initial start slightly
    while True:
        try:
            alert = capture_and_scan()
            if alert:
                print(f"[OCR ENGINE] Found notable screen content!")
                socket_instance.emit('content_alert', {
                    'text': alert['text'],
                    'is_negative': alert['is_negative'],
                    'smart_replies': alert.get('smart_replies'),
                    'security_threat': alert.get('security_threat')
                })
        except Exception as e:
            pass
        time.sleep(8) # Heavy processing, run every 8 seconds
