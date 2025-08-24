import tkinter as tk
from tkinter import *
import cv2
import os
import time
import pandas as pd
import datetime
import sqlite3
from tkinter import messagebox

# --- IMPORTANT: DEFINE YOUR FILE PATHS HERE (ensure consistency with attendance.py) ---
haarcasecade_path = "haarcascade_frontalface_default.xml"
trainimagelabel_path = "TrainingImageLabel/Trainner.yml"
attendance_db_path = "attendance.db"  # SQLite DB path
# ------------------------------------------------------------------------------------

# --- Color Palette (Consistent with main window) ---
PRIMARY_BG = "#212F3C"
SECONDARY_BG = "#2C3E50"
ACCENT_COLOR = "#D4AC0D"
TEXT_COLOR = "#FDFEFE"
ERROR_COLOR = "red"
SUCCESS_COLOR = "#2ECC71"

def mark_attendance_db(roll_number, status="Present"):
    conn = sqlite3.connect(attendance_db_path)
    now = datetime.datetime.now()
    date = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM attendance WHERE roll_number=? AND date=?", (roll_number, date))
        record = cur.fetchone()
        if not record:
            conn.execute(
                "INSERT INTO attendance (roll_number, date, time, status) VALUES (?, ?, ?, ?)",
                (roll_number, date, time_str, status),
            )
            conn.commit()
    except Exception as e:
        print(f"DB error saving attendance: {e}")
    finally:
        conn.close()

