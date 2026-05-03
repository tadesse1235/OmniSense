"""
weekly_report.py – Weekly Productivity Report Generator
Generates an HTML report from MongoDB data every Sunday.
Can also be triggered manually via API.
"""
import time
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime, timedelta


def generate_html_report(db) -> str:
    """Generate full HTML productivity report from MongoDB data."""
    from deep_work_score import get_weekly_scores, calculate_deep_work_score
    from database import get_usage_week, get_mood_history, get_distraction_streak, get_distraction_count_today

    now       = datetime.utcnow()
    week_ago  = now - timedelta(days=7)
    week_str  = f"{week_ago.strftime('%b %d')} – {now.strftime('%b %d, %Y')}"

    # Weekly data
    weekly_scores = get_weekly_scores(db)
    avg_score     = int(sum(s['score'] for s in weekly_scores) / max(len(weekly_scores), 1))
    mood_history  = get_mood_history(7)
    usage_week    = get_usage_week()
    streak        = get_distraction_streak()

    # Top apps this week
    app_totals = {}
    for u in usage_week:
        app_totals[u['app']] = app_totals.get(u['app'], 0) + u['seconds']
    top_apps = sorted(app_totals.items(), key=lambda x: x[1], reverse=True)[:8]

    def fmt_time(s):
        if s < 60: return f"{s}s"
        if s < 3600: return f"{s//60}m"
        return f"{s//3600}h {(s%3600)//60}m"

    # Score bars
    score_bars = ""
    for s in weekly_scores:
        color = "#10b981" if s['score'] >= 60 else "#f59e0b" if s['score'] >= 40 else "#ef4444"
        score_bars += f"""
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
          <span style="width:70px;font-size:12px;color:#94a3b8;">{s['day'][5:]}</span>
          <div style="flex:1;background:#1e293b;border-radius:4px;height:20px;overflow:hidden;">
            <div style="width:{s['score']}%;height:100%;background:{color};border-radius:4px;"></div>
          </div>
          <span style="width:40px;font-size:13px;font-weight:bold;color:{color};">{s['score']}</span>
          <span style="font-size:11px;color:#64748b;">{s.get('grade','?')}</span>
        </div>"""

    # App usage bars
    max_secs = top_apps[0][1] if top_apps else 1
    app_bars = ""
    colors   = ["#3b82f6","#10b981","#f59e0b","#8b5cf6","#ec4899","#06b6d4","#84cc16","#ef4444"]
    for i, (app, secs) in enumerate(top_apps):
        pct   = int((secs / max_secs) * 100)
        color = colors[i % len(colors)]
        app_bars += f"""
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
          <span style="width:90px;font-size:12px;color:#94a3b8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{app}</span>
          <div style="flex:1;background:#1e293b;border-radius:4px;height:16px;overflow:hidden;">
            <div style="width:{pct}%;height:100%;background:{color};border-radius:4px;"></div>
          </div>
          <span style="width:50px;font-size:12px;color:#94a3b8;text-align:right;">{fmt_time(secs)}</span>
        </div>"""

    # Mood summary
    mood_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
    for m in mood_history:
        mood_counts[m.get('label', 'neutral')] = mood_counts.get(m.get('label', 'neutral'), 0) + m.get('count', 0)
    total_mood = sum(mood_counts.values()) or 1
    mood_html  = ""
    mood_colors = {'positive': '#10b981', 'neutral': '#3b82f6', 'negative': '#ef4444'}
    mood_emojis = {'positive': '😊', 'neutral': '😐', 'negative': '😟'}
    for label, count in mood_counts.items():
        pct = int((count / total_mood) * 100)
        mood_html += f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
          <span style="width:80px;font-size:13px;">{mood_emojis[label]} {label}</span>
          <div style="flex:1;background:#1e293b;border-radius:4px;height:14px;overflow:hidden;">
            <div style="width:{pct}%;height:100%;background:{mood_colors[label]};border-radius:4px;"></div>
          </div>
          <span style="font-size:12px;color:#94a3b8;">{pct}%</span>
        </div>"""

    grade_color = "#10b981" if avg_score >= 60 else "#f59e0b" if avg_score >= 40 else "#ef4444"

    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><title>OmniSense Weekly Report</title></head>
<body style="background:#0f172a;color:#f8fafc;font-family:Inter,system-ui,sans-serif;margin:0;padding:24px;">
  <div style="max-width:600px;margin:0 auto;">

    <div style="text-align:center;margin-bottom:32px;">
      <h1 style="font-size:28px;font-weight:800;background:linear-gradient(90deg,#3b82f6,#10b981);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;">
        OmniSense Weekly Report
      </h1>
      <p style="color:#94a3b8;margin-top:6px;">{week_str}</p>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:24px;">
      <div style="background:#1e293b;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:36px;font-weight:800;color:{grade_color};">{avg_score}</div>
        <div style="font-size:11px;color:#94a3b8;text-transform:uppercase;margin-top:4px;">Avg Deep Work Score</div>
      </div>
      <div style="background:#1e293b;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:36px;font-weight:800;color:#f59e0b;">{streak}</div>
        <div style="font-size:11px;color:#94a3b8;text-transform:uppercase;margin-top:4px;">Focus Streak (days)</div>
      </div>
      <div style="background:#1e293b;border-radius:12px;padding:16px;text-align:center;">
        <div style="font-size:36px;font-weight:800;color:#10b981;">{fmt_time(sum(s for _,s in top_apps))}</div>
        <div style="font-size:11px;color:#94a3b8;text-transform:uppercase;margin-top:4px;">Total Tracked Time</div>
      </div>
    </div>

    <div style="background:#1e293b;border-radius:12px;padding:20px;margin-bottom:20px;">
      <h2 style="font-size:14px;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;margin:0 0 16px;">Daily Deep Work Scores</h2>
      {score_bars}
    </div>

    <div style="background:#1e293b;border-radius:12px;padding:20px;margin-bottom:20px;">
      <h2 style="font-size:14px;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;margin:0 0 16px;">Top Apps This Week</h2>
      {app_bars}
    </div>

    <div style="background:#1e293b;border-radius:12px;padding:20px;margin-bottom:20px;">
      <h2 style="font-size:14px;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;margin:0 0 16px;">Mood Distribution</h2>
      {mood_html}
    </div>

    <div style="text-align:center;color:#475569;font-size:11px;margin-top:24px;">
      Generated by OmniSense · {now.strftime('%Y-%m-%d %H:%M UTC')}
    </div>
  </div>
</body>
</html>"""
    return html


