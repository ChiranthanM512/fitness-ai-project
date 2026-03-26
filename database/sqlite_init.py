import sqlite3
import os

def init_sqlite_db():
    """ Initializes a local SQLite database with RBAC support. """
    db_path = 'fitness_db.sqlite'
    if not os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Unified Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                name TEXT NOT NULL,
                age INTEGER,
                weight REAL,
                height REAL,
                target_weight REAL,
                start_weight REAL DEFAULT 0,
                membership_status TEXT DEFAULT 'Inactive',
                plan_type TEXT DEFAULT 'None',
                expiry_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trainers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                name TEXT NOT NULL,
                specialization TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        # Class Booking System
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trainer_id INTEGER,
                class_name TEXT NOT NULL,
                schedule TEXT,
                capacity INTEGER DEFAULT 10,
                FOREIGN KEY (trainer_id) REFERENCES trainers(id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                class_id INTEGER,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (class_id) REFERENCES classes(id),
                UNIQUE(user_id, class_id)
            )
        ''')
        
        # Seed RBAC Accounts
        users = [
            ('admin', 'admin123', 'Admin'),
            ('trainer', 'trainer123', 'Trainer'),
            ('member', 'member123', 'Member')
        ]
        cursor.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users)
        
        # Seed Profiles
        cursor.execute("INSERT INTO members (user_id, name, age, weight, height, target_weight, membership_status) VALUES (3, 'Demo Member', 25, 80.0, 175.0, 75.0, 'Inactive')")
        cursor.execute("INSERT INTO trainers (user_id, name, specialization) VALUES (2, 'Demo Trainer', 'Bodybuilding')")
        
        # Seed Classes (trainer_id=1 refers to the first trainer 'Demo Trainer')
        classes = [
            (1, 'Yoga & Mindfulness', 'Mon, Wed, Fri | 7:00 AM', 10),
            (1, 'HIIT Blast', 'Tue, Thu | 6:00 PM', 15),
            (1, 'Strength Training', 'Sat | 10:00 AM', 8)
        ]
        cursor.executemany("INSERT INTO classes (trainer_id, class_name, schedule, capacity) VALUES (?, ?, ?, ?)", classes)
        
        conn.commit()
        conn.close()
        print(f"Advanced SQLite database initialized at {db_path}")

if __name__ == "__main__":
    init_sqlite_db()
