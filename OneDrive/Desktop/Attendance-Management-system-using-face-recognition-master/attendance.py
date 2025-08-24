import tkinter as tk
from tkinter import *
from PIL import Image, ImageTk
import time
import pyttsx3
import os

# Import your project modules (make sure these files exist)
import show_attendance
import takeImage
import trainImage
import automaticAttedance

# Initialize speech engine globally
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Adjust speaking rate if you like

def text_to_speech(user_text):
    global engine
    engine.say(user_text)
    engine.runAndWait()

# --- Global Paths (adjust as per your project structure) ---
haarcasecade_path = "haarcascade_frontalface_default.xml"
trainimagelabel_path = "./TrainingImageLabel/Trainner.yml"
trainimage_path = "TrainingImage"
if not os.path.exists(trainimage_path):
    os.makedirs(trainimage_path)
studentdetail_path = "./StudentDetails/studentdetails.csv"
attendance_path = "Attendance"

# --- Color Palette ---
PRIMARY_BG = "#212F3C"
SECONDARY_BG = "#2C3E50"
ACCENT_COLOR = "#D4AC0D"
TEXT_COLOR = "#FDFEFE"
ERROR_COLOR = "red"
SUCCESS_COLOR = "#2ECC71"

# --- Main Window Setup ---
window = Tk()
window.title("CLASS VISION - Smart Attendance System")
window.geometry("1280x720")
window.resizable(0, 0)
window.configure(background=PRIMARY_BG)

# --- Error Pop-up ---
def del_sc1():
    sc1.destroy()

def err_screen(message_text="Enrollment & Name required!!!"):
    global sc1
    sc1 = Toplevel(window)
    sc1.geometry("400x150")
    sc1.title("Warning!")
    sc1.configure(background=SECONDARY_BG)
    sc1.resizable(0, 0)

    Label(
        sc1,
        text=message_text,
        fg=TEXT_COLOR,
        bg=SECONDARY_BG,
        font=("Verdana", 14, "bold"),
        wraplength=380,
    ).pack(pady=15, padx=10)

    Button(
        sc1,
        text="OK",
        command=del_sc1,
        fg=TEXT_COLOR,
        bg=ACCENT_COLOR,
        width=10,
        height=1,
        activebackground="#A98A0A",
        font=("Verdana", 14, "bold"),
        relief=FLAT,
    ).pack(pady=5)

# Entry validation for digits only
def testVal(inStr, acttyp):
    if acttyp == "1":  # insert
        if not inStr.isdigit():
            return False
    return True

# --- Wrapper Functions to Launch Module UIs ---
def TakeImageUI():
    takeImage.TakeImageUI(
        window,
        haarcasecade_path,
        trainimage_path,
        studentdetail_path,
        text_to_speech,
        err_screen
    )

def TrainImageUI():
    trainImage.TrainImage(
        haarcasecade_path,
        trainimage_path,
        trainimagelabel_path,
        main_notification_label,
        text_to_speech,
        err_screen
    )

def automatic_attendance_wrapper():
    automaticAttedance.subjectChoose(text_to_speech)

def view_attendance_wrapper():
    show_attendance.subjectchoose(text_to_speech)

def quit_application():
    window.destroy()

# --- UI Elements ---

header_frame = Frame(window, bg=SECONDARY_BG, relief=RIDGE, bd=10)
header_frame.pack(fill=X, pady=(0, 20))

# Logo (optional)
try:
    logo_img = Image.open("UI_Image/0001.png")
    logo_img = logo_img.resize((80, 80), Image.LANCZOS)
    logo_tk = ImageTk.PhotoImage(logo_img)
    logo_label = Label(header_frame, image=logo_tk, bg=SECONDARY_BG)
    logo_label.pack(side=LEFT, padx=20, pady=5)
except FileNotFoundError:
    print("Warning: UI_Image/0001.png not found. Skipping logo display.")
    logo_tk = None

