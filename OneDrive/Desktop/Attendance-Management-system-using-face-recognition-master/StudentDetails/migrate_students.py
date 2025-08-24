import pandas as pd
import sqlite3

df = pd.read_csv("StudentDetails/studentdetails.csv")  # Adjust if needed

conn = sqlite3.connect("attendance.db")

for _, row in df.iterrows():
    conn.execute('INSERT OR IGNORE INTO students (name, roll_number) VALUES (?, ?)', 
                 (row['Name'], row['Roll Number']))  # Use your actual CSV column names

conn.commit()
conn.close()
print("Student migration complete.")
