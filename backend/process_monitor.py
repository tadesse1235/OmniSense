"""
process_monitor.py – Intelligent process + system monitoring
Emits detailed snapshots, battery warnings, and supports targeted kill.
"""
import psutil
import time


def get_top_processes(n=8):
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
        try:
            info = proc.info
            procs.append({
                "pid":    info["pid"],
                "name":   (info["name"] or "Unknown").replace(".exe", ""),
                "cpu":    round(info["cpu_percent"] or 0, 1),
                "ram":    round(info["memory_percent"] or 0, 1),
                "status": info["status"],
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: (x["cpu"], x["ram"]), reverse=True)
    return procs[:n]


def kill_process(pid: int) -> dict:
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        proc.terminate()
        time.sleep(0.5)
        if proc.is_running():
            proc.kill()
        return {"success": True, "message": f"Killed {name} (PID {pid})"}
    except psutil.NoSuchProcess:
        return {"success": False, "message": f"Process {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "message": f"Access denied for PID {pid}"}
    except Exception as e:
        return {"success": False, "message": str(e)}


def get_system_snapshot():
    cpu  = psutil.cpu_percent(interval=0.5)
    ram  = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    battery = None
    try:
        bat = psutil.sensors_battery()
        if bat:
            battery = {
                "percent": round(bat.percent, 1),
                "plugged": bat.power_plugged,
                "secs_left": bat.secsleft if bat.secsleft != psutil.POWER_TIME_UNLIMITED else -1,
            }
    except Exception:
        pass

    return {
        "cpu":           cpu,
        "ram":           round(ram.percent, 1),
        "ram_used_gb":   round(ram.used  / (1024 ** 3), 2),
        "ram_total_gb":  round(ram.total / (1024 ** 3), 2),
        "disk_percent":  round(disk.percent, 1),
        "disk_free_gb":  round(disk.free  / (1024 ** 3), 2),
        "battery":       battery,
        "top_processes": get_top_processes(),
    }


def process_monitor_loop(socket_instance):
    print("[ProcessMonitor] Thread started.")
    last_battery_warn = 0
    while True:
        try:
            snapshot = get_system_snapshot()
            socket_instance.emit("system_snapshot", snapshot)

            bat = snapshot.get("battery")
            if bat and not bat["plugged"] and bat["percent"] <= 20:
                now = time.time()
                if now - last_battery_warn > 300:
                    last_battery_warn = now
                    socket_instance.emit("battery_warning", {
                        "percent": bat["percent"],
                        "message": f"Battery at {bat['percent']}%! Plug in your charger.",
                    })
        except Exception as e:
            print(f"[ProcessMonitor] Error: {e}")
        time.sleep(3)