def subjectChoose(text_to_speech_func):
    def FillAttendance():
        sub = tx.get().strip()
        if not sub:
            t = "Please enter the subject name!"
            Notifica.configure(
                text=t,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=40,
                font=("Verdana", 14, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(t)
            return

        now = time.time()
        future = now + 20  # Webcam will run for 20 seconds

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        try:
            recognizer.read(trainimagelabel_path)
        except Exception as e:
            error_msg = f"ERROR: Model not found. Please train the model. ({e})"
            Notifica.configure(
                text=error_msg,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=60,
                font=("Verdana", 12, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(error_msg)
            return

        facecasCade = cv2.CascadeClassifier(haarcasecade_path)
        if facecasCade.empty():
            error_msg = f"ERROR: Could not load Haar cascade classifier from {haarcasecade_path}. File might be missing or corrupted."
            Notifica.configure(
                text=error_msg,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=70,
                font=("Verdana", 10, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(error_msg)
            return

        try:
            conn = sqlite3.connect(attendance_db_path)
            cur = conn.cursor()
            cur.execute("SELECT roll_number, name FROM students")
            rows = cur.fetchall()
            student_dict = {row[0]: row[1] for row in rows}
            conn.close()
        except Exception as e:
            error_msg = f"ERROR: Could not load student data from database. Error: {e}"
            Notifica.configure(
                text=error_msg,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=70,
                font=("Verdana", 10, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(error_msg)
            return

        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            error_msg = "CRITICAL ERROR: Could not open webcam. Check if it's in use, privacy settings, or drivers."
            Notifica.configure(
                text=error_msg,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=70,
                font=("Verdana", 10, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(error_msg)
            cv2.destroyAllWindows()
            return

        font = cv2.FONT_HERSHEY_SIMPLEX
        recognized_enrollments = set()

        while True:
            ret, im = cam.read()
            if not ret or im is None:
                print("Error: Could not read frame from webcam.")
                break
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            faces = facecasCade.detectMultiScale(gray, 1.2, 5)

            for (x, y, w, h) in faces:
                Id, conf = recognizer.predict(gray[y: y + h, x: x + w])
                if conf < 70:
                    student_name = student_dict.get(Id, "Unknown Student")

                    label_text = f"{Id} - {student_name}"
                    if Id not in recognized_enrollments:
                        recognized_enrollments.add(Id)
                        mark_attendance_db(Id)

                    cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 4)
                    cv2.putText(im, label_text, (x, y - 10), font, 0.8, (0, 255, 0), 2)
                else:
                    cv2.rectangle(im, (x, y), (x + w, y + h), (0, 0, 255), 4)
                    cv2.putText(im, "Unknown", (x, y - 10), font, 0.8, (0, 0, 255), 2)

            if time.time() > future:
                break

            cv2.imshow("Capturing Attendance...", im)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                break

        cam.release()
        cv2.destroyAllWindows()

        m = f"Attendance successfully filled for {sub}!"
        Notifica.configure(
            text=m,
            bg=SUCCESS_COLOR,
            fg=TEXT_COLOR,
            width=40,
            relief=RIDGE,
            bd=5,
            font=("Verdana", 15, "bold"),
        )
        text_to_speech_func(m)
        Notifica.place(x=20, y=250)

    def display_attendance(subject, text_to_speech_func):
        current_date = datetime.datetime.now().strftime("%Y-%m-%d")
        conn = sqlite3.connect(attendance_db_path)
        cursor = conn.cursor()

        try:
            cursor.execute('''
                SELECT s.roll_number, s.name, a.date, a.time, a.status
                FROM attendance a
                JOIN students s ON a.roll_number = s.roll_number
                WHERE a.date = ?
                ORDER BY s.name
            ''', (current_date,))
            records = cursor.fetchall()

            if not records:
                messagebox.showinfo("No Records", f"No attendance records found for '{subject}' on {current_date}.")
                text_to_speech_func(f"No attendance records found for {subject} today.")
                return

            df = pd.DataFrame(records, columns=["Roll Number", "Name", "Date", "Time", "Status"])

            window = tk.Toplevel()
            window.title(f"Attendance Records for {subject} on {current_date}")
            window.geometry("800x600")
            window.configure(background=PRIMARY_BG)

            container = tk.Frame(window, bg=PRIMARY_BG)
            container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            canvas = tk.Canvas(container, bg=PRIMARY_BG)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

            inner_frame = tk.Frame(canvas, bg=PRIMARY_BG)
            canvas.create_window((0,0), window=inner_frame, anchor='nw')

            for col_idx, col_name in enumerate(df.columns):
                tk.Label(inner_frame, text=col_name, bg=SECONDARY_BG, fg=ACCENT_COLOR,
                         font=("Verdana", 10, "bold"), width=15).grid(row=0, column=col_idx)

            for row_idx, row in df.iterrows():
                for col_idx, val in enumerate(row):
                    bg_color = SUCCESS_COLOR if df.columns[col_idx] == "Status" and str(val).lower() == "present" else PRIMARY_BG
                    tk.Label(inner_frame, text=str(val), bg=bg_color, fg=TEXT_COLOR, width=15).grid(row=row_idx+1, column=col_idx)

            window.mainloop()
        except Exception as e:
            messagebox.showerror("Error", f"Could not fetch attendance records: {e}")
            text_to_speech_func(f"Error loading attendance data: {e}")
        finally:
            conn.close()

    def Attf():
        sub = tx.get().strip()
        if not sub:
            t = "Please enter the subject name!"
            Notifica.configure(
                text=t,
                bg=ERROR_COLOR,
                fg=TEXT_COLOR,
                width=40,
                font=("Verdana", 14, "bold"),
            )
            Notifica.place(x=20, y=250)
            text_to_speech_func(t)
            return

        display_attendance(sub, text_to_speech_func)

    subject = tk.Toplevel()
    subject.title("Select Subject")
    subject.geometry("600x400")
    subject.resizable(0, 0)
    subject.configure(background=PRIMARY_BG)

    titl_frame = tk.Frame(subject, bg=SECONDARY_BG, relief=RIDGE, bd=10)
    titl_frame.pack(fill=X)

    titl_label = tk.Label(
        titl_frame,
        text="Enter Subject Details",
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        font=("Verdana", 24, "bold"),
        pady=5,
    )
    titl_label.pack()

    sub_label = tk.Label(
        subject,
        text="Subject Name:",
        width=15,
        height=2,
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        bd=5,
        relief=FLAT,
        font=("Verdana", 14),
    )
    sub_label.place(x=80, y=100)

    tx = tk.Entry(
        subject,
        width=20,
        bd=5,
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        relief=GROOVE,
        font=("Verdana", 18, "bold"),
        insertbackground=TEXT_COLOR,
    )
    tx.place(x=250, y=100)

    Notifica = tk.Label(
        subject,
        text="Enter subject and click 'Fill Attendance'",
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        width=50,
        height=2,
        font=("Verdana", 12, "italic"),
        relief=FLAT,
        bd=5,
        wraplength=500,
    )
    Notifica.place(x=50, y=170)

    btn_fill_attendance = tk.Button(
        subject,
        text="Fill Attendance",
        command=FillAttendance,
        bd=7,
        font=("Verdana", 15, "bold"),
        bg=ACCENT_COLOR,
        fg=PRIMARY_BG,
        height=2,
        width=15,
        relief=GROOVE,
        activebackground="#A98A0A",
        activeforeground=TEXT_COLOR,
    )
    btn_fill_attendance.place(x=100, y=280)

    btn_check_sheets = tk.Button(
        subject,
        text="Check Sheets",
        command=Attf,
        bd=7,
        font=("Verdana", 15, "bold"),
        bg=SECONDARY_BG,
        fg=TEXT_COLOR,
        height=2,
        width=15,
        relief=GROOVE,
        activebackground=PRIMARY_BG,
        activeforeground=ACCENT_COLOR,
    )
    btn_check_sheets.place(x=350, y=280)

    subject.mainloop()
    
