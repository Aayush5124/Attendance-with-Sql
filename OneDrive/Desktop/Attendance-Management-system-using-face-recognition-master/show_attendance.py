import tkinter as tk
from tkinter import *
import sqlite3
import datetime
from tkinter import messagebox
import pandas as pd

# --- Color Palette (Consistent with main window) ---
PRIMARY_BG = "#212F3C"
SECONDARY_BG = "#2C3E50"
ACCENT_COLOR = "#D4AC0D"
TEXT_COLOR = "#FDFEFE"
ERROR_COLOR = "red"
SUCCESS_COLOR = "#2ECC71"

DB_PATH = "attendance.db"  # Your SQLite database path

def subjectchoose(text_to_speech_func):
    def calculate_attendance():
        sub = tx.get().strip()
        if not sub:
            messagebox.showwarning("Input Error", "Please enter the subject name!")
            text_to_speech_func("Please enter the subject name.")
            return

        current_date = datetime.datetime.now().strftime("%Y-%m-%d")

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            query = '''
                SELECT s.name, s.roll_number, a.date, a.time, a.status
                FROM attendance a
                JOIN students s ON a.roll_number = s.roll_number
                WHERE a.date = ?
                ORDER BY s.name
            '''
            cursor.execute(query, (current_date,))
            records = cursor.fetchall()
            conn.close()

            if not records:
                messagebox.showinfo("No Records", f"No attendance records found for '{sub}' on {current_date}.")
                text_to_speech_func(f"No attendance records found for {sub} today.")
                return

            df = pd.DataFrame(records, columns=["Name", "Roll Number", "Date", "Time", "Status"])

            display_attendance_table(df, sub, current_date)

        except Exception as e:
            messagebox.showerror("Error", f"Could not load attendance data: {e}")
            text_to_speech_func("Error loading attendance data.")

    def display_attendance_table(dataframe, subject_name, date_str):
        attendance_viewer = tk.Toplevel(subject)
        attendance_viewer.title(f"Attendance for {subject_name} on {date_str}")
        attendance_viewer.geometry("800x600")
        attendance_viewer.configure(background=PRIMARY_BG)

        container = tk.Frame(attendance_viewer, bg=PRIMARY_BG)
        container.pack(fill=BOTH, expand=True, padx=10, pady=10)

        canvas = tk.Canvas(container, bg=PRIMARY_BG)
        canvas.pack(side=LEFT, fill=BOTH, expand=True)

        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview, bg=SECONDARY_BG, troughcolor=PRIMARY_BG)
        scrollbar.pack(side=RIGHT, fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        inner_frame = tk.Frame(canvas, bg=PRIMARY_BG)
        canvas.create_window((0, 0), window=inner_frame, anchor="nw")

        # Display column headers
        for col_idx, col_name in enumerate(dataframe.columns):
            header_label = tk.Label(
                inner_frame,
                text=col_name,
                width=15,
                height=1,
                bg=SECONDARY_BG,
                fg=ACCENT_COLOR,
                font=("Verdana", 10, "bold"),
                relief=FLAT,
                padx=5, pady=2
            )
            header_label.grid(row=0, column=col_idx, sticky="nsew")

        # Display data rows
        for row_idx, row_data in dataframe.iterrows():
            for col_idx, cell_data in enumerate(row_data):
                if dataframe.columns[col_idx].lower() == "status":
                    bg_color = SUCCESS_COLOR if str(cell_data).lower() == "present" else ERROR_COLOR
                else:
                    bg_color = PRIMARY_BG
                data_label = tk.Label(
                    inner_frame,
                    text=str(cell_data),
                    width=15,
                    height=1,
                    bg=bg_color,
                    fg=TEXT_COLOR,
                    font=("Verdana", 9),
                    relief=FLAT,
                    padx=5, pady=2
                )
                data_label.grid(row=row_idx + 1, column=col_idx, sticky="nsew")

        for col_idx in range(len(dataframe.columns)):
            inner_frame.grid_columnconfigure(col_idx, weight=1)

        inner_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    # --- GUI setup for subject input ---
    subject = tk.Toplevel()
    subject.title("View Attendance")
    subject.geometry("500x300")
    subject.resizable(0, 0)
    subject.configure(background=PRIMARY_BG)

    header_frame = tk.Frame(subject, bg=SECONDARY_BG, relief=RIDGE, bd=10)
    header_frame.pack(fill=X)

    title_label = tk.Label(
        header_frame,
        text="View Attendance Records",
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        font=("Verdana", 20, "bold"),
        pady=5
    )
    title_label.pack()

    sub_label = tk.Label(
        subject,
        text="Subject Name:",
        width=15,
        height=2,
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        bd=5,
        relief=FLAT,
        font=("Verdana", 12),
    )
    sub_label.place(x=50, y=100)

    global tx
    tx = tk.Entry(
        subject,
        width=20,
        bd=5,
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        relief=GROOVE,
        font=("Verdana", 16, "bold"),
        insertbackground=TEXT_COLOR
    )
    tx.place(x=200, y=100)

    show_btn = tk.Button(
        subject,
        text="Show Attendance",
        command=calculate_attendance,
        bd=7,
        font=("Verdana", 14, "bold"),
        bg=ACCENT_COLOR,
        fg=PRIMARY_BG,
        height=1,
        width=18,
        relief=GROOVE,
        activebackground="#A98A0A",
        activeforeground=TEXT_COLOR
    )
    show_btn.place(x=150, y=200)

    subject.mainloop()
