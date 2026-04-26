import tkinter as tk
from tkinter import filedialog, messagebox
import os
import shutil
import threading
import time
from PIL import Image, ImageTk

# --- CERBERUS THEME CONFIG ---
BG_COLOR = "#000000"
ACCENT_COLOR = "#fcc200"  # Gold
CARD_BG = "#0a0a0a"       # Darker Card Background
TEXT_COLOR = "#ffffff"
TERMINAL_GREEN = "#28a745"
ERROR_RED = "#cf2e2e"

# Extensions Mapping
EXT_MAP = {
    "MUSIC": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "VIDEOS": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "PICTURES": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".svg", ".ico"],
    "FILES": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".zip", ".rar", ".7z", ".exe", ".py", ".csv"]
}

class FileOrganizerUI(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("CERBERUS // ORGANIZATION PROTOCOL")
        # Increased height to 750 to allow the card to sit lower
        self.geometry("800x750") 
        self.resizable(False, False)
        
        self.target_dir = None
        self.center_window(800, 750)
        self.setup_canvas()
        self.build_ui()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def setup_canvas(self):
        """Sets up the Dashwall background layer."""
        self.canvas = tk.Canvas(self, width=800, height=750, highlightthickness=0, bg=BG_COLOR)
        self.canvas.pack(fill="both", expand=True)
        try:
            if os.path.exists("Dashwall.png"):
                bg_img = Image.open("Dashwall.png").resize((800, 750), Image.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(bg_img)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception as e:
            print(f"Wallpaper Error: {e}")

    def build_ui(self):
        """Builds the UI with a Central Card Layout."""
        
        # --- THE CARD (Container) ---
        # MOVED DOWN: Center Y is now 480 (was 420). 
        # This pushes the top edge down to reveal/overlap the logo properly.
        card_frame = tk.Frame(self, bg=CARD_BG, bd=1, highlightthickness=1, highlightbackground=ACCENT_COLOR)
        self.canvas.create_window(400, 480, window=card_frame, width=640, height=450)

        # --- HEADER (Inside Card) ---
        tk.Label(card_frame, text="INTELLIGENT FILE SORTING", font=("Consolas", 18, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(25, 10))

        tk.Label(card_frame, text="SELECT TARGET SECTOR FOR REORGANIZATION", font=("Arial", 8), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 20))

        # --- PATH SELECTION (Inside Card) ---
        self.path_var = tk.StringVar(value="NO SECTOR SELECTED")
        
        path_display = tk.Label(card_frame, textvariable=self.path_var, font=("Consolas", 10),
                                bg="#151515", fg="#aaa", width=65, pady=8, relief="flat")
        path_display.pack(pady=5)

        # Browse Button (Styled)
        self.create_card_button(card_frame, "BROWSE SYSTEM", self.browse_folder, "#333")

        # --- TERMINAL OUTPUT (Inside Card) ---
        tk.Label(card_frame, text="OPERATION LOG", font=("Arial", 9, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(20, 5))
        
        term_frame = tk.Frame(card_frame, bg=ACCENT_COLOR, bd=1) 
        term_frame.pack(fill="x", padx=30)
        
        self.terminal = tk.Listbox(term_frame, font=("Consolas", 8), bg="#050505", fg=TERMINAL_GREEN,
                                   height=6, relief="flat", highlightthickness=0)
        self.terminal.pack(fill="both", expand=True)
        
        self.log_msg("System Ready. Waiting for input...")

        # --- EXECUTE BUTTON (Inside Card) ---
        self.create_card_button(card_frame, "INITIATE PROTOCOL", self.start_organizing_thread, TERMINAL_GREEN, pad_top=20)

        # --- STATUS FOOTER (Outside Card) ---
        # Moved down to Y=725
        self.status_var = tk.StringVar(value="STATUS: IDLE")
        status_lbl = tk.Label(self, textvariable=self.status_var, font=("Consolas", 9), bg="#000", fg="#666")
        self.canvas.create_window(400, 725, window=status_lbl)

    def create_card_button(self, parent, text, command, color, pad_top=10):
        """Helper to create buttons inside the frame."""
        # A frame to create the colored border effect
        btn_border = tk.Frame(parent, bg=color, bd=0)
        btn_border.pack(pady=(pad_top, 0))
        
        btn = tk.Button(btn_border, text=text, font=("Arial", 10, "bold"), 
                        bg="black", fg="white", width=30, pady=8,
                        relief="flat", bd=0, activebackground="#222", 
                        cursor="hand2", command=command)
        btn.pack(padx=1, pady=1)

    def log_msg(self, message, color=TERMINAL_GREEN):
        """Updates the terminal listbox."""
        self.terminal.insert(tk.END, f">> {message}")
        self.terminal.itemconfig(tk.END, {'fg': color})
        self.terminal.see(tk.END)

    def browse_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.target_dir = path
            self.path_var.set(path)
            self.log_msg(f"Target Acquired: {path}")

    def start_organizing_thread(self):
        if not self.target_dir:
            messagebox.showwarning("ERROR", "NO SECTOR SELECTED")
            return
        t = threading.Thread(target=self.run_organization)
        t.start()

    def run_organization(self):
        self.status_var.set("STATUS: PROCESSING...")
        self.log_msg("--- INITIALIZING ---", ACCENT_COLOR)
        
        files_moved = 0
        errors = 0
        
        try:
            # 1. Create Folders
            for folder in ["Music", "Videos", "Pictures", "Files"]:
                folder_path = os.path.join(self.target_dir, folder)
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)

            # 2. Iterate and Move
            files = [f for f in os.listdir(self.target_dir) if os.path.isfile(os.path.join(self.target_dir, f))]
            
            for filename in files:
                _, ext = os.path.splitext(filename)
                ext = ext.lower()
                
                dest_folder = None
                if ext in EXT_MAP["MUSIC"]: dest_folder = "Music"
                elif ext in EXT_MAP["VIDEOS"]: dest_folder = "Videos"
                elif ext in EXT_MAP["PICTURES"]: dest_folder = "Pictures"
                elif ext in EXT_MAP["FILES"]: dest_folder = "Files"
                
                if dest_folder:
                    src = os.path.join(self.target_dir, filename)
                    dst = os.path.join(self.target_dir, dest_folder, filename)
                    try:
                        shutil.move(src, dst)
                        self.log_msg(f"Moved: {filename} -> {dest_folder}")
                        files_moved += 1
                        time.sleep(0.05)
                    except Exception as e:
                        self.log_msg(f"Error: {str(e)}", ERROR_RED)
                        errors += 1
            
            self.log_msg("--- COMPLETE ---", ACCENT_COLOR)
            self.status_var.set("STATUS: COMPLETED")
            messagebox.showinfo("SUCCESS", f"Organization Complete.\nMoved {files_moved} files.")
            
        except Exception as e:
            self.log_msg(f"FAILURE: {str(e)}", ERROR_RED)
            self.status_var.set("STATUS: ERROR")

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    app = FileOrganizerUI(root)
    app.mainloop()