import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import db_helper
import time
import subprocess
import sys
import os
import threading  # <--- Crucial for preventing crashes

# --- IMPORT SCANNER ---
try:
    import fingerprint_scanner
    HARDWARE_AVAILABLE = True
except ImportError:
    HARDWARE_AVAILABLE = False

# --- Theme Configuration ---
BG_COLOR = "#000000"
CARD_BG = "#1e1e1e"
ACCENT_COLOR = "#fcc200"
ERROR_COLOR = "#cf2e2e"

class LoginSystem(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CERBERUS // SECURITY GATEWAY")
        self.geometry("500x700")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)
        
        self.center_window(500, 700)
        self.load_assets()
        
        self.login_frame = None
        self.fingerprint_frame = None
        
        self.show_password_screen()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def load_assets(self):
        try:
            img = Image.open("logo.png").resize((500, 275), Image.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img)
            
            sq_img = Image.open("logosq.png").resize((200, 200), Image.LANCZOS)
            self.fp_icon = ImageTk.PhotoImage(sq_img)
        except Exception as e:
            messagebox.showerror("Asset Error", f"Missing assets: {e}")
            self.destroy()

    # ================= STEP 1: PASSWORD SCREEN =================
    def show_password_screen(self):
        if self.fingerprint_frame:
            self.fingerprint_frame.pack_forget()

        self.login_frame = tk.Frame(self, bg=BG_COLOR)
        self.login_frame.pack(fill="both", expand=True)

        tk.Label(self.login_frame, image=self.logo_img, bg=BG_COLOR).pack(pady=(40, 10))
        
        last_login = db_helper.get_last_login("admin") 
        self.status_lbl = tk.Label(self.login_frame, text=f"LAST ACCESS: {last_login}", font=("Consolas", 10), fg="#555555", bg=BG_COLOR)
        self.status_lbl.pack(pady=(0, 30))

        card = tk.Frame(self.login_frame, bg=CARD_BG, padx=25, pady=25)
        card.pack(fill="x", padx=50)

        tk.Label(card, text="IDENTITY", font=("Arial", 9, "bold"), fg=ACCENT_COLOR, bg=CARD_BG).pack(anchor="w")
        self.user_entry = tk.Entry(card, font=("Arial", 12), bg="#333", fg="white", relief="flat", insertbackground="white")
        self.user_entry.pack(fill="x", pady=(5, 15), ipady=8)
        self.user_entry.insert(0, "william") 

        tk.Label(card, text="PASSPHRASE", font=("Arial", 9, "bold"), fg=ACCENT_COLOR, bg=CARD_BG).pack(anchor="w")
        self.pass_entry = tk.Entry(card, show="•", font=("Arial", 12), bg="#333", fg="white", relief="flat", insertbackground="white")
        self.pass_entry.pack(fill="x", pady=(5, 20), ipady=8)

        self.verify_btn = tk.Button(card, text="VERIFY IDENTITY", font=("Arial", 10, "bold"), bg=ACCENT_COLOR, fg="black", relief="flat", command=self.verify_step_1)
        self.verify_btn.pack(fill="x", ipady=10)

    def verify_step_1(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if db_helper.validate_login(username, password):
            self.current_user = username 
            self.login_frame.pack_forget()
            self.show_fingerprint_screen()
        else:
            self.handle_failure(username, "Password Invalid")

    # ================= STEP 2: FINGERPRINT SCREEN =================
    def show_fingerprint_screen(self):
        self.fingerprint_frame = tk.Frame(self, bg=BG_COLOR)
        self.fingerprint_frame.pack(fill="both", expand=True)

        tk.Label(self.fingerprint_frame, text="MULTI-FACTOR AUTHENTICATION", font=("Arial", 14, "bold"), fg=ACCENT_COLOR, bg=BG_COLOR).pack(pady=(80, 10))
        tk.Label(self.fingerprint_frame, text="Touch your laptop's fingerprint sensor", font=("Arial", 10), fg="white", bg=BG_COLOR).pack(pady=(0, 40))

        self.fp_btn = tk.Button(self.fingerprint_frame, image=self.fp_icon, bg=BG_COLOR, activebackground=BG_COLOR, relief="flat", borderwidth=0, cursor="hand2", command=self.start_hardware_scan)
        self.fp_btn.pack(pady=20)

        self.step2_status = tk.Label(self.fingerprint_frame, text="Click icon to activate sensor...", font=("Consolas", 10), fg="#555555", bg=BG_COLOR)
        self.step2_status.pack(pady=20)

    def start_hardware_scan(self):
        # 1. Update UI immediately
        self.step2_status.config(text="ACCESSING SENSOR...", fg=ACCENT_COLOR)
        self.fp_btn.config(state="disabled")
        
        # 2. Start the scan in a BACKGROUND THREAD
        # This prevents the "Not Responding" crash
        scan_thread = threading.Thread(target=self.perform_scan_thread)
        scan_thread.daemon = True # Kills thread if app closes
        scan_thread.start()

    def perform_scan_thread(self):
        """Runs inside the background thread."""
        if HARDWARE_AVAILABLE:
            try:
                is_valid, message = fingerprint_scanner.scan_fingerprint()
                
                # Update UI from thread (Use `after` to be safe with Tkinter)
                self.after(0, lambda: self.handle_scan_result(is_valid, message))
            except Exception as e:
                self.after(0, lambda: self.handle_scan_result(False, f"Crash: {e}"))
        else:
            time.sleep(1.5)
            self.after(0, lambda: self.handle_scan_result(True, "Simulation Success"))

    def handle_scan_result(self, is_valid, message):
        """Updates the UI based on the result from the thread."""
        if is_valid:
            self.grant_access()
        else:
            self.step2_status.config(text=message.upper(), fg=ERROR_COLOR)
            self.fp_btn.config(state="normal") # Re-enable button

    # ================= ACCESS LOGIC ======================================================================================================================================================================
    def grant_access(self):
        db_helper.log_event(self.current_user, "LOGIN", "SUCCESS")
        self.step2_status.config(text="ACCESS GRANTED", fg="#28a745")
        self.update()
        time.sleep(1)
        self.destroy()
        try:
            subprocess.Popen([sys.executable, "main_dashboard.py"]) 
        except Exception as e:
            messagebox.showerror("Launch Error", f"Could not find dashboard file.\n{e}")

    def handle_failure(self, username, reason):
        db_helper.log_event(username, "LOGIN", "FAILED")
        if self.login_frame:
            self.status_lbl.config(text="ACCESS DENIED - TERMINATING", fg=ERROR_COLOR)
            self.user_entry.config(state="disabled")
            self.pass_entry.config(state="disabled")
            self.verify_btn.config(state="disabled")
        self.update()
        time.sleep(1.5)
        sys.exit()

if __name__ == "__main__":
    if not os.path.exists(db_helper.DB_NAME):
        messagebox.showinfo("First Run", "Database not found. Please run setup.py first.")
    else:
        app = LoginSystem()
        app.mainloop()