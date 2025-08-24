import sqlite3

# Create and connect to database file
conn = sqlite3.connect('attendance.db')
conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()

# Students table
cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll_number TEXT NOT NULL UNIQUE
)
''')

# Attendance table
cursor.execute('''
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_number TEXT NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (roll_number) REFERENCES students (roll_number)
)
''')

conn.commit()
conn.close()