main_title = Label(
    header_frame,
    text="CLASS VISION - SMART ATTENDANCE SYSTEM",
    bg=SECONDARY_BG,
    fg=TEXT_COLOR,
    font=("Verdana", 24, "bold"),
    padx=20,
    pady=10
)
main_title.pack(side=LEFT, expand=True, fill=X)

welcome_message = Label(
    window,
    text="Welcome to Your Intelligent Attendance Solution!",
    bg=PRIMARY_BG,
    fg=ACCENT_COLOR,
    font=("Verdana", 28, "bold"),
    pady=20
)
welcome_message.pack()

main_notification_label = Label(
    window,
    text="Please choose an option to begin.",
    bg=SECONDARY_BG,
    fg=TEXT_COLOR,
    width=60,
    height=2,
    font=("Verdana", 14, "italic"),
    relief=FLAT,
    bd=5,
    wraplength=600
)
main_notification_label.pack(pady=20)

button_frame = Frame(window, bg=PRIMARY_BG)
button_frame.pack(pady=10)

btn_register = Button(
    button_frame,
    text="Register New Student",
    command=TakeImageUI,
    bd=7,
    font=("Verdana", 15, "bold"),
    bg=ACCENT_COLOR,
    fg=PRIMARY_BG,
    height=2,
    width=25,
    relief=GROOVE,
    activebackground="#A98A0A",
    activeforeground=TEXT_COLOR
)
btn_register.grid(row=0, column=0, padx=20, pady=15)

btn_train = Button(
    button_frame,
    text="Train Attendance Model",
    command=TrainImageUI,
    bd=7,
    font=("Verdana", 15, "bold"),
    bg=ACCENT_COLOR,
    fg=PRIMARY_BG,
    height=2,
    width=25,
    relief=GROOVE,
    activebackground="#A98A0A",
    activeforeground=TEXT_COLOR
)
btn_train.grid(row=0, column=1, padx=20, pady=15)

btn_take_attendance = Button(
    button_frame,
    text="Take Daily Attendance",
    command=automatic_attendance_wrapper,
    bd=7,
    font=("Verdana", 15, "bold"),
    bg=ACCENT_COLOR,
    fg=PRIMARY_BG,
    height=2,
    width=25,
    relief=GROOVE,
    activebackground="#A98A0A",
    activeforeground=TEXT_COLOR
)
btn_take_attendance.grid(row=1, column=0, padx=20, pady=15)

btn_view_attendance = Button(
    button_frame,
    text="View Attendance Records",
    command=view_attendance_wrapper,
    bd=7,
    font=("Verdana", 15, "bold"),
    bg=ACCENT_COLOR,
    fg=PRIMARY_BG,
    height=2,
    width=25,
    relief=GROOVE,
    activebackground="#A98A0A",
    activeforeground=TEXT_COLOR
)
btn_view_attendance.grid(row=1, column=1, padx=20, pady=15)

btn_exit = Button(
    window,
    text="EXIT Application",
    command=quit_application,
    bd=7,
    font=("Verdana", 15, "bold"),
    bg=SECONDARY_BG,
    fg=TEXT_COLOR,
    height=2,
    width=20,
    relief=FLAT,
    activebackground=PRIMARY_BG,
    activeforeground=ACCENT_COLOR
)
btn_exit.pack(pady=30)

# Time and Date display at bottom-right
def update_time():
    time_string = time.strftime("%H:%M:%S")
    date_string = time.strftime("%d %b, %Y")
    time_date_label.config(text=f"{date_string}\n{time_string}")
    window.after(1000, update_time)

time_date_label = Label(
    window,
    font=("Verdana", 12, "bold"),
    bg=PRIMARY_BG,
    fg=TEXT_COLOR,
)
time_date_label.place(relx=0.98, rely=0.98, anchor=SE)
update_time()

window.mainloop()
