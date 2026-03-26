import sqlite3
import os

db_path = 'c:\\Users\\chira\\Downloads\\fitness_project\\fitness_db.sqlite'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    try:
        # Rename column specialization to specialty
        conn.execute("ALTER TABLE trainers RENAME COLUMN specialization TO specialty")
        conn.commit()
        print("Column renamed successfully.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()
else:
    print("Database not found.")
