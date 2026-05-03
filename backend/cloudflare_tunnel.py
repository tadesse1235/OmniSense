"""
cloudflare_tunnel.py – Cloudflare Tunnel manager
Starts cloudflared to expose OmniSense dashboard publicly over HTTPS.
No port forwarding, no router config, free.

Setup:
  1. Download cloudflared: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
  2. Place cloudflared.exe in the backend folder OR add to PATH
  3. OmniSense will start the tunnel automatically and show you the URL

The tunnel URL looks like: https://random-words.trycloudflare.com
Share it to access your dashboard from anywhere.
"""
import subprocess
import threading
import time
import re
import os

_tunnel_process = None
_tunnel_url     = None
_enabled        = False


def get_tunnel_url() -> str:
    return _tunnel_url or ""


def is_running() -> bool:
    return _tunnel_process is not None and _tunnel_process.poll() is None


def start_tunnel(port: int = 5000) -> str:
    """Start cloudflared tunnel. Returns public URL or empty string."""
    global _tunnel_process, _tunnel_url, _enabled

    # Find cloudflared executable
    cloudflared = "cloudflared"
    local_path  = os.path.join(os.path.dirname(__file__), "cloudflared.exe")
    if os.path.exists(local_path):
        cloudflared = local_path

    try:
        print(f"[Tunnel] Starting Cloudflare tunnel on port {port}...")
        _tunnel_process = subprocess.Popen(
            [cloudflared, "tunnel", "--url", f"http://localhost:{port}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        _enabled = True

        # Read output to find the tunnel URL
        for line in _tunnel_process.stdout:
            print(f"[Tunnel] {line.strip()}")
            # Look for the public URL in cloudflared output
            match = re.search(r'https://[a-z0-9\-]+\.trycloudflare\.com', line)
            if match:
                _tunnel_url = match.group(0)
                print(f"[Tunnel] ✅ Public URL: {_tunnel_url}")
                return _tunnel_url
            # Also check for custom domain
            match2 = re.search(r'https://[^\s]+\.cloudflare\.com[^\s]*', line)
            if match2:
                _tunnel_url = match2.group(0)
                print(f"[Tunnel] ✅ Public URL: {_tunnel_url}")
                return _tunnel_url

    except FileNotFoundError:
        print("[Tunnel] cloudflared not found.")
        print("[Tunnel] Download from: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/")
        print("[Tunnel] Place cloudflared.exe in the backend folder.")
    except Exception as e:
        print(f"[Tunnel] Error: {e}")

    return ""


def stop_tunnel():
    global _tunnel_process, _tunnel_url, _enabled
    if _tunnel_process:
        _tunnel_process.terminate()
        _tunnel_process = None
    _tunnel_url = ""
    _enabled    = False
    print("[Tunnel] Stopped.")


def tunnel_loop(socket_instance, port: int = 5000):
    """Background thread: starts tunnel and emits URL to frontend."""
    print("[Tunnel] Thread started.")
    time.sleep(3)  # wait for Flask to be ready

    url = start_tunnel(port)
    if url:
        socket_instance.emit("tunnel_url", {
            "url":     url,
            "message": f"Dashboard accessible at: {url}",
            "active":  True
        })
        # Notify via Telegram and ntfy
        try:
            from telegram_bot import send_message
            send_message(f"🌍 OmniSense is now accessible at:\n{url}")
        except Exception:
            pass
        try:
            from ntfy_push import push_custom
            push_custom("OmniSense Online", f"Dashboard: {url}")
        except Exception:
            pass

        # Keep thread alive, restart tunnel if it dies
        while True:
            if not is_running():
                print("[Tunnel] Tunnel died, restarting...")
                url = start_tunnel(port)
                if url:
                    socket_instance.emit("tunnel_url", {"url": url, "active": True})
            time.sleep(30)
    else:
        socket_instance.emit("tunnel_url", {
            "url":     "",
            "message": "Cloudflare tunnel unavailable. Download cloudflared.exe.",
            "active":  False
        })
