import sqlite3

# Connect to database
conn = sqlite3.connect("cerberus.db")
cursor = conn.cursor()

# Get all users
cursor.execute("SELECT username, password_hash FROM users")
users = cursor.fetchall()

print("--- REGISTERED USERS ---")
if not users:
    print("Database is empty! Run setup.py again.")
else:
    for user in users:
        print(f"User: {user[0]}") 
        # We print the hash, not the password, for security
        print(f"Hash: {user[1][:10]}...") 

conn.close()
input("\nPress Enter to exit...")