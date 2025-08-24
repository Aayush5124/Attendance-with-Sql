import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("SELECT roll_number, name FROM students")
rows = cursor.fetchall()

print("List of Candidates:")
for row in rows:
    print(f"Enrollment: {row[0]}   Name: {row}")

conn.close()
