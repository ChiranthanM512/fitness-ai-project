import sqlite3
import os

db_path = 'c:\\Users\\chira\\Downloads\\fitness_project\\fitness_db.sqlite'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.execute("PRAGMA table_info(trainers)")
    cols = cursor.fetchall()
    print("Trainers columns:")
    for col in cols:
        print(f" - {col[1]} ({col[2]})")
    conn.close()
else:
    print("Database not found.")
