import tkinter as tk
from tkinter import messagebox
import sqlite3
import datetime

# --- Color Palette (adjust as needed) ---
PRIMARY_BG = "#212F3C"
SECONDARY_BG = "#2C3E50"
ACCENT_COLOR = "#D4AC0D"
TEXT_COLOR = "#FDFEFE"
ERROR_COLOR = "red"
SUCCESS_COLOR = "#2ECC71"

attendance_db_path = "attendance.db"  # Your SQLite database path

def manually_fill():
    sb = tk.Tk()
    sb.iconbitmap("AMS.ico")
    sb.title("Enter subject name...")
    sb.geometry("580x320")
    sb.configure(background=PRIMARY_BG)

    def err_screen_for_subject():
        ec = tk.Tk()
        ec.geometry("300x100")
        ec.iconbitmap("AMS.ico")
        ec.title("Warning!!")
        ec.configure(background=PRIMARY_BG)
        tk.Label(
            ec,
            text="Please enter subject name!!!",
            fg=ERROR_COLOR,
            bg=PRIMARY_BG,
            font=("times", 16, "bold"),
        ).pack()
        tk.Button(
            ec,
            text="OK",
            command=ec.destroy,
            fg=TEXT_COLOR,
            bg=ACCENT_COLOR,
            width=9,
            height=1,
            activebackground=ERROR_COLOR,
            font=("times", 15, "bold"),
        ).place(x=90, y=50)

    def fill_attendance():
        subb = SUB_ENTRY.get().strip()
        if subb == "":
            err_screen_for_subject()
            return

        sb.destroy()
        MFW = tk.Tk()
        MFW.iconbitmap("AMS.ico")
        MFW.title("Manual attendance of " + subb)
        MFW.geometry("880x470")
        MFW.configure(background=PRIMARY_BG)

        def err_screen1():
            errsc2 = tk.Tk()
            errsc2.geometry("330x100")
            errsc2.iconbitmap("AMS.ico")
            errsc2.title("Warning!!")
            errsc2.configure(background=PRIMARY_BG)
            tk.Label(
                errsc2,
                text="Please enter both Student & Enrollment!!!",
                fg=ERROR_COLOR,
                bg=PRIMARY_BG,
                font=("times", 16, "bold"),
            ).pack()
            tk.Button(
                errsc2,
                text="OK",
                command=errsc2.destroy,
                fg=TEXT_COLOR,
                bg=ACCENT_COLOR,
                width=9,
                height=1,
                activebackground=ERROR_COLOR,
                font=("times", 15, "bold"),
            ).place(x=90, y=50)

        def testVal(inStr, acttyp):
            if acttyp == "1":  # insert
                if not inStr.isdigit():
                    return False
            return True

        tk.Label(
            MFW,
            text="Enter Enrollment",
            width=15,
            height=2,
            fg=TEXT_COLOR,
            bg=SECONDARY_BG,
            font=("times", 15, "bold"),
        ).place(x=30, y=100)

        tk.Label(
            MFW,
            text="Enter Student Name",
            width=15,
            height=2,
            fg=TEXT_COLOR,
            bg=SECONDARY_BG,
            font=("times", 15, "bold"),
        ).place(x=30, y=200)

        ENR_ENTRY = tk.Entry(
            MFW,
            width=20,
            validate="key",
            bg=PRIMARY_BG,
            fg=TEXT_COLOR,
            font=("times", 23, "bold"),
        )
        ENR_ENTRY["validatecommand"] = (ENR_ENTRY.register(testVal), "%P", "%d")
        ENR_ENTRY.place(x=290, y=105)

        STUDENT_ENTRY = tk.Entry(
            MFW,
            width=20,
            bg=PRIMARY_BG,
            fg=TEXT_COLOR,
            font=("times", 23, "bold"),
        )
        STUDENT_ENTRY.place(x=290, y=205)

        def remove_enr():
            ENR_ENTRY.delete(0, tk.END)

        def remove_student():
            STUDENT_ENTRY.delete(0, tk.END)

        def enter_data_db():
            ENROLLMENT = ENR_ENTRY.get().strip()
            STUDENT = STUDENT_ENTRY.get().strip()
            if ENROLLMENT == "" or STUDENT == "":
                err_screen1()
                return

            try:
                conn = sqlite3.connect(attendance_db_path)
                cursor = conn.cursor()

                # Insert student if not already present
                cursor.execute(
                    "INSERT OR IGNORE INTO students (roll_number, name) VALUES (?, ?)",
                    (ENROLLMENT, STUDENT),
                )
                conn.commit()

                # Insert attendance record for current datetime with status 'Present'
                now = datetime.datetime.now()
                date = now.strftime("%Y-%m-%d")
                time_str = now.strftime("%H:%M:%S")

                cursor.execute(
                    "INSERT INTO attendance (roll_number, date, time, status) VALUES (?, ?, ?, ?)",
                    (ENROLLMENT, date, time_str, "Present"),
                )
                conn.commit()
                conn.close()

                messagebox.showinfo(
                    "Success",
                    f"Attendance recorded for {STUDENT} ({ENROLLMENT}) on {date}",
                )
                ENR_ENTRY.delete(0, tk.END)
                STUDENT_ENTRY.delete(0, tk.END)
            except Exception as e:
                messagebox.showerror("Database Error", f"Error saving attendance data: {e}")

        Notifi = tk.Label(
            MFW,
            text="",
            bg=SUCCESS_COLOR,
            fg=TEXT_COLOR,
            width=33,
            height=2,
            font=("times", 19, "bold"),
        )
        Notifi.place(x=180, y=380)

        clear_enroll_btn = tk.Button(
            MFW,
            text="Clear",
            command=remove_enr,
            fg=TEXT_COLOR,
            bg=ERROR_COLOR,
            width=10,
            height=1,
            activebackground=ACCENT_COLOR,
            font=("times", 15, "bold"),
        )
        clear_enroll_btn.place(x=690, y=100)

        clear_student_btn = tk.Button(
            MFW,
            text="Clear",
            command=remove_student,
            fg=TEXT_COLOR,
            bg=ERROR_COLOR,
            width=10,
            height=1,
            activebackground=ACCENT_COLOR,
            font=("times", 15, "bold"),
        )
        clear_student_btn.place(x=690, y=200)

        enter_data_btn = tk.Button(
            MFW,
            text="Enter Data",
            command=enter_data_db,
            fg=TEXT_COLOR,
            bg=ACCENT_COLOR,
            width=20,
            height=2,
            activebackground=ERROR_COLOR,
            font=("times", 15, "bold"),
        )
        enter_data_btn.place(x=170, y=300)

        MFW.mainloop()

    SUB = tk.Label(
        sb,
        text="Enter Subject",
        width=15,
        height=2,
        fg=TEXT_COLOR,
        bg=SECONDARY_BG,
        font=("times", 15, "bold"),
    )
    SUB.place(x=30, y=100)

    SUB_ENTRY = tk.Entry(
        sb,
        width=20,
        bg=PRIMARY_BG,
        fg=TEXT_COLOR,
        font=("times", 23, "bold"),
    )
    SUB_ENTRY.place(x=250, y=105)

    fill_manual_attendance = tk.Button(
        sb,
        text="Fill Attendance",
        command=fill_attendance,
        fg=TEXT_COLOR,
        bg=ERROR_COLOR,
        width=20,
        height=2,
        activebackground=ACCENT_COLOR,
        font=("times", 15, "bold"),
    )
    fill_manual_attendance.place(x=250, y=160)

    sb.mainloop()


def fill_attendance():
    manually_fill()
