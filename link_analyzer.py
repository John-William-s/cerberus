import tkinter as tk
import pickle
import threading
import time
import os
from PIL import Image, ImageTk

# --- CERBERUS THEME CONFIG ---
BG_COLOR = "#000000"
ACCENT_COLOR = "#fcc200"  # Gold
CARD_BG = "#0a0a0a"       # Darker Card Background
TERMINAL_GREEN = "#28a745"
ERROR_RED = "#cf2e2e"
SAFE_BLUE = "#007BFF"

class LinkAnalyzerUI(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("CERBERUS // URL ANALYSIS NODE")
        # Width 825px, Height 900px to match the Email Scanner dimensions
        self.geometry("825x900")
        self.resizable(False, False)
        
        self.model = None
        self.vectorizer = None
        
        self.center_window(825, 900)
        self.setup_canvas()
        self.build_ui()
        
        # Load AI Models in background
        threading.Thread(target=self.load_models).start()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def setup_canvas(self):
        """Sets up the Dashwall background layer."""
        self.canvas = tk.Canvas(self, width=825, height=900, highlightthickness=0, bg=BG_COLOR)
        self.canvas.pack(fill="both", expand=True)
        try:
            if os.path.exists("Dashwall.png"):
                bg_img = Image.open("Dashwall.png").resize((825, 900), Image.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(bg_img)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception as e:
            print(f"Wallpaper Error: {e}")

    def build_ui(self):
        """Builds the UI with the Central Card Layout."""
        
        # --- THE CARD (Container) ---
        # Center Y=580, Width=665px, Height=460px (Shorter since it's just a single line URL input)
        card_frame = tk.Frame(self, bg=CARD_BG, bd=1, highlightthickness=1, highlightbackground=ACCENT_COLOR)
        self.canvas.create_window(412, 580, window=card_frame, width=665, height=460)

        # --- HEADER (Inside Card) ---
        tk.Label(card_frame, text="MALICIOUS LINK DETECTOR", font=("Consolas", 18, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(25, 2))

        tk.Label(card_frame, text="AI-POWERED HEURISTIC SCANNING ENGINE", font=("Arial", 8), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 20))

        # --- URL INPUT (Inside Card) ---
        tk.Label(card_frame, text="ENTER SUSPICIOUS URL", font=("Arial", 9, "bold"), 
                 bg=CARD_BG, fg="#aaa").pack(pady=(5, 5))
        
        self.url_entry = tk.Entry(card_frame, font=("Consolas", 11), bg="#151515", fg="white", 
                                  insertbackground="white", relief="flat", width=65, justify='center')
        self.url_entry.pack(ipady=8, pady=(0, 15))

        # --- TERMINAL LOG (The "Green Text" Screen) ---
        tk.Label(card_frame, text="ANALYSIS LOG", font=("Arial", 8, "bold"), 
                 bg=CARD_BG, fg="#444").pack(pady=(5, 2))

        term_frame = tk.Frame(card_frame, bg="#333", bd=1)
        term_frame.pack(fill="x", padx=40)
        
        self.terminal = tk.Listbox(term_frame, font=("Consolas", 9), bg="#050505", fg=TERMINAL_GREEN,
                                   height=6, relief="flat", highlightthickness=0)
        self.terminal.pack(fill="both", expand=True)
        self.log_msg("Initializing Neural Engine...", TERMINAL_GREEN)

        # --- ACTION BUTTON ---
        btn_container = tk.Frame(card_frame, bg=CARD_BG)
        btn_container.pack(pady=20)

        self.create_card_button(btn_container, "INITIATE SCAN", self.start_scan_thread, TERMINAL_GREEN)

        # --- STATUS FOOTER (Outside Card) ---
        self.status_var = tk.StringVar(value="STATUS: IDLE")
        status_lbl = tk.Label(self, textvariable=self.status_var, font=("Consolas", 9), bg="#000", fg="#666")
        self.canvas.create_window(412, 870, window=status_lbl)

    def create_card_button(self, parent, text, command, color):
        """Helper to create themed buttons."""
        border_frame = tk.Frame(parent, bg=color, bd=0)
        border_frame.pack()
        
        btn = tk.Button(border_frame, text=text, font=("Arial", 10, "bold"), 
                        bg="black", fg="white", width=25, pady=8,
                        relief="flat", bd=0, activebackground="#222", 
                        cursor="hand2", command=command)
        btn.pack(padx=1, pady=1)

    def log_msg(self, message, color=TERMINAL_GREEN):
        """Updates the terminal listbox."""
        self.terminal.insert(tk.END, f">> {message}")
        self.terminal.itemconfig(tk.END, {'fg': color})
        self.terminal.see(tk.END)

    # --- LOGIC ---

    def load_models(self):
        """Loads the vectorizer and model in the background."""
        try:
            time.sleep(1) # Simulate boot sequence
            if os.path.exists("link_vectorizer.pkl"):
                with open("link_vectorizer.pkl", "rb") as f:
                    self.vectorizer = pickle.load(f)
                self.log_msg("Vectorizer Loaded.", ACCENT_COLOR)
            else:
                self.log_msg("ERROR: Vectorizer Not Found.", ERROR_RED)

            if os.path.exists("link_model.pkl"):
                with open("link_model.pkl", "rb") as f:
                    self.model = pickle.load(f)
                self.log_msg("AI Model Loaded. System Ready.", ACCENT_COLOR)
            else:
                self.log_msg("ERROR: Model Not Found.", ERROR_RED)

        except Exception as e:
            self.log_msg(f"Load Error: {str(e)}", ERROR_RED)

    def start_scan_thread(self):
        threading.Thread(target=self.scan_link).start()

    def scan_link(self):
        url = self.url_entry.get().strip()
        if not url:
            self.log_msg("Input Error: No URL provided.", ERROR_RED)
            return

        if not self.model or not self.vectorizer:
            self.log_msg("System Error: AI Models not loaded.", ERROR_RED)
            return

        self.log_msg(f"Scanning: {url[:30]}...", ACCENT_COLOR)
        time.sleep(0.5)
        
        try:
            # 1. Vectorize
            vectorized_url = self.vectorizer.transform([url])
            
            # 2. Predict
            self.log_msg("Running Heuristic Analysis...")
            time.sleep(0.5)
            prediction = self.model.predict(vectorized_url)
            
            # 3. Handle SecureAI Specific Output Categories
            result = str(prediction[0]).lower() 

            if result == 'benign':
                self.log_msg("ANALYSIS COMPLETE.", TERMINAL_GREEN)
                self.log_msg("VERDICT: LINK IS BENIGN (SAFE)", SAFE_BLUE)
                self.status_var.set("STATUS: SECURE")
            
            elif result in ['phishing', 'malware', 'defacement']:
                self.log_msg("!!! THREAT DETECTED !!!", ERROR_RED)
                self.log_msg(f"VERDICT: {result.upper()} DETECTED", ERROR_RED)
                self.status_var.set("STATUS: THREAT DETECTED")
            
            else:
                # Fallback for unexpected model outputs
                self.log_msg(f"VERDICT: {result.upper()}", ACCENT_COLOR)
                
        except Exception as e:
            self.log_msg(f"Analysis Failed: {str(e)}", ERROR_RED)

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    app = LinkAnalyzerUI(root)
    app.mainloop()