"""
telegram_bot.py – OmniSense Telegram Bot Remote Control
Commands available from anywhere in the world:
  /start    – welcome + command list
  /status   – CPU, RAM, active app, location
  /lock     – lock the PC
  /focus    – start 25-min pomodoro
  /stopfocus– stop focus mode
  /screenshot – take screenshot and send it
  /report   – generate + send weekly HTML report
  /where    – current location + today's journey
  /score    – today's deep work score
  /goals    – show goal progress
  /dnd      – toggle Do Not Disturb
  /speak <text> – speak text via TTS on PC
  /run <cmd>– run omni command (google, calc, etc.)
  Any text  – treated as smart reply / note
"""

import os
import time
import threading
import asyncio
import ctypes
import subprocess
import tempfile
import requests as req

try:
    from telegram import Update, Bot
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    print("[Telegram] python-telegram-bot not installed. Run: pip install python-telegram-bot")

# ── Config ─────────────────────────────────────────────────────────────────────
# Set these environment variables:
#   TELEGRAM_TOKEN  = your bot token from @BotFather
#   TELEGRAM_CHAT_ID = your personal chat ID (get from @userinfobot)
TELEGRAM_TOKEN   = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

_bot_app   = None
_callbacks = {}   # injected from server.py
_loop      = None


def set_callbacks(callbacks: dict):
    """Inject server callbacks: lock, focus, screenshot, status, etc."""
    global _callbacks
    _callbacks = callbacks


def send_message(text: str, parse_mode: str = None):
    """Send a message to the owner's Telegram chat (called from server.py)."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url     = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text}
        if parse_mode:
            payload["parse_mode"] = parse_mode
        req.post(url, json=payload, timeout=5)
    except Exception as e:
        print(f"[Telegram] send_message error: {e}")


def send_photo(image_path: str, caption: str = ""):
    """Send a photo to the owner's Telegram chat."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
        with open(image_path, "rb") as f:
            req.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "caption": caption}, files={"photo": f}, timeout=15)
    except Exception as e:
        print(f"[Telegram] send_photo error: {e}")


def send_document(file_path: str, caption: str = ""):
    """Send a file/document to the owner's Telegram chat."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendDocument"
        with open(file_path, "rb") as f:
            req.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "caption": caption}, files={"document": f}, timeout=15)
    except Exception as e:
        print(f"[Telegram] send_document error: {e}")


# ── Command Handlers ───────────────────────────────────────────────────────────

def _is_authorized(update: "Update") -> bool:
    """Only respond to the owner's chat ID."""
    if not TELEGRAM_CHAT_ID:
        return True  # no restriction if not configured
    return str(update.effective_chat.id) == str(TELEGRAM_CHAT_ID)


