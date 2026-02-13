import sqlite3
from werkzeug.security import generate_password_hash
import os

DB_FILE = "school.db"
UPLOAD_FOLDER = "uploads"

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Optional: Delete existing DB for a fresh start
# if os.path.exists(DB_FILE):
#     os.remove(DB_FILE)

# Connect to SQLite
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# ------------------- Create Tables -------------------

# Admin table
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# Notice table
cursor.execute("""
CREATE TABLE IF NOT EXISTS notice (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL,
    message TEXT NOT NULL,
    file_path TEXT,
    date_posted DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# ------------------- Create Default Admin -------------------
default_username = "admin"
default_password = "admin123"  # Change this after first login
hashed_password = generate_password_hash(default_password)

cursor.execute("SELECT * FROM admin WHERE username=?", (default_username,))
if cursor.fetchone() is None:
    cursor.execute(
        "INSERT INTO admin (username, password) VALUES (?, ?)",
        (default_username, hashed_password)
    )
    print(f"✅ Default admin created -> username: {default_username}, password: {default_password}")
else:
    print("ℹ️ Admin user already exists.")

# Commit and close
conn.commit()
conn.close()
print("✅ Database setup completed successfully!")
