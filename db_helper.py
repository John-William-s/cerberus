# db_helper.py
import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "cerberus.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT,
                    has_fingerprint INTEGER DEFAULT 0
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS access_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    event_type TEXT, 
                    status TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    conn.commit()
    conn.close()

def register_user(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # This hash MUST match the login hash exactly
    pass_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        c.execute("INSERT INTO users (username, password_hash, has_fingerprint) VALUES (?, ?, 1)", (username, pass_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def validate_login(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT password_hash FROM users WHERE username=?", (username,))
    data = c.fetchone()
    conn.close()
    
    if data:
        # Re-hash input to compare
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        if input_hash == data[0]:
            return True
    return False

def log_event(username, event_type, status):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO access_logs (username, event_type, status) VALUES (?, ?, ?)", 
              (username, event_type, status))
    conn.commit()
    conn.close()

def get_last_login(username):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""SELECT timestamp FROM access_logs 
                 WHERE username = ? AND event_type = 'LOGIN' AND status = 'SUCCESS' 
                 ORDER BY id DESC LIMIT 1""", (username,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else "First Time Login"