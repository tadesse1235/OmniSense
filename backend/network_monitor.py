"""
network_monitor.py – Network activity monitor
Tracks which processes are making network connections.
Alerts on unknown/suspicious outbound connections.
"""
import psutil
import time
import socket
from datetime import datetime

TRUSTED_PROCESSES = [
    'chrome', 'firefox', 'edge', 'brave', 'opera',
    'code', 'python', 'node', 'git', 'npm',
    'teams', 'zoom', 'discord', 'slack', 'skype',
    'spotify', 'steam', 'epic', 'battle',
    'svchost', 'lsass', 'system', 'wininit',
    'onedrive', 'dropbox', 'googledrivefs',
    'windowsdefender', 'msmpeng', 'antimalware',
]

_seen_connections = set()


def _is_trusted(proc_name: str) -> bool:
    name = proc_name.lower().replace('.exe', '')
    return any(t in name for t in TRUSTED_PROCESSES)


def get_active_connections() -> list:
    """Returns list of active network connections with process info."""
    connections = []
    try:
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                try:
                    proc = psutil.Process(conn.pid) if conn.pid else None
                    proc_name = proc.name() if proc else 'Unknown'
                    connections.append({
                        'pid':        conn.pid,
                        'process':    proc_name.replace('.exe', ''),
                        'local_addr': f"{conn.laddr.ip}:{conn.laddr.port}",
                        'remote_ip':  conn.raddr.ip,
                        'remote_port':conn.raddr.port,
                        'trusted':    _is_trusted(proc_name),
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
    except Exception as e:
        print(f"[Network] get_active_connections error: {e}")
    return connections


def get_network_stats() -> dict:
    """Get overall network I/O stats."""
    try:
        io = psutil.net_io_counters()
        return {
            'bytes_sent':   io.bytes_sent,
            'bytes_recv':   io.bytes_recv,
            'packets_sent': io.packets_sent,
            'packets_recv': io.packets_recv,
            'mb_sent':      round(io.bytes_sent / (1024**2), 2),
            'mb_recv':      round(io.bytes_recv / (1024**2), 2),
        }
    except Exception:
        return {}


def network_monitor_loop(socket_instance):
    """Background thread: monitors network connections every 10 seconds."""
    global _seen_connections
    print("[Network] Monitor started.")
    while True:
        try:
            connections = get_active_connections()
            stats       = get_network_stats()

            socket_instance.emit('network_update', {
                'connections': connections[:20],  # top 20
                'stats':       stats,
                'timestamp':   datetime.utcnow().isoformat(),
            })

            # Alert on new unknown processes making connections
            for conn in connections:
                key = (conn['pid'], conn['remote_ip'])
                if key not in _seen_connections and not conn['trusted']:
                    _seen_connections.add(key)
                    socket_instance.emit('network_alert', {
                        'message': f"Unknown process '{conn['process']}' connecting to {conn['remote_ip']}:{conn['remote_port']}",
                        'connection': conn,
                    })

            # Keep seen set manageable
            if len(_seen_connections) > 500:
                _seen_connections = set(list(_seen_connections)[-200:])

        except Exception as e:
            print(f"[Network] Error: {e}")
        time.sleep(10)
