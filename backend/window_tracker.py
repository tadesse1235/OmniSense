import win32gui
import win32process
import psutil

def get_active_window_info():
    try:
        # Get the handle of the active window
        hwnd = win32gui.GetForegroundWindow()
        
        # Get the title of the window
        title = win32gui.GetWindowText(hwnd)
        
        # Get the PID of the process
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        
        # Get the executable name
        try:
            process = psutil.Process(pid)
            app_name = process.name()
        except psutil.NoSuchProcess:
            app_name = "Unknown"
            
        # Clean up app name
        if app_name.lower().endswith('.exe'):
            app_name = app_name[:-4]
            
        # Capitalize for display
        app_name = app_name.capitalize()
            
        return {
            'title': title,
            'app_name': app_name,
            'hwnd': hwnd
        }
    except Exception as e:
        print(f"Error getting window info: {e}")
        return {
            'title': "Desktop",
            'app_name': "unknown",
            'hwnd': 0
        }