def send_report_email(html: str, to_email: str):
    """Send HTML report via Gmail SMTP."""
    smtp_user = os.environ.get('REPORT_EMAIL', '')
    smtp_pass = os.environ.get('REPORT_PASSWORD', '')
    if not smtp_user or not smtp_pass:
        print("[Report] No email credentials set. Set REPORT_EMAIL and REPORT_PASSWORD env vars.")
        return False
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"OmniSense Weekly Report – {datetime.utcnow().strftime('%b %d, %Y')}"
        msg['From']    = smtp_user
        msg['To']      = to_email
        msg.attach(MIMEText(html, 'html'))
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, to_email, msg.as_string())
        print(f"[Report] Sent to {to_email}")
        return True
    except Exception as e:
        print(f"[Report] Email error: {e}")
        return False


def save_report_html(html: str) -> str:
    """Save report as HTML file and return path."""
    import os
    reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    filename = f"report_{datetime.utcnow().strftime('%Y_%m_%d')}.html"
    path = os.path.join(reports_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"[Report] Saved to {path}")
    return path


def weekly_report_loop(socket_instance, db):
    """Background thread: generates report every Sunday at 8pm."""
    print("[Report] Weekly report scheduler started.")
    while True:
        try:
            now = datetime.utcnow()
            # Sunday = weekday 6, at 20:00 UTC
            if now.weekday() == 6 and now.hour == 20 and now.minute < 5:
                print("[Report] Generating weekly report...")
                html = generate_html_report(db)
                path = save_report_html(html)
                socket_instance.emit('weekly_report_ready', {
                    'message': 'Your weekly productivity report is ready!',
                    'path': path,
                    'html': html[:500] + '...'  # preview
                })
                time.sleep(360)  # avoid re-triggering for 6 minutes
        except Exception as e:
            print(f"[Report] Error: {e}")
        time.sleep(60)