async def cmd_start(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    await update.message.reply_text(
        "🤖 *OmniSense Bot Online*\n\n"
        "Commands:\n"
        "/status – PC health + active app\n"
        "/lock – Lock PC immediately\n"
        "/focus – Start 25-min Pomodoro\n"
        "/stopfocus – Stop focus mode\n"
        "/screenshot – Capture screen\n"
        "/report – Weekly productivity report\n"
        "/where – Current location + journey\n"
        "/score – Deep work score\n"
        "/goals – Goal progress\n"
        "/dnd – Toggle Do Not Disturb\n"
        "/speak <text> – Speak via TTS\n"
        "/run <command> – Run omni command\n\n"
        "Or just send any text as a note 📝",
        parse_mode="Markdown"
    )


async def cmd_status(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("get_status")
    if cb:
        status = cb()
        msg = (
            f"🖥 *PC Status*\n\n"
            f"CPU: `{status.get('cpu', 0)}%`\n"
            f"RAM: `{status.get('ram', 0)}%`\n"
            f"Active App: `{status.get('app', 'Unknown')}`\n"
            f"Window: `{status.get('title', '')[:50]}`\n"
            f"Focus Mode: `{'ON' if status.get('focus') else 'OFF'}`\n"
            f"DND: `{'ON' if status.get('dnd') else 'OFF'}`\n"
            f"Location: `{status.get('location', 'Unknown')}`"
        )
    else:
        msg = "Status unavailable"
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_lock(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("lock")
    if cb: cb()
    await update.message.reply_text("🔒 PC locked!")


async def cmd_focus(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("start_focus")
    if cb: cb()
    await update.message.reply_text("🚀 Focus mode started! 25-minute Pomodoro running.")


async def cmd_stopfocus(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("stop_focus")
    if cb: cb()
    await update.message.reply_text("🛡️ Focus mode stopped.")


async def cmd_screenshot(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    await update.message.reply_text("📸 Taking screenshot...")
    try:
        import mss
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        with mss.mss() as sct:
            sct.shot(mon=1, output=tmp.name)
        send_photo(tmp.name, caption="📸 Your PC screen right now")
        os.unlink(tmp.name)
        await update.message.reply_text("✅ Screenshot sent!")
    except Exception as e:
        await update.message.reply_text(f"❌ Screenshot failed: {e}")


async def cmd_report(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    await update.message.reply_text("📊 Generating report...")
    cb = _callbacks.get("generate_report")
    if cb:
        path = cb()
        if path and os.path.exists(path):
            send_document(path, caption="📊 Your Weekly Productivity Report")
            await update.message.reply_text("✅ Report sent!")
        else:
            await update.message.reply_text("❌ Report generation failed.")
    else:
        await update.message.reply_text("Report callback not available.")


async def cmd_where(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("get_location")
    if cb:
        data = cb()
        loc  = data.get("current", {})
        journey = data.get("journey", [])
        msg = (
            f"📍 *Current Location*\n"
            f"{loc.get('emoji','📍')} {loc.get('display_name','Unknown')}\n"
            f"{loc.get('city','')}, {loc.get('country','')}\n"
            f"WiFi: `{loc.get('ssid','N/A')}`\n\n"
            f"🗺 *Today's Journey* ({len(journey)} stops)\n"
        )
        for stop in journey[-5:]:
            t = stop.get("logged_at","")[:16].replace("T"," ") if stop.get("logged_at") else ""
            msg += f"{stop.get('emoji','📍')} {stop.get('display_name','?')} — {t}\n"
    else:
        msg = "Location data unavailable"
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_score(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("get_score")
    if cb:
        score = cb()
        msg = (
            f"🎯 *Deep Work Score*\n\n"
            f"Score: `{score.get('score', 0)}/100` — Grade: `{score.get('grade','?')}`\n"
            f"{score.get('message','')}\n\n"
            f"Productive: `{score.get('productive_minutes',0)}m`\n"
            f"Entertainment: `{score.get('entertainment_minutes',0)}m`\n"
            f"Distractions: `{score.get('distraction_count',0)}`\n"
            f"Focus Sessions: `{score.get('focus_sessions',0)}`"
        )
    else:
        msg = "Score unavailable"
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_goals(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("get_goals")
    if cb:
        goals = cb()
        if not goals:
            await update.message.reply_text("No goals set yet.")
            return
        msg = "🏆 *Goal Progress*\n\n"
        for g in goals:
            bar   = "█" * (g["progress"] // 10) + "░" * (10 - g["progress"] // 10)
            check = "✅" if g["completed"] else "⏳"
            msg  += f"{check} *{g['label']}*\n`{bar}` {g['progress']}%\n{g['status_msg']}\n\n"
    else:
        msg = "Goals unavailable"
    await update.message.reply_text(msg, parse_mode="Markdown")


async def cmd_dnd(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cb = _callbacks.get("toggle_dnd")
    if cb:
        new_state = cb()
        await update.message.reply_text(f"🌙 DND {'enabled' if new_state else 'disabled'}")
    else:
        await update.message.reply_text("DND toggle unavailable")


async def cmd_speak(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text("Usage: /speak Hello world")
        return
    cb = _callbacks.get("speak")
    if cb: cb(text)
    await update.message.reply_text(f"🔊 Speaking: \"{text}\"")


async def cmd_run(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    if not _is_authorized(update): return
    cmd = " ".join(context.args) if context.args else ""
    if not cmd:
        await update.message.reply_text("Usage: /run google python tutorial")
        return
    cb = _callbacks.get("run_omni")
    if cb: cb(cmd)
    await update.message.reply_text(f"⚡ Running: `{cmd}`", parse_mode="Markdown")


async def handle_text(update: "Update", context: "ContextTypes.DEFAULT_TYPE"):
    """Any plain text → save as note or forward as smart reply."""
    if not _is_authorized(update): return
    text = update.message.text or ""
    cb   = _callbacks.get("save_note")
    if cb: cb(text)
    await update.message.reply_text(f"📝 Note saved: \"{text[:100]}\"")


# ── Bot runner ─────────────────────────────────────────────────────────────────

def telegram_bot_loop(socket_instance):
    """Run the Telegram bot in a background thread with its own event loop."""
    global _loop, _bot_app

    if not TELEGRAM_AVAILABLE:
        print("[Telegram] Library not available — bot disabled.")
        return

    if not TELEGRAM_TOKEN:
        print("[Telegram] No TELEGRAM_TOKEN set. Bot disabled.")
        print("[Telegram] Get a token from @BotFather on Telegram, then:")
        print("[Telegram]   set TELEGRAM_TOKEN=your_token_here")
        return

    print(f"[Telegram] Bot starting...")

    async def run():
        app = Application.builder().token(TELEGRAM_TOKEN).build()
        app.add_handler(CommandHandler("start",      cmd_start))
        app.add_handler(CommandHandler("status",     cmd_status))
        app.add_handler(CommandHandler("lock",       cmd_lock))
        app.add_handler(CommandHandler("focus",      cmd_focus))
        app.add_handler(CommandHandler("stopfocus",  cmd_stopfocus))
        app.add_handler(CommandHandler("screenshot", cmd_screenshot))
        app.add_handler(CommandHandler("report",     cmd_report))
        app.add_handler(CommandHandler("where",      cmd_where))
        app.add_handler(CommandHandler("score",      cmd_score))
        app.add_handler(CommandHandler("goals",      cmd_goals))
        app.add_handler(CommandHandler("dnd",        cmd_dnd))
        app.add_handler(CommandHandler("speak",      cmd_speak))
        app.add_handler(CommandHandler("run",        cmd_run))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

        print("[Telegram] Bot is running. Send /start to your bot.")
        send_message("🤖 OmniSense is online! Send /start for commands.")
        await app.run_polling(drop_pending_updates=True)

    try:
        asyncio.run(run())
    except Exception as e:
        print(f"[Telegram] Bot error: {e}")
