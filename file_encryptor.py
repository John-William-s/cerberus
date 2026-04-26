import tkinter as tk
from tkinter import filedialog, messagebox
import os
import threading
import time
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import base64
from PIL import Image, ImageTk

# --- CERBERUS THEME CONFIG ---
BG_COLOR = "#000000"
ACCENT_COLOR = "#fcc200"  # Gold
CARD_BG = "#0a0a0a"       # Darker Card Background
TERMINAL_GREEN = "#28a745"
ERROR_RED = "#cf2e2e"
VAULT_DIR = "SecureAI_Vault"

class FileEncryptorUI(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("CERBERUS // ENCRYPTION ENGINE")
        # Reduced height to 720px (Less "Long")
        self.geometry("800x720")
        self.resizable(False, False)
        
        # Ensure vault exists
        if not os.path.exists(VAULT_DIR):
            os.makedirs(VAULT_DIR)

        self.center_window(800, 720)
        self.file_path = None
        
        self.setup_canvas()
        self.build_ui()

    def center_window(self, width, height):
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def setup_canvas(self):
        """Sets up the Dashwall background layer."""
        self.canvas = tk.Canvas(self, width=800, height=720, highlightthickness=0, bg=BG_COLOR)
        self.canvas.pack(fill="both", expand=True)
        try:
            if os.path.exists("Dashwall.png"):
                bg_img = Image.open("Dashwall.png").resize((800, 720), Image.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(bg_img)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        except Exception as e:
            print(f"Wallpaper Error: {e}")

    def build_ui(self):
        """Builds the UI with the Central Card Layout."""
        
        # --- THE CARD (Container) ---
        # Adjusted Position: Center Y=490.
        # Height Reduced to 440px.
        # Top Edge = 490 - 220 = 270px (This pushes it down to clear the logo).
        card_frame = tk.Frame(self, bg=CARD_BG, bd=1, highlightthickness=1, highlightbackground=ACCENT_COLOR)
        self.canvas.create_window(400, 490, window=card_frame, width=640, height=440)

        # --- HEADER (Inside Card) ---
        tk.Label(card_frame, text="CRYPTOGRAPHIC PROTOCOL", font=("Consolas", 18, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(20, 2)) # Reduced padding

        tk.Label(card_frame, text="AES-256 MILITARY GRADE ENCRYPTION", font=("Arial", 8), 
                 bg=CARD_BG, fg="#666").pack(pady=(0, 10))

        # --- FILE SELECTION (Inside Card) ---
        self.file_label_var = tk.StringVar(value="WAITING FOR TARGET...")
        file_display = tk.Label(card_frame, textvariable=self.file_label_var, font=("Consolas", 9),
                                bg="#151515", fg="#aaa", width=65, pady=6, relief="flat")
        file_display.pack(pady=5)
        
        self.create_card_button(card_frame, "SELECT TARGET FILE", self.select_file, "#333")

        # --- PASSPHRASE (Inside Card) ---
        tk.Label(card_frame, text="SECURE PASSPHRASE", font=("Arial", 8, "bold"), 
                 bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(10, 2))
        
        self.pass_entry = tk.Entry(card_frame, show="•", font=("Arial", 12), bg="#222", fg="white", 
                                   insertbackground="white", relief="flat", width=25, justify='center')
        self.pass_entry.pack(ipady=4)

        # --- TERMINAL LOG (The "Green Text" Screen) ---
        term_frame = tk.Frame(card_frame, bg="#333", bd=1)
        term_frame.pack(fill="x", padx=40, pady=(15, 0))
        
        self.terminal = tk.Listbox(term_frame, font=("Consolas", 8), bg="#050505", fg=TERMINAL_GREEN,
                                   height=5, relief="flat", highlightthickness=0)
        self.terminal.pack(fill="both", expand=True)
        self.log_msg("System initialized. Ready.")

        # --- ACTION BUTTONS (Side by Side) ---
        btn_container = tk.Frame(card_frame, bg=CARD_BG)
        btn_container.pack(pady=15)

        # Encrypt Button (Green Theme)
        self.create_card_button(btn_container, "ENCRYPT", self.start_encrypt_thread, TERMINAL_GREEN, side="left", padx=10, width=18)
        
        # Decrypt Button (Blue Theme)
        self.create_card_button(btn_container, "DECRYPT", self.start_decrypt_thread, "#007BFF", side="left", padx=10, width=18)

        # --- STATUS FOOTER (Outside Card) ---
        

    def create_card_button(self, parent, text, command, color, side="top", padx=1, width=22):
        """Helper to create themed buttons."""
        border_frame = tk.Frame(parent, bg=color, bd=0)
        border_frame.pack(side=side, padx=padx, pady=2)
        
        btn = tk.Button(border_frame, text=text, font=("Arial", 9, "bold"), 
                        bg="black", fg="white", width=width, pady=6,
                        relief="flat", bd=0, activebackground="#222", 
                        cursor="hand2", command=command)
        btn.pack(padx=1, pady=1)

    def log_msg(self, message, color=TERMINAL_GREEN):
        """Updates the terminal listbox."""
        self.terminal.insert(tk.END, f">> {message}")
        self.terminal.itemconfig(tk.END, {'fg': color})
        self.terminal.see(tk.END)

    # --- LOGIC ---

    def select_file(self):
        filepath = filedialog.askopenfilename()
        if filepath:
            self.file_path = filepath
            filename = os.path.basename(filepath)
            self.file_label_var.set(filename.upper())
            self.log_msg(f"Target selected: {filename}")

    def derive_key(self, password, salt):
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                         iterations=100000, backend=default_backend())
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))

    # --- THREADED ACTIONS (To animate the log) ---

    def start_encrypt_thread(self):
        threading.Thread(target=self.encrypt_action).start()

    def start_decrypt_thread(self):
        threading.Thread(target=self.decrypt_action).start()

    def encrypt_action(self):
        if not self.file_path:
            self.log_msg("ERROR: No file selected.", ERROR_RED)
            return
        password = self.pass_entry.get()
        if not password:
            self.log_msg("ERROR: Password required.", ERROR_RED)
            return

        self.log_msg("Initializing Protocol...", ACCENT_COLOR)
        time.sleep(0.5)
        
        try:
            with open(self.file_path, 'rb') as f:
                data = f.read()
            
            self.log_msg("Generating Key...")
            salt = os.urandom(16)
            key = self.derive_key(password, salt)
            
            self.log_msg("Encrypting...")
            encrypted = Fernet(key).encrypt(data)
            
            out_path = os.path.join(VAULT_DIR, os.path.basename(self.file_path) + ".enc")
            
            with open(out_path, 'wb') as f:
                f.write(salt + encrypted)
            
            self.log_msg("Purging Original...", ERROR_RED)
            os.remove(self.file_path) 
            
            self.log_msg("SUCCESS: Vaulted.", TERMINAL_GREEN)
            self.file_label_var.set("WAITING FOR TARGET...")
            self.file_path = None
            self.pass_entry.delete(0, tk.END)
            messagebox.showinfo("VAULT UPDATED", "Encryption Complete")
            
        except Exception as e:
            self.log_msg(f"ERROR: {str(e)}", ERROR_RED)

    def decrypt_action(self):
        self.log_msg("Select from Vault...", ACCENT_COLOR)
        target = filedialog.askopenfilename(initialdir=VAULT_DIR, filetypes=[("Encrypted", "*.enc")])
        if not target: 
            self.log_msg("Aborted.")
            return

        password = self.pass_entry.get()
        if not password:
            self.log_msg("ERROR: Password required.", ERROR_RED)
            return

        self.log_msg(f"Target: {os.path.basename(target)}")
        self.log_msg("Deriving Key...")
        time.sleep(0.5)

        try:
            with open(target, 'rb') as f:
                salt, encrypted = f.read(16), f.read()
            
            key = self.derive_key(password, salt)
            
            self.log_msg("Decrypting...")
            decrypted = Fernet(key).decrypt(encrypted)
            
            orig_name = os.path.basename(target).replace(".enc", "")
            save_to = filedialog.asksaveasfilename(initialfile=orig_name)
            
            if save_to:
                with open(save_to, 'wb') as f:
                    f.write(decrypted)
                self.log_msg("SUCCESS: Restored.", TERMINAL_GREEN)
                self.pass_entry.delete(0, tk.END)
                messagebox.showinfo("ACCESS GRANTED", "Decryption Successful")
            else:
                self.log_msg("Cancelled.")
                
        except InvalidToken:
            self.log_msg("ACCESS DENIED", ERROR_RED)
            messagebox.showerror("ACCESS DENIED", "INVALID PASSPHRASE")
        except Exception as e:
            self.log_msg(f"ERROR: {str(e)}", ERROR_RED)

if __name__ == '__main__':
    root = tk.Tk()
    root.withdraw()
    app = FileEncryptorUI(root)
    app.mainloop()