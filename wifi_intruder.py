import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
import subprocess
import threading
import time
import re
import os
import socket
import sys
import io
from PIL import Image, ImageTk

# Suppress annoying scapy libpcap warnings on Windows
try:
    old_stderr = sys.stderr
    sys.stderr = io.StringIO()
    import scapy.all as scp
    sys.stderr = old_stderr
    SCAPY_AVAILABLE = True
except ImportError:
    sys.stderr = old_stderr
    SCAPY_AVAILABLE = False

# --- CERBERUS THEME CONFIG ---
BG_COLOR = "#000000"
ACCENT_COLOR = "#fcc200"  # Gold
CARD_BG = "#0a0a0a"       # Darker Card Background
TERMINAL_GREEN = "#28a745"
ERROR_RED = "#cf2e2e"
SAFE_BLUE = "#007BFF"

class WiFiIntruderUI(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("CERBERUS // WI-FI INTRUDER ALERT")
        self.geometry("825x900")
        self.resizable(False, False)
        
        self.trusted_devices = {
            # Put your actual phone's hotspot MAC address here
            "e4-fa-c4-97-62-52": "My Mobile Hotspot",
            # Put your laptop's MAC address here
            "14-18-C3-E6-F2-4E1": "My Laptop" 
        }
        # Normalize all MAC addresses to lowercase for reliable matching
        self.trusted_devices = {k.lower(): v for k, v in self.trusted_devices.items()}
        
        self.center_window(825, 900)
        self.setup_canvas()
        self.build_ui()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def setup_canvas(self):
        self.canvas = tk.Canvas(self, width=825, height=900, highlightthickness=0, bg=BG_COLOR)
        self.canvas.pack(fill="both", expand=True)
        try:
            if os.path.exists("Dashwall.png"):
                bg_img = Image.open("Dashwall.png").resize((825, 900), Image.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(bg_img)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception as e:
            pass

    def build_ui(self):
        card_frame = tk.Frame(self, bg=CARD_BG, bd=1, highlightthickness=1, highlightbackground=ACCENT_COLOR)
        self.canvas.create_window(412, 580, window=card_frame, width=665, height=520)

        tk.Label(card_frame, text="WI-FI INTRUDER DETECTOR", font=("Consolas", 18, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(25, 2))

        tk.Label(card_frame, text="LOCAL ARP NETWORK SCANNER", font=("Arial", 8), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 20))

        tk.Label(card_frame, text="NETWORK ACTIVITY LOG", font=("Arial", 8, "bold"), 
                 bg=CARD_BG, fg="#444").pack(pady=(5, 2))

        term_frame = tk.Frame(card_frame, bg="#333", bd=1)
        term_frame.pack(fill="x", padx=40)
        
        self.terminal = tk.Listbox(term_frame, font=("Consolas", 9), bg="#050505", fg=TERMINAL_GREEN,
                                   height=12, relief="flat", highlightthickness=0)
        self.terminal.pack(fill="both", expand=True)
        
        self.context_menu = tk.Menu(self, tearoff=0, bg=CARD_BG, fg=ACCENT_COLOR)
        self.context_menu.add_command(label="Trust Unknown Device", command=self.trust_selected_device)
        self.terminal.bind("<Button-3>", self.show_context_menu)
        self.terminal.bind("<Button-2>", self.show_context_menu)

        self.log_msg("System Ready. Awaiting Network Sweep.", ACCENT_COLOR)
        self.log_msg(f"Trusted Devices Loaded: {len(self.trusted_devices)}")

        btn_container = tk.Frame(card_frame, bg=CARD_BG)
        btn_container.pack(pady=25)

        self.create_card_button(btn_container, "SWEEP NETWORK", self.start_scan_thread, TERMINAL_GREEN)

        self.status_var = tk.StringVar(value="STATUS: IDLE")
        status_lbl = tk.Label(self, textvariable=self.status_var, font=("Consolas", 9), bg="#000", fg="#666")
        self.canvas.create_window(412, 870, window=status_lbl)

    def create_card_button(self, parent, text, command, color):
        border_frame = tk.Frame(parent, bg=color, bd=0)
        border_frame.pack()
        btn = tk.Button(border_frame, text=text, font=("Arial", 10, "bold"), 
                        bg="black", fg="white", width=25, pady=8,
                        relief="flat", bd=0, activebackground="#222", 
                        cursor="hand2", command=command)
        btn.pack(padx=1, pady=1)

    def log_msg(self, message, color=TERMINAL_GREEN):
        self.after(0, lambda: self._do_log_msg(message, color))

    def _do_log_msg(self, message, color):
        self.terminal.insert(tk.END, f">> {message}")
        self.terminal.itemconfig(tk.END, {'fg': color})
        self.terminal.see(tk.END)

    def show_context_menu(self, event):
        try:
            nearest_idx = self.terminal.nearest(event.y)
            if nearest_idx >= 0:
                self.terminal.selection_clear(0, tk.END)
                self.terminal.selection_set(nearest_idx)
                self.terminal.activate(nearest_idx)
                
                item_text = self.terminal.get(nearest_idx)
                if "UNKNOWN:" in item_text:
                    self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def trust_selected_device(self):
        selection = self.terminal.curselection()
        if not selection:
            return
            
        item_text = self.terminal.get(selection[0])
        if "UNKNOWN:" in item_text:
            mac_match = re.search(r"MAC:\s*([0-9a-fA-F\-:]+)", item_text)
            if mac_match:
                mac = mac_match.group(1).lower()
                device_name = simpledialog.askstring("Trust Device", f"Enter a name for device {mac}:", parent=self)
                if device_name:
                    self.trusted_devices[mac] = device_name
                    self.log_msg(f"Device {mac} added to trusted list as '{device_name}'.", SAFE_BLUE)

    def set_status(self, text):
        self.after(0, lambda: self.status_var.set(text))

    # --- NETWORK SCANNING LOGIC ---

    def start_scan_thread(self):
        self.terminal.delete(0, tk.END)
        self.set_status("STATUS: SCANNING...")
        threading.Thread(target=self.scan_network, daemon=True).start()

    def scan_network(self):
        self.log_msg("Initiating Subnet ARP Sweep...", ACCENT_COLOR)
        time.sleep(0.5)
        
        try:
            intruders_found = 0
            actual_devices = 0
            seen_macs = set()
            all_devices_found = []
            
            scapy_success = False
            if SCAPY_AVAILABLE:
                self.log_msg("Performing Active ARP Ping Sweep (via Scapy)...")
                local_ip = socket.gethostbyname(socket.gethostname())
                subnet = ".".join(local_ip.split(".")[:-1]) + ".0/24"
                self.log_msg(f"Target Subnet: {subnet}", "#999")
                
                try:
                    ans, _ = scp.arping(subnet, timeout=2, verbose=0)
                    for snd, rcv in ans:
                        mac = rcv.hwsrc.replace(":", "-").lower()
                        if mac not in seen_macs:
                            seen_macs.add(mac)
                            all_devices_found.append((rcv.psrc, mac))
                    scapy_success = True
                except Exception as e:
                    self.log_msg("Scapy sweep failed (Npcap driver missing). Falling back...", ERROR_RED)
                    scapy_success = False
                    
            self.log_msg("Checking passive 'arp -a' cache...")
            result = subprocess.check_output("arp -a", shell=True).decode('utf-8', errors='ignore')
            device_pattern = re.compile(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2}-[0-9a-fA-F]{2})")
            cache_devices = device_pattern.findall(result)
            
            for ip, mac in cache_devices:
                mac = mac.lower()
                if mac not in seen_macs:
                    seen_macs.add(mac)
                    all_devices_found.append((ip, mac))
            
            if not all_devices_found:
                self.log_msg("No devices found on the network.", ERROR_RED)
                self.set_status("STATUS: SCAN COMPLETE")
                return

            for ip, mac in all_devices_found:
                mac = mac.lower()
                
                # --- SMART FILTER: IGNORE NETWORK OVERHEAD ---
                # Ignores Multicast (224.x.x.x, 239.x.x.x) and Broadcast (.255)
                if ip.startswith("224.") or ip.startswith("239.") or ip.endswith(".255"):
                    continue
                # Ignores Multicast MACs and Broadcast MACs
                if mac.startswith("01-00-5e") or mac == "ff-ff-ff-ff-ff-ff":
                    continue
                
                actual_devices += 1
                
                try:
                    hostname = socket.gethostbyaddr(ip)[0]
                except Exception:
                    hostname = "Unknown Host"
                
                if mac in self.trusted_devices:
                    device_name = self.trusted_devices[mac]
                    self.log_msg(f"TRUSTED: {ip} [{hostname}] | {device_name}", SAFE_BLUE)
                else:
                    self.log_msg(f"UNKNOWN: {ip} [{hostname}] | MAC: {mac}", ERROR_RED)
                    intruders_found += 1
                    time.sleep(0.1) 
            
            self.log_msg("-" * 40, "#444")
            self.log_msg(f"Total Physical Devices Found: {actual_devices}", ACCENT_COLOR)
            
            if intruders_found > 0:
                self.log_msg(f"WARNING: {intruders_found} UNKNOWN DEVICE(S) DETECTED!", ERROR_RED)
                self.set_status("STATUS: INTRUDER DETECTED")
            else:
                self.log_msg("NETWORK SECURE. All devices recognized.", TERMINAL_GREEN)
                self.set_status("STATUS: SECURE")
                
        except Exception as e:
            self.log_msg(f"System Error during scan: {str(e)}", ERROR_RED)
            self.set_status("STATUS: ERROR")

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    app = WiFiIntruderUI(root)
    app.mainloop()