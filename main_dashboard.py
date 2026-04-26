import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import sys
import subprocess
import os

# --- CONFIG ---
BG_COLOR = "#000000"
CARD_BG = "#1e1e1e"
TEXT_COLOR = "#ffffff"
BORDER_COLOR = "#ffd700" 

# Module Theme Colors
THEME_VAULT = {"color": "#007BFF", "icon": "vault.png", "title": "THE VAULT"}
THEME_DETECT = {"color": "#ffc107", "icon": "detector.png", "title": "THE DETECTOR"}
THEME_WATCH = {"color": "#cf2e2e", "icon": "watchdog.png", "title": "THE WATCHDOG"}

class MainDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CERBERUS DEFENSE SUITE")
        self.geometry("950x750") 
        self.resizable(False, False)
        self.center_window(950, 750)

        # --- 1. SETUP THE CANVAS (BACKGROUND LAYER) ---
        try:
            # Ensure 'Dashwall.png' is in the same folder
            img = Image.open("Dashwall.png") 
            img = img.resize((950, 750), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(img)
            
            self.canvas = tk.Canvas(self, width=950, height=750, highlightthickness=0, bg="black")
            self.canvas.pack(fill="both", expand=True)
            self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception as e:
            print(f"Error loading background image: {e}")
            self.canvas = tk.Canvas(self, width=950, height=750, bg="black")
            self.canvas.pack()

        # --- 2. BUILD OVERLAY UI ---
        self.build_overlay_ui()

    def build_overlay_ui(self):
        """Places elements directly on the canvas coordinates."""
        
        # --- LOGO SECTION (Inside the top circuit circle) ---
        try:
            if os.path.exists("logo.jpg"):
                img = Image.open("logo.jpg").convert("RGBA")
                img.thumbnail((180, 180), Image.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                logo_lbl = tk.Label(self, image=self.logo_img, bg=BG_COLOR, bd=0)
                # Pin the logo at (475, 160)
                self.canvas.create_window(475, 160, window=logo_lbl)
        except Exception as e:
            print(f"Error loading logo: {e}")

        # --- DASHBOARD TITLE (Placed just above the cards) ---
        header = tk.Label(self, text="DASHBOARD", font=("Arial", 24, "bold"), 
                          bg=BG_COLOR, fg="#ffffff") 
        # Pin the title at (475, 340)
        self.canvas.create_window(475, 340, window=header)

        # --- CARDS CONTAINER ---
        card_container = tk.Frame(self.canvas, bg=BG_COLOR, bd=0)
        # Pin the container at (475, 520)
        self.canvas.create_window(475, 520, window=card_container)

        self.create_launch_card(card_container, 0, THEME_VAULT, self.open_vault_window)
        self.create_launch_card(card_container, 1, THEME_DETECT, self.open_detector_window)
        self.create_launch_card(card_container, 2, THEME_WATCH, self.open_watchdog_window)
        
        # --- FOOTER ---
        footer_btn = tk.Button(self, text="SHUTDOWN SYSTEM", font=("Arial", 10), 
                               bg="#111", fg="#666", bd=0, command=self.quit)
        self.canvas.create_window(475, 710, window=footer_btn)

    def style_image(self, path, size=(180, 180)):
        """Applies yellow border and radial fade to icons. SIZE INCREASED TO 180x180."""
        try:
            if not os.path.exists(path):
                placeholder = Image.new("RGBA", size, (30, 30, 30, 255))
                return ImageTk.PhotoImage(placeholder)
            
            img = Image.open(path).convert("RGBA").resize(size, Image.LANCZOS)
            final_img = Image.new("RGBA", size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(final_img)
            draw.ellipse((2, 2, size[0]-2, size[1]-2), outline=BORDER_COLOR, width=3)
            
            mask = Image.new("L", size, 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.ellipse((5, 5, size[0]-5, size[1]-5), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(radius=5))
            
            icon_layer = Image.composite(img, Image.new("RGBA", size, (0,0,0,0)), mask)
            final_img = Image.alpha_composite(final_img, icon_layer)
            return ImageTk.PhotoImage(final_img)
        except:
            return None

    def create_launch_card(self, parent, col, theme, command):
        # EXPANDED SIDEWAYS: Increased padx to 40 (was 15)
        card = tk.Frame(parent, bg="#0a0a0a", cursor="hand2", padx=40, pady=20)
        card.grid(row=0, column=col, padx=15, pady=10) # Reduced external padx slightly to fit
        
        def on_click(event): command()

        img = self.style_image(theme["icon"])
        if img:
            lbl = tk.Label(card, image=img, bg="#0a0a0a", bd=0)
            lbl.image = img
            lbl.pack()
            lbl.bind("<Button-1>", on_click)
        
        lbl_text = tk.Label(card, text=theme["title"], font=("Arial", 11, "bold"), 
                            bg="#0a0a0a", fg=theme["color"])
        lbl_text.pack(pady=(10, 0))
        lbl_text.bind("<Button-1>", on_click)
        card.bind("<Button-1>", on_click)

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def open_sub_window(self, theme, tools):
        """
        Final Touch: Minimalist sub-window with Dashwall.png background.
        Buttons are shifted lower to emphasize the wallpaper.
        """
        self.withdraw()
        win = tk.Toplevel(self)
        win.title(theme["title"])
        win.geometry("600x550")
        win.resizable(False, False)
        
        # Center the sub-window relative to the main dashboard
        win.geometry(f"+{self.winfo_x()+175}+{self.winfo_y()+100}")

        # --- 1. SET UP CANVAS FOR BACKGROUND IMAGE ---
        sub_canvas = tk.Canvas(win, width=600, height=550, highlightthickness=0)
        sub_canvas.pack(fill="both", expand=True)

        try:
            # Load and resize Dashwall.png
            bg_img = Image.open("Dashwall.png").resize((600, 550), Image.LANCZOS)
            win.bg_photo = ImageTk.PhotoImage(bg_img) 
            sub_canvas.create_image(0, 0, image=win.bg_photo, anchor="nw")
        except Exception as e:
            sub_canvas.config(bg=BG_COLOR)
            print(f"Error loading background image: {e}")

        # --- 2. CREATE MODULE BUTTONS (LOWERED POSITION) ---
        # Increased y_pos to 250 to move buttons down from the top
        y_pos = 250 
        for btn_text, script in tools:
            # Create the Yellow Border Frame
            border_frame = tk.Frame(win, bg=BORDER_COLOR, bd=0)
            
            # The Black Button
            btn = tk.Button(border_frame, text=btn_text, font=("Arial", 11, "bold"), 
                            bg="black", fg="white", 
                            width=34, pady=12,
                            relief="flat", bd=0,
                            activebackground="#222", 
                            activeforeground=theme["color"],
                            cursor="hand2",
                            command=lambda s=script: self.launch_tool(s))
            btn.pack(padx=2, pady=2) 
            
            # Place onto canvas
            sub_canvas.create_window(300, y_pos, window=border_frame)
            y_pos += 85 # Spacing between buttons

        # --- 3. FOOTER NAVIGATION ---
        # Back button at the very bottom
        back_border = tk.Frame(win, bg="#444", bd=0)
        back_btn = tk.Button(back_border, text="← DASHBOARD", font=("Arial", 10, "bold"), 
                             bg="black", fg="#888", 
                             width=15, pady=5,
                             relief="flat", bd=0,
                             activebackground="#111",
                             command=lambda: self.close_sub_window(win))
        back_btn.pack(padx=1, pady=1)
        
        sub_canvas.create_window(300, 510, window=back_border)

        win.protocol("WM_DELETE_WINDOW", lambda: self.close_sub_window(win))

    def close_sub_window(self, window):
        window.destroy()
        self.deiconify()

    def open_vault_window(self):
        self.open_sub_window(THEME_VAULT, [("File Encryptor (AES-256)", "file_encryptor.py"), ("Intelligent File Organizer", "file_organizer.py")])

    def open_detector_window(self):
        # REMOVED: Scam Call Verifier
        self.open_sub_window(THEME_DETECT, [("Phishing Email Scanner", "phishing_detector.py"), ("Malicious Link Analyzer", "link_analyzer.py")])

    def open_watchdog_window(self):
        # UPDATED: Wi-Fi Intruder Alert & Port Scanner
        self.open_sub_window(THEME_WATCH, [("Wi-Fi Intruder Alert", "wifi_intruder.py"), ("Port Scanner", "port_scanner.py")])

    def launch_tool(self, script_name):
        try: 
            subprocess.Popen([sys.executable, script_name])
        except Exception as e: 
            messagebox.showerror("Error", f"Could not launch {script_name}\n{e}")

if __name__ == "__main__":
    app = MainDashboard()
    app.mainloop()