# database.py
import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), "gym.db")

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Allow query results to be accessed by column name
    return conn

def init_db():
    """Initialize database tables"""
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_password:
        raise RuntimeError("Set ADMIN_PASSWORD in backend/.env")
    conn = get_db()
    cursor = conn.cursor()
    
    # Members table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            face_id TEXT,           -- Tencent Cloud Face ID (returned after upload)
            face_url TEXT,          -- Face photo storage URL
            membership_expire DATE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check-in records table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            checkin_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    ''')
    
    # Admins table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    # Demo inventory defaults to 20 units with half in use. Staff can update it later.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipment_status (
            slug TEXT PRIMARY KEY,
            total_units INTEGER,
            in_use_units INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT,
            CHECK (total_units IS NULL OR total_units >= 0),
            CHECK (in_use_units >= 0)
        )
    ''')
    from equipment_catalog import EQUIPMENT
    cursor.executemany(
        "INSERT OR IGNORE INTO equipment_status (slug, total_units, in_use_units) VALUES (?, 20, 10)",
        [(item[0],) for item in EQUIPMENT],
    )

    # Area counts are demonstration data until staff supplies actual readings.
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS zone_status (
            slug TEXT PRIMARY KEY,
            people INTEGER NOT NULL,
            capacity INTEGER NOT NULL,
            updated_at TEXT,
            CHECK (people >= 0),
            CHECK (capacity > 0)
        )
    ''')
    cursor.executemany(
        "INSERT OR IGNORE INTO zone_status (slug, people, capacity) VALUES (?, ?, ?)",
        [
            ("cardio", 12, 35), ("strength", 22, 45), ("free-weights", 18, 25),
            ("studio", 6, 24), ("functional", 9, 20), ("assessment", 2, 6),
            ("recovery", 4, 12), ("showers", 5, 14), ("changing", 8, 18),
            ("cafe", 6, 16), ("nutrition", 3, 10), ("reception", 4, 12),
        ],
    )

    # The administrator password must be supplied outside source control.
    password_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    cursor.execute(
        "INSERT INTO admins (username, password_hash) VALUES (?, ?) "
        "ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash",
        (os.getenv("ADMIN_USERNAME", "admin"), password_hash),
    )

    conn.commit()
    conn.close()
    print("Database initialization complete!")

if __name__ == "__main__":
    init_db()
