import uiautomation as auto
import time

def test():
    print("Testing UIAutomation...")
    for win in auto.GetRootControl().GetChildren():
        if win.ControlType == auto.ControlType.WindowControl:
            name = win.Name
            
            if "Telegram" in name or "Chrome" in name or "YouTube" in name or "Discord" in name:
                print(f"Window: {name}")
                print(f"  --- Reading inner text for {name} ---")
                count = 0
                try:
                    for item, depth in auto.WalkTree(win, maxDepth=8):
                        if item.ControlType in [auto.ControlType.TextControl, auto.ControlType.DocumentControl, auto.ControlType.EditControl]:
                            text = item.Name or ""
                            if text.strip():
                                print(f"  [{item.ControlType}] Text: {text[:100].encode('utf-8', 'ignore').decode('utf-8')}")
                                count += 1
                                if count > 20: break
                except Exception as e:
                    print(f"  Error reading tree: {e}")

if __name__ == "__main__":
    test()
