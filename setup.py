import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import db_helper
import os

# --- Theme Constants ---
BG_COLOR = "#000000"
CARD_BG = "#1e1e1e"
ACCENT_COLOR = "#fcc200"
TEXT_COLOR = "#ffffff"
SUCCESS_COLOR = "#28a745"
ERROR_COLOR = "#cf2e2e"

class SetupApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CERBERUS // INITIAL SETUP")
        self.geometry("500x800")
        self.configure(bg=BG_COLOR)
        self.resizable(False, False)

        self.center_window(500, 800)
        
        # Initialize DB ensures tables exist
        db_helper.init_db()

        self.load_assets()
        self.build_ui()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def load_assets(self):
        try:
            if os.path.exists("logo.png"):
                img = Image.open("logo.png").resize((500, 275), Image.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
            else:
                self.logo_img = None
        except Exception as e:
            self.logo_img = None
            print(f"Asset Error: {e}")

    def build_ui(self):
        # Logo Area
        if self.logo_img:
            tk.Label(self, image=self.logo_img, bg=BG_COLOR).pack(pady=(20, 10))
        else:
            tk.Label(self, text="CERBERUS", font=("Arial", 28, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=(40, 10))

        tk.Label(self, text="SYSTEM INITIALIZATION", font=("Consolas", 12), fg="#555555", bg=BG_COLOR).pack(pady=(0, 20))

        # Registration Card 
        card = tk.Frame(self, bg=CARD_BG, padx=30, pady=30)
        card.pack(fill="x", padx=45)

        tk.Label(card, text="ADMIN USERNAME", font=("Arial", 9, "bold"), fg=ACCENT_COLOR, bg=CARD_BG).pack(anchor="w")
        self.user_entry = tk.Entry(card, font=("Arial", 12), bg="#333", fg="white", relief="flat", insertbackground="white")
        self.user_entry.pack(fill="x", pady=(5, 15), ipady=8)

        tk.Label(card, text="ADMIN PASSPHRASE", font=("Arial", 9, "bold"), fg=ACCENT_COLOR, bg=CARD_BG).pack(anchor="w")
        self.pass_entry = tk.Entry(card, show="•", font=("Arial", 12), bg="#333", fg="white", relief="flat", insertbackground="white")
        self.pass_entry.pack(fill="x", pady=(5, 20), ipady=8)

        # Fingerprint Button
        self.fp_btn = tk.Button(card, text="[ REGISTER BIOMETRICS ]", font=("Consolas", 10, "bold"), bg="#333", fg=TEXT_COLOR, relief="flat", activebackground="#444", activeforeground=TEXT_COLOR, command=self.sim_fingerprint)
        self.fp_btn.pack(fill="x", pady=(10, 20), ipady=10)

        # Final Submit Button
        self.submit_btn = tk.Button(card, text="COMPLETE REGISTRATION", font=("Arial", 10, "bold"), bg=ACCENT_COLOR, fg="black", relief="flat", state="disabled", activebackground="#e6b000", command=self.save_user)
        self.submit_btn.pack(fill="x", ipady=10)

        # Status Label Log
        self.status_lbl = tk.Label(self, text="Awaiting admin input...", font=("Consolas", 10), fg="#555555", bg=BG_COLOR)
        self.status_lbl.pack(side="bottom", pady=20)

    def sim_fingerprint(self):
        # Simulate hardware interaction
        self.fp_btn.config(text="SCANNING SENSOR...", fg=ACCENT_COLOR, state="disabled")
        self.status_lbl.config(text="Hardware simulation active...", fg=ACCENT_COLOR)
        self.update()
        self.after(1500, self.finish_scan)

    def finish_scan(self):
        self.fp_btn.config(text="BIOMETRICS CAPTURED", fg=SUCCESS_COLOR, state="disabled")
        self.status_lbl.config(text="Biometric trace mapped securely.", fg=SUCCESS_COLOR)
        self.submit_btn.config(state="normal")

    def save_user(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get().strip()
        
        if u and p:
            if db_helper.register_user(u, p):
                self.status_lbl.config(text="REGISTRATION COMPLETE", fg=SUCCESS_COLOR)
                messagebox.showinfo("Setup Complete", f"Admin '{u}' has been securely registered.\nYou can now launch login.py to access the system.")
                self.destroy()
            else:
                self.status_lbl.config(text="ERROR: User already exists.", fg=ERROR_COLOR)
                messagebox.showerror("Conflict", "An administrator with that username already exists.")
                # Reset for retry
                self.user_entry.delete(0, tk.END)
                self.pass_entry.delete(0, tk.END)
                self.fp_btn.config(text="[ REGISTER BIOMETRICS ]", fg=TEXT_COLOR, state="normal")
                self.submit_btn.config(state="disabled")
        else:
            self.status_lbl.config(text="ERROR: Incomplete data fields.", fg=ERROR_COLOR)
            self.user_entry.config(bg="#552222")
            self.pass_entry.config(bg="#552222")
            # Blink effect for error indication
            self.after(1000, lambda: (self.user_entry.config(bg="#333"), self.pass_entry.config(bg="#333")))

if __name__ == "__main__":
    SetupApp().mainloop()