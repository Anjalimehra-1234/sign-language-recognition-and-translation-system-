#predict.py
# import cv2
# import numpy as np
# from tensorflow.keras.models import load_model
# from cvzone.HandTrackingModule import HandDetector
# import tkinter as tk
# from PIL import Image, ImageTk
# import pyttsx3
# import string
# import time
# from collections import deque
# from tkinter import messagebox
# import sqlite3
# import csv
# from datetime import datetime

# # -------- SETTINGS --------
# IMG_SIZE = 128
# MODEL_PATH = "sign_model.h5"

# # -------- LOAD MODEL --------
# model = load_model(MODEL_PATH)
# labels = list(string.ascii_uppercase)

# # -------- HAND DETECTOR --------
# detector = HandDetector(maxHands=1)

# # -------- TEXT TO SPEECH --------
# engine = pyttsx3.init()
# engine.setProperty('rate', 120)

# # -------- DATABASE SETUP --------
# conn = sqlite3.connect("gesture_data.db")
# cursor = conn.cursor()

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS gestures (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     character TEXT,
#     sentence TEXT,
#     timestamp TEXT
# )
# """)
# conn.commit()

# # -------- GUI --------
# root = tk.Tk()
# root.title("Sign Language To Text Conversion")
# root.geometry("1200x700")

# panel = tk.Label(root)
# panel.place(x=50, y=100, width=400, height=400)

# panel2 = tk.Label(root)
# panel2.place(x=550, y=100, width=400, height=400)

# char_label = tk.Label(root, text="Character: ", font=("Arial", 20))
# char_label.place(x=50, y=520)

# sentence_label = tk.Label(root, text="Sentence: ", font=("Arial", 20))
# sentence_label.place(x=50, y=570)

# sentence = ""

# # -------- CAMERA --------
# cap = cv2.VideoCapture(0)

# # -------- STABILITY VARIABLES --------
# prev_char = ""
# count = 0
# stable_char = ""
# last_added_time = 0
# last_added_char = ""
# pred_queue = deque(maxlen=10)
# last_space_time = 0

# # -------- FUNCTIONS --------
# def speak():
#     engine.say(sentence)
#     engine.runAndWait()

# def clear():
#     global sentence
#     sentence = ""
#     sentence_label.config(text="Sentence: ")

# def exit_app():
#     if messagebox.askokcancel("Exit", "Do you want to exit?"):
#         cap.release()
#         cv2.destroyAllWindows()
#         conn.close()
#         root.destroy()

# def save_to_db(char, sentence):
#     time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#     cursor.execute(
#         "INSERT INTO gestures (character, sentence, timestamp) VALUES (?, ?, ?)",
#         (char, sentence, time_now)
#     )
#     conn.commit()

# def export_csv():
#     cursor.execute("SELECT * FROM gestures")
#     rows = cursor.fetchall()

#     with open("gesture_dataset.csv", "w", newline="") as f:
#         writer = csv.writer(f)
#         writer.writerow(["ID", "Character", "Sentence", "Timestamp"])
#         writer.writerows(rows)

#     print("✅ CSV exported successfully!")

# # -------- BUTTONS --------
# tk.Button(root, text="Speak", command=speak).place(x=900, y=550)
# tk.Button(root, text="Clear", command=clear).place(x=1000, y=550)
# tk.Button(root, text="Exit", command=exit_app).place(x=1100, y=550)
# tk.Button(root, text="Export CSV", command=export_csv).place(x=750, y=550)

# # -------- PREPROCESS --------
# def preprocess(img):
#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#     blur = cv2.GaussianBlur(gray, (5,5), 2)

#     th = cv2.adaptiveThreshold(
#         blur, 255,
#         cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#         cv2.THRESH_BINARY_INV,
#         11, 2
#     )

#     final = np.ones((IMG_SIZE, IMG_SIZE), np.uint8) * 255

#     h, w = th.shape
#     scale = IMG_SIZE / max(h, w)

#     new_h = int(h * scale)
#     new_w = int(w * scale)

#     resized = cv2.resize(th, (new_w, new_h))

#     final[
#         (IMG_SIZE - new_h)//2:(IMG_SIZE - new_h)//2 + new_h,
#         (IMG_SIZE - new_w)//2:(IMG_SIZE - new_w)//2 + new_w
#     ] = resized

#     return final

# # -------- MAIN UPDATE FUNCTION --------
# def update():
#     global sentence, prev_char, count, stable_char
#     global last_added_time, last_added_char, pred_queue, last_space_time

#     ret, frame = cap.read()
#     frame = cv2.flip(frame, 1)

#     hands, frame = detector.findHands(frame)
#     display = frame.copy()

#     if hands:
#         hand = hands[0]
#         x, y, w, h = hand['bbox']

#         # -------- OPEN PALM = SPACE --------
#         fingers = detector.fingersUp(hand)
#         if fingers == [1,1,1,1,1]:
#             current_time = time.time()
#             if current_time - last_space_time > 2:
#                 if len(sentence) > 0 and sentence[-1] != " ":
#                     sentence += " "
#                     save_to_db("SPACE", sentence)
#                 last_space_time = current_time

#         crop = frame[max(0,y-20):y+h+20, max(0,x-20):x+w+20]

#         if crop.size != 0:
#             processed = preprocess(crop)

#             img = processed.reshape(1, IMG_SIZE, IMG_SIZE, 1) / 255.0
#             pred = model.predict(img, verbose=0)

#             confidence = np.max(pred)
#             index = np.argmax(pred)
#             char = labels[index]

#             # -------- CONFIDENCE FILTER --------
#             if confidence > 0.8:
#                 pred_queue.append(char)
#             else:
#                 pred_queue.append("")

#             # -------- MAJORITY VOTING --------
#             if len(pred_queue) == 10:
#                 final_pred = max(set(pred_queue), key=pred_queue.count)
#             else:
#                 final_pred = ""

#             char_label.config(text=f"Character: {final_pred}")

#             # -------- STABILITY --------
#             if final_pred == prev_char:
#                 count += 1
#             else:
#                 count = 0

#             prev_char = final_pred

#             if count > 10:
#                 stable_char = final_pred
#             else:
#                 stable_char = ""

#             # -------- ADD CHARACTER --------
#             if stable_char != "":
#                 current_time = time.time()

#                 if (current_time - last_added_time > 2) and (stable_char != last_added_char):
#                     sentence += stable_char
#                     last_added_char = stable_char
#                     last_added_time = current_time

#                     save_to_db(stable_char, sentence)

#             sentence_label.config(text=f"Sentence: {sentence}")

#             # Show processed image
#             im2 = Image.fromarray(processed)
#             imgtk2 = ImageTk.PhotoImage(image=im2)
#             panel2.imgtk = imgtk2
#             panel2.config(image=imgtk2)

#     # Webcam display
#     im = Image.fromarray(cv2.cvtColor(display, cv2.COLOR_BGR2RGB))
#     imgtk = ImageTk.PhotoImage(image=im)
#     panel.imgtk = imgtk
#     panel.config(image=imgtk)

#     root.after(10, update)

# # -------- CLOSE HANDLER --------
# root.protocol("WM_DELETE_WINDOW", exit_app)

# # -------- RUN --------
# update()
# root.mainloop()

# cap.release()
# cv2.destroyAllWindows()

import cv2
import numpy as np
from tensorflow.keras.models import load_model
from cvzone.HandTrackingModule import HandDetector
import tkinter as tk
from PIL import Image, ImageTk
import pyttsx3
import string
import time
from collections import deque
from tkinter import messagebox
import sqlite3
import csv
from datetime import datetime

# -------- SETTINGS --------
IMG_SIZE = 128
MODEL_PATH = "sign_model.h5"

# -------- LOAD MODEL --------
model = load_model(MODEL_PATH)
labels = list(string.ascii_uppercase)

# -------- HAND DETECTOR --------
detector = HandDetector(maxHands=1)

# -------- TEXT TO SPEECH --------
engine = pyttsx3.init()
engine.setProperty('rate', 120)

# -------- DATABASE SETUP --------
conn = sqlite3.connect("gesture_data.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS gestures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    character TEXT,
    sentence TEXT,
    timestamp TEXT
)
""")
conn.commit()

# -------- GUI --------
root = tk.Tk()
root.title("Sign Language To Text Conversion")
root.geometry("1200x700")

panel = tk.Label(root)
panel.place(x=50, y=100, width=400, height=400)

panel2 = tk.Label(root)
panel2.place(x=550, y=100, width=400, height=400)

char_label = tk.Label(root, text="Character: ", font=("Arial", 20))
char_label.place(x=50, y=520)

sentence_label = tk.Label(root, text="Sentence: ", font=("Arial", 20))
sentence_label.place(x=50, y=570)

sentence = ""

# -------- CAMERA --------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    messagebox.showerror("Error", "Camera not found!")
    exit()

# -------- STABILITY VARIABLES --------
prev_char = ""
count = 0
stable_char = ""
last_added_time = 0
last_added_char = ""
pred_queue = deque(maxlen=10)
last_space_time = 0

# -------- FUNCTIONS --------
def speak():
    engine.say(sentence)
    engine.runAndWait()

def clear():
    global sentence
    sentence = ""
    sentence_label.config(text="Sentence: ")

def exit_app():
    if messagebox.askokcancel("Exit", "Do you want to exit?"):
        cap.release()
        cv2.destroyAllWindows()
        conn.close()
        root.destroy()

def save_to_db(char, sentence):
    time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "INSERT INTO gestures (character, sentence, timestamp) VALUES (?, ?, ?)",
        (char, sentence, time_now)
    )

    conn.commit()

def export_csv():
    cursor.execute("SELECT * FROM gestures")
    rows = cursor.fetchall()

    with open("gesture_dataset.csv", "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow(["ID", "Character", "Sentence", "Timestamp"])
        writer.writerows(rows)

    messagebox.showinfo("Success", "CSV exported successfully!")

# -------- BUTTONS --------
tk.Button(root, text="Speak", command=speak, width=15).place(x=750, y=550)

tk.Button(root, text="Clear", command=clear, width=15).place(x=900, y=550)

tk.Button(root, text="Export CSV", command=export_csv, width=15).place(x=1050, y=550)

tk.Button(root, text="Exit", command=exit_app, width=15).place(x=900, y=620)

# -------- PREPROCESS --------
def preprocess(img):

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    blur = cv2.GaussianBlur(gray, (5, 5), 2)

    th = cv2.adaptiveThreshold(
        blur,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        11,
        2
    )

    final = np.ones((IMG_SIZE, IMG_SIZE), np.uint8) * 255

    h, w = th.shape

    scale = IMG_SIZE / max(h, w)

    new_h = int(h * scale)
    new_w = int(w * scale)

    resized = cv2.resize(th, (new_w, new_h))

    final[
        (IMG_SIZE - new_h)//2:(IMG_SIZE - new_h)//2 + new_h,
        (IMG_SIZE - new_w)//2:(IMG_SIZE - new_w)//2 + new_w
    ] = resized

    return final

# -------- MAIN UPDATE FUNCTION --------
def update():

    global sentence
    global prev_char
    global count
    global stable_char
    global last_added_time
    global last_added_char
    global pred_queue
    global last_space_time

    # -------- READ CAMERA --------
    ret, frame = cap.read()

    # -------- CAMERA CHECK --------
    if not ret or frame is None:
        print("❌ Camera not working")

        root.after(10, update)
        return

    frame = cv2.flip(frame, 1)

    # -------- HAND DETECTION --------
    hands, frame = detector.findHands(frame)

    display = frame.copy()

    if hands:

        hand = hands[0]

        x, y, w, h = hand['bbox']

    
        # -------- OPEN PALM = SPACE --------
        fingers = detector.fingersUp(hand)

        if fingers == [1,1,1,1,1]:

            current_time = time.time()

            if current_time - last_space_time > 2:

                if len(sentence) > 0 and sentence[-1] != " ":

                    sentence += " "

                    save_to_db("SPACE", sentence)

                last_space_time = current_time

        char_label.config(text="Character: SPACE")

        # -------- HAND CROP --------
        crop = frame[
            max(0, y-20):y+h+20,
            max(0, x-20):x+w+20
        ]

        if crop.size != 0:

            processed = preprocess(crop)

            # -------- MODEL INPUT --------
            img = processed.reshape(1, IMG_SIZE, IMG_SIZE, 1) / 255.0

            pred = model.predict(img, verbose=0)

            confidence = np.max(pred)

            index = np.argmax(pred)

            char = labels[index]

            # -------- CONFIDENCE FILTER --------
            if confidence > 0.8:
                pred_queue.append(char)
            else:
                pred_queue.append("")

            # -------- MAJORITY VOTING --------
            if len(pred_queue) == 10:
                final_pred = max(set(pred_queue), key=pred_queue.count)
            else:
                final_pred = ""

            char_label.config(
                text=f"Character: {final_pred}"
            )

            # -------- STABILITY CHECK --------
            if final_pred == prev_char:
                count += 1
            else:
                count = 0

            prev_char = final_pred

            if count > 10:
                stable_char = final_pred
            else:
                stable_char = ""

            # -------- ADD CHARACTER --------
            if stable_char != "":

                current_time = time.time()

                if (
                    (current_time - last_added_time > 2)
                    and
                    (stable_char != last_added_char)
                ):

                    sentence += stable_char

                    last_added_char = stable_char

                    last_added_time = current_time

                    save_to_db(stable_char, sentence)

            # -------- UPDATE SENTENCE --------
            sentence_label.config(
                text=f"Sentence: {sentence}"
            )

            # -------- SHOW PROCESSED IMAGE --------
            im2 = Image.fromarray(processed)

            imgtk2 = ImageTk.PhotoImage(image=im2)

            panel2.imgtk = imgtk2

            panel2.config(image=imgtk2)

    # -------- SHOW WEBCAM --------
    im = Image.fromarray(
        cv2.cvtColor(display, cv2.COLOR_BGR2RGB)
    )

    imgtk = ImageTk.PhotoImage(image=im)

    panel.imgtk = imgtk

    panel.config(image=imgtk)

    root.after(10, update)

# -------- WINDOW CLOSE --------
root.protocol("WM_DELETE_WINDOW", exit_app)

# -------- RUN --------
update()

root.mainloop()

# -------- RELEASE --------
cap.release()

cv2.destroyAllWindows()

conn.close()
