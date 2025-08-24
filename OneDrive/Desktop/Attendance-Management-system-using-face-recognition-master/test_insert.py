import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute('INSERT OR IGNORE INTO students (roll_number, name) VALUES (?, ?)', ("1597", "Hello"))
cursor.execute('INSERT INTO attendance (roll_number, date, time, status) VALUES (?, ?, ?, ?)', ("1597", "2025-08-16", "08:15:00", "Present"))

conn.commit()
conn.close()
