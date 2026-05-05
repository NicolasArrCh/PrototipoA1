import webview
import subprocess
import ctypes
import sys
import os

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

class BackendApi:
    def __init__(self):
        self.action_logs = ["System initialized. Waiting for commands..."]
        self.log_counter = 0

    def _log(self, msg):
        import time
        t = time.strftime("%H:%M:%S")
        self.action_logs.append(f"[{t}] {msg}")
        self.log_counter += 1
        # Keep log size reasonable
        if len(self.action_logs) > 50:
            self.action_logs.pop(0)

    def get_logs(self):
        return self.action_logs

    def get_admin_status(self):
        return is_admin()

    def get_telemetry(self):
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=temperature.gpu,utilization.gpu,memory.used,clocks.current.graphics,clocks.current.memory,power.draw", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, check=True, creationflags=subprocess.CREATE_NO_WINDOW
            )
            return result.stdout.strip()
        except Exception as e:
            return "Error"

    def apply_changes(self, pl, lmc):
        try:
            self._log(f"MANUAL APPLY: Power Limit={pl}W")
            self._log("Running: nvidia-smi -rmc (Resetting Mem Clocks)")
            subprocess.run(["nvidia-smi", "-rmc"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
            self._log("Running: nvidia-smi -rgc (Resetting Core Clocks)")
            subprocess.run(["nvidia-smi", "-rgc"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
            
            self._log(f"Running: nvidia-smi -pl {pl}")
            pl_result = subprocess.run(["nvidia-smi", "-pl", str(pl)], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            
            if pl_result.returncode != 0:
                err_msg = pl_result.stderr.strip()
                if "not supported" in err_msg.lower():
                    self._log("RESULT: FAILED. Power Limit locked by VBIOS.")
                    return {"success": False, "message": "Power Limit locked by HP Victus VBIOS.\nOffsets must be applied via MSI Afterburner."}
                else:
                    self._log(f"RESULT: FAILED. Error: {err_msg}")
                    return {"success": False, "message": err_msg}
            
            self._log(f"RESULT: SUCCESS. Output: {pl_result.stdout.strip()}")
            return {"success": True, "message": "Settings Applied"}
        except Exception as e:
            err = str(e)
            self._log(f"EXCEPTION: {err}")
            return {"success": False, "message": err}

    def apply_profile(self, profile):
        try:
            self._log(f"PROFILE REQUEST: {profile.upper()}")
            if profile == "max":
                self._log("Cleaning previous clock locks...")
                subprocess.run(["nvidia-smi", "-rgc"], check=False, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                subprocess.run(["nvidia-smi", "-rmc"], check=False, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                
                self._log("Running: powercfg -setactive High Performance")
                subprocess.run(["powercfg", "-setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
                
                msi_path = r"C:\Program Files (x86)\MSI Afterburner\MSIAfterburner.exe"
                if os.path.exists(msi_path):
                    self._log("MSI Afterburner detected. Forcing Profile 1...")
                    subprocess.run([msi_path, "-Profile1"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
                    self._log("RESULT: SUCCESS. Max Performance (Afterburner) applied.")
                    return {"success": True, "message": "Max Performance Applied via MSI Afterburner Profile 1 & Windows High Performance."}
                
                self._log("RESULT: WARNING. MSI Afterburner not found. Applied Windows High Performance only.")
                return {"success": True, "message": "Clocks reset to default. Windows set to High Performance.\n\nNOTE: To undervolt/OC, please configure Profile 1 in MSI Afterburner! nvidia-smi is blocked by HP Victus."}
                
            elif profile == "balanced":
                self._log("Cleaning clock locks...")
                subprocess.run(["nvidia-smi", "-rgc"], check=False, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                subprocess.run(["nvidia-smi", "-rmc"], check=False, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                self._log("Running: powercfg -setactive Balanced")
                subprocess.run(["powercfg", "-setactive", "381b4222-f694-41f0-9685-ff5bb260df2e"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
                self._log("RESULT: SUCCESS. Balanced applied.")
                return {"success": True, "message": "Balanced (Default) Applied"}
                
            elif profile == "eco":
                self._log("Running: powercfg -setactive Power Saver")
                subprocess.run(["powercfg", "-setactive", "a1841308-3541-4fab-bc81-f71556f20b4a"], check=False, creationflags=subprocess.CREATE_NO_WINDOW)
                self._log("Running: nvidia-smi -lgc 210,1000")
                subprocess.run(["nvidia-smi", "-lgc", "210,1000"], check=False, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                self._log("RESULT: SUCCESS. Eco applied.")
                return {"success": True, "message": "Eco / Silent Applied (Windows Power Saver)"}
                
            return {"success": False, "message": "Unknown profile"}
        except Exception as e:
            err = str(e)
            self._log(f"EXCEPTION: {err}")
            return {"success": False, "message": err}
            
    def reset_clocks(self):
        try:
            subprocess.run(["nvidia-smi", "-rmc"], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
            return True
        except:
            return False

if __name__ == '__main__':
    script_path = os.path.abspath(__file__)
    
    # Auto-elevate to Administrator
    if not is_admin():
        script = os.path.abspath(sys.argv[0])
        params = ' '.join([f'"{script}"'] + sys.argv[1:])
        script_dir = os.path.dirname(script)
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, script_dir, 1)
        sys.exit()

    api = BackendApi()
    
    html_path = os.path.join(os.path.dirname(script_path), 'ui', 'index.html')
    
    # Create the window
    window = webview.create_window(
        'RTX 4050 Optimizer',
        url=html_path,
        js_api=api,
        width=1000,
        height=700,
        background_color='#0A0A0A',
        frameless=False,
        text_select=False
    )
    
    # Start the native webview application
    webview.start()
