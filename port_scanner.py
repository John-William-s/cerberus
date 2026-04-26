import tkinter as tk
from tkinter import messagebox
import threading
import socket
import sys
import os
import concurrent.futures
import psutil
from PIL import Image, ImageTk

# --- CERBERUS THEME CONFIG ---
BG_COLOR = "#000000"
ACCENT_COLOR = "#ffc107"  # Yellow for Watchdog module theme
CARD_BG = "#0a0a0a"
TERMINAL_GREEN = "#28a745"
ERROR_RED = "#cf2e2e"
SAFE_BLUE = "#007BFF"

# Common vulnerable or targeted ports
RISKY_PORTS = {
    20: "FTP Data", 21: "FTP Control", 22: "SSH", 23: "Telnet",
    25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3",
    111: "RPCBind", 135: "MSRPC", 139: "NetBIOS", 143: "IMAP",
    443: "HTTPS", 445: "SMB", 1433: "MSSQL", 1521: "Oracle",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
    8080: "HTTP Alt"
}

class PortScannerUI(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("CERBERUS // LOCAL PORT SCANNER")
        self.geometry("825x900")
        self.resizable(False, False)
        
        self.center_window(825, 900)
        self.setup_canvas()
        self.build_ui()
        
        self.is_scanning = False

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
        except Exception:
            pass

    def build_ui(self):
        card_frame = tk.Frame(self, bg=CARD_BG, bd=1, highlightthickness=1, highlightbackground=ACCENT_COLOR)
        self.canvas.create_window(412, 580, window=card_frame, width=665, height=520)

        tk.Label(card_frame, text="LOCAL SYSTEM VULNERABILITY SCANNER", font=("Consolas", 18, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(25, 2))

        tk.Label(card_frame, text="127.0.0.1 COMPREHENSIVE PORT SWEEP", font=("Arial", 8), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 20))

        tk.Label(card_frame, text="OPEN PORT LOG", font=("Arial", 8, "bold"), 
                 bg=CARD_BG, fg="#444").pack(pady=(5, 2))

        term_frame = tk.Frame(card_frame, bg="#333", bd=1)
        term_frame.pack(fill="x", padx=40)
        
        self.terminal = tk.Listbox(term_frame, font=("Consolas", 9), bg="#050505", fg=TERMINAL_GREEN,
                                    height=12, relief="flat", highlightthickness=0)
        self.terminal.pack(fill="both", expand=True)
        self.log_msg("System Ready. Awaiting Comprehensive Port Sweep.", TERMINAL_GREEN)

        btn_container = tk.Frame(card_frame, bg=CARD_BG)
        btn_container.pack(pady=25)

        self.btn_border = tk.Frame(btn_container, bg=ACCENT_COLOR, bd=0)
        self.btn_border.pack(side=tk.LEFT, padx=10)
        self.scan_btn = tk.Button(self.btn_border, text="SCAN LOCAL PORTS", font=("Arial", 10, "bold"), 
                                bg="black", fg="white", width=22, pady=8,
                                relief="flat", bd=0, activebackground="#222", 
                                cursor="hand2", command=self.start_scan_thread)
        self.scan_btn.pack(padx=1, pady=1)

        self.guide_border = tk.Frame(btn_container, bg=ERROR_RED, bd=0)
        self.guide_border.pack(side=tk.LEFT, padx=10)
        self.guide_btn = tk.Button(self.guide_border, text="THREAT MITIGATION GUIDE", font=("Arial", 10, "bold"), 
                                bg="black", fg="white", width=25, pady=8,
                                relief="flat", bd=0, activebackground="#222", 
                                cursor="hand2", command=self.show_remediation_guide)
        self.guide_btn.pack(padx=1, pady=1)

        self.status_var = tk.StringVar(value="STATUS: IDLE")
        status_lbl = tk.Label(self, textvariable=self.status_var, font=("Consolas", 9), bg="#000", fg="#666")
        self.canvas.create_window(412, 870, window=status_lbl)

    def show_remediation_guide(self):
        guide = tk.Toplevel(self)
        guide.title("CERBERUS // THREAT MITIGATION")
        guide.geometry("600x450")
        guide.configure(bg=CARD_BG)
        guide.resizable(False, False)
        
        x = (self.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.winfo_screenheight() // 2) - (450 // 2)
        guide.geometry(f"+{x}+{y}")
        
        tk.Label(guide, text="TERMINATION PROTOCOL", font=("Consolas", 16, "bold"), 
                 bg=CARD_BG, fg=ERROR_RED).pack(pady=(20, 5))
                 
        tk.Label(guide, text="HOW TO NEUTRALIZE SUSPICIOUS PROCESSES", font=("Arial", 9), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 20))
                 
        frame = tk.Frame(guide, bg="#111", bd=1, highlightbackground=ERROR_RED, highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        text = tk.Text(frame, bg="#050505", fg=ACCENT_COLOR, font=("Consolas", 10), wrap="word", relief="flat", bd=10)
        text.pack(fill="both", expand=True)
        
        guide_text = (
            "1. IDENTIFY THE THREAT\n"
            "   Locate the PID (Process ID) of the suspicious process in the port scan log.\n\n"
            "2. OPEN TERMINAL WITH ELEVATED PRIVILEGES\n"
            "   Press WIN + X, select 'Windows PowerShell (Admin)' or 'Command Prompt (Admin)'.\n\n"
            "3. EXECUTE TERMINATION COMMAND\n"
            "   Use the 'taskkill' command followed by the targeted PID.\n"
            "   Example: taskkill /F /PID <PID_NUMBER>\n\n"
            "   Alternatively, open Task Manager (Ctrl+Shift+Esc), go to the Details tab,\n"
            "   find the PID, right-click, and select 'End task'.\n\n"
            "4. VERIFY NEUTRALIZATION\n"
            "   Re-run the CERBERUS port sweep to ensure the port has been secured."
        )
        
        text.insert("1.0", guide_text)
        text.config(state="disabled")

    def log_msg(self, message, color=TERMINAL_GREEN):
        self.after(0, lambda: self._do_log_msg(message, color))

    def _do_log_msg(self, message, color):
        self.terminal.insert(tk.END, f">> {message}")
        self.terminal.itemconfig(tk.END, {'fg': color})
        self.terminal.see(tk.END)

    def set_status(self, text):
        self.after(0, lambda: self.status_var.set(text))

    def change_btn_state(self, state, text="SCAN LOCAL PORTS"):
        self.after(0, lambda: self._do_change_btn_state(state, text))
        
    def _do_change_btn_state(self, state, text):
        self.scan_btn.config(state=state, text=text)

    # --- PORT SCANNING & FORENSICS LOGIC ---

    def get_owner(self, port):
        """Identifies which process is using the found port."""
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.laddr.port == port:
                    if conn.pid:
                        try:
                            proc = psutil.Process(conn.pid)
                            return f"{proc.name()} (PID: {conn.pid})"
                        except psutil.NoSuchProcess:
                            pass
            return "Unknown Service"
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            return "Access Restricted"
        except Exception:
            return "Internal Lookup Error"

    def start_scan_thread(self):
        if self.is_scanning:
            return
            
        self.is_scanning = True
        self.terminal.delete(0, tk.END)
        self.set_status("STATUS: SCANNING PORTS 1-65535...")
        self.change_btn_state(tk.DISABLED, "SCANNING...")
        threading.Thread(target=self.scan_all_ports, daemon=True).start()

    def check_port(self, port):
        """Attempts to connect to a specific port to check if it's open."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.1) # Faster timeout for local scans
            result = s.connect_ex(('127.0.0.1', port))
            if result == 0:
                return port
        return None

    def scan_all_ports(self):
        self.log_msg("Initiating 65k Concurrent Port Sweep...", "#999")
        
        open_ports = []
        risky_found = 0
        
        try:
            # Using ThreadPoolExecutor for high-speed concurrent connection testing
            with concurrent.futures.ThreadPoolExecutor(max_workers=200) as executor:
                # Submit all 65535 ports to the executor
                future_to_port = {executor.submit(self.check_port, port): port for port in range(1, 65536)}
                
                # Process results as they concurrently finish
                for idx, future in enumerate(concurrent.futures.as_completed(future_to_port)):
                    port = future.result()
                    
                    if port:
                        open_ports.append(port)
                        owner = self.get_owner(port) # Forensics lookup
                        
                        if port in RISKY_PORTS:
                            service = RISKY_PORTS[port]
                            self.log_msg(f"CRITICAL: Port {port} [{service}] -> {owner}", ERROR_RED)
                            risky_found += 1
                        else:
                            self.log_msg(f"OPEN: Port {port} -> {owner}", SAFE_BLUE)
                            
                    # Update status periodically
                    if idx % 5000 == 0:
                        self.set_status(f"STATUS: SCANNED {idx}/65535...")

            self.log_msg("-" * 50, "#444")
            self.log_msg(f"Sweep Complete. Total Open Ports: {len(open_ports)}", ACCENT_COLOR)
            
            if risky_found > 0:
                self.log_msg(f"WARNING: {risky_found} KNOWN EXPOSURES DETECTED!", ERROR_RED)
                self.set_status("STATUS: BREACH POTENTIAL DETECTED")
                # Auto-open remediation guide if threats are found
                self.after(500, self.show_remediation_guide)
            else:
                self.log_msg("SYSTEM SECURE. No critical exposures found.", TERMINAL_GREEN)
                self.set_status("STATUS: SECURE")
                
        except Exception as e:
            self.log_msg(f"System Error during scan: {str(e)}", ERROR_RED)
            self.set_status("STATUS: ERROR")
            
        finally:
            self.is_scanning = False
            self.change_btn_state(tk.NORMAL)

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    app = PortScannerUI(root)
    app.mainloop()
