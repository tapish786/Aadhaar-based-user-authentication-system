import tkinter as tk
from tkinter.filedialog import askopenfilename
from PIL import Image, ImageTk
import numpy as np
import cv2
import pytesseract
import math
import threading
import time

from Database.db_connection import get_connection

# Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ── Color Palette ──────────────────────────────────────────────
BG        = "#0a0a14"
PANEL     = "#10101e"
CARD      = "#14142a"
ACCENT    = "#00e5ff"
ACCENT2   = "#7c3aed"
SUCCESS   = "#00ffa3"
DANGER    = "#ff3d6b"
TEXT      = "#e8e8ff"
SUBTEXT   = "#7070a0"
BORDER    = "#1e1e3a"

FONT_HEAD = ("Courier New", 22, "bold")
FONT_SUB  = ("Courier New", 10)
FONT_BODY = ("Courier New", 12)
FONT_MONO = ("Courier New", 11)

# ── File picker (before main window) ──────────────────────────
_picker = tk.Tk()
_picker.withdraw()
imgName = askopenfilename(title="Select Aadhaar Image")
_picker.destroy()

if not imgName:
    import sys; sys.exit("No file selected.")

# ══════════════════════════════════════════════════════════════
#  MAIN WINDOW
# ══════════════════════════════════════════════════════════════
window = tk.Tk()
window.title("Aadhaar Authentication System")
window.geometry("560x680")
window.configure(bg=BG)
window.resizable(False, False)

# ── Canvas background (animated grid) ─────────────────────────
bg_canvas = tk.Canvas(window, width=560, height=680,
                      bg=BG, highlightthickness=0)
bg_canvas.place(x=0, y=0)

# Draw static grid lines
for x in range(0, 560, 40):
    bg_canvas.create_line(x, 0, x, 680, fill="#0e0e22", width=1)
for y in range(0, 680, 40):
    bg_canvas.create_line(0, y, 560, y, fill="#0e0e22", width=1)

# Glowing corner accent
bg_canvas.create_oval(-60, -60, 180, 180,
                      outline=ACCENT2, width=1, fill="")
bg_canvas.create_oval(400, 520, 680, 800,
                      outline=ACCENT, width=1, fill="")

# ── Animated scan-line ─────────────────────────────────────────
scan_line = bg_canvas.create_line(0, 0, 560, 0,
                                  fill=ACCENT, width=1)
scan_y    = [0]
scan_dir  = [1]

def animate_scan():
    y = scan_y[0]
    y += 2 * scan_dir[0]
    if y >= 680 or y <= 0:
        scan_dir[0] *= -1
    scan_y[0] = y
    alpha_hex = "22" if abs(y - 340) > 200 else "55"
    color = f"#{ACCENT[1:]}".replace(ACCENT[1:], f"00e5ff")
    bg_canvas.coords(scan_line, 0, y, 560, y)
    window.after(16, animate_scan)

animate_scan()

# ── Header ─────────────────────────────────────────────────────
header_frame = tk.Frame(window, bg=BG)
header_frame.place(x=0, y=0, width=560, height=90)

tk.Label(header_frame,
         text="◈ AADHAAR",
         font=("Courier New", 26, "bold"),
         fg=ACCENT, bg=BG).place(x=30, y=15)

tk.Label(header_frame,
         text="AUTHENTICATION SYSTEM",
         font=("Courier New", 10),
         fg=SUBTEXT, bg=BG).place(x=32, y=52)

# Version badge
ver = tk.Label(header_frame, text=" v2.0 ", font=("Courier New", 8),
               fg=ACCENT2, bg=PANEL, relief="flat", padx=4)
ver.place(x=480, y=20)

# Separator line
tk.Canvas(window, width=500, height=1, bg=BORDER,
          highlightthickness=0).place(x=30, y=88)

# ── File info strip ────────────────────────────────────────────
file_strip = tk.Frame(window, bg=CARD, bd=0)
file_strip.place(x=30, y=102, width=500, height=36)

tk.Label(file_strip, text="FILE:", font=("Courier New", 9, "bold"),
         fg=ACCENT, bg=CARD).pack(side="left", padx=8)

short_name = imgName.split("/")[-1] if "/" in imgName else imgName.split("\\")[-1]
tk.Label(file_strip, text=short_name[:50],
         font=("Courier New", 9), fg=TEXT, bg=CARD).pack(side="left")

# ── Status card ────────────────────────────────────────────────
status_card = tk.Frame(window, bg=CARD, bd=0,
                        highlightbackground=BORDER,
                        highlightthickness=1)
status_card.place(x=30, y=152, width=500, height=300)

# Corner decorations
for cx, cy, anch in [(4,4,"nw"),(496,4,"ne"),(4,296,"sw"),(496,296,"se")]:
    tk.Label(status_card, text="◇", font=("Courier New", 8),
             fg=ACCENT2, bg=CARD).place(x=cx, y=cy, anchor=anch)

status_icon = tk.Label(status_card, text="◈",
                       font=("Courier New", 42, "bold"),
                       fg=ACCENT, bg=CARD)
status_icon.place(relx=0.5, y=40, anchor="n")

status_label = tk.Label(status_card,
                        text="READY TO ANALYZE",
                        font=("Courier New", 14, "bold"),
                        fg=TEXT, bg=CARD)
status_label.place(relx=0.5, y=105, anchor="n")

detail_label = tk.Label(status_card,
                        text="Select an Aadhaar image and press\nAnalyze to begin verification.",
                        font=FONT_SUB,
                        fg=SUBTEXT, bg=CARD,
                        justify="center")
detail_label.place(relx=0.5, y=140, anchor="n")

conf_label = tk.Label(status_card,
                      text="",
                      font=("Courier New", 10),
                      fg=ACCENT, bg=CARD)
conf_label.place(relx=0.5, y=210, anchor="n")

ocr_label = tk.Label(status_card,
                     text="",
                     font=("Courier New", 9),
                     fg=SUBTEXT, bg=CARD)
ocr_label.place(relx=0.5, y=240, anchor="n")

# ── Progress bar ───────────────────────────────────────────────
prog_bg = tk.Canvas(window, width=500, height=4,
                    bg=BORDER, highlightthickness=0)
prog_bg.place(x=30, y=462)
prog_bar = prog_bg.create_rectangle(0, 0, 0, 4, fill=ACCENT, outline="")

progress_val = [0]
progress_running = [False]

def animate_progress():
    if not progress_running[0]:
        return
    v = progress_val[0]
    v = (v + 3) % 101
    progress_val[0] = v
    prog_bg.coords(prog_bar, 0, 0, v * 5, 4)
    window.after(30, animate_progress)

def stop_progress(final=100):
    progress_running[0] = False
    prog_bg.coords(prog_bar, 0, 0, final * 5, 4)

# ── Pulse animation on icon ────────────────────────────────────
pulse_sizes = ["36", "38", "40", "42", "40", "38"]
pulse_idx   = [0]
pulsing     = [False]

def pulse_icon():
    if not pulsing[0]:
        return
    size = pulse_sizes[pulse_idx[0] % len(pulse_sizes)]
    status_icon.config(font=("Courier New", int(size), "bold"))
    pulse_idx[0] += 1
    window.after(120, pulse_icon)

# ── Typing text animation ──────────────────────────────────────
def type_text(widget, text, delay=28, tag=None):
    widget.config(text="")
    def _type(i=0):
        if i <= len(text):
            widget.config(text=text[:i])
            window.after(delay, _type, i+1)
    _type()

# ── Core logic ─────────────────────────────────────────────────
def extract_aadhaar(path):
    try:
        img  = cv2.imread(path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]
        text    = pytesseract.image_to_string(gray)
        numbers = ''.join(filter(str.isdigit, text))
        return numbers[:12] if len(numbers) >= 12 else None
    except:
        return None

def get_user(model_id):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT u.NAME, u.AADHAAR_NO
        FROM MODEL_MAP m
        JOIN AADHAAR_USERS u ON m.AADHAAR_NO = u.AADHAAR_NO
        WHERE m.MODEL_ID = :id
    """, {"id": model_id})
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("TrainedDataFolder/TraningData.yml")

def analyze():
    # Reset UI
    analyze_btn.config(state="disabled", text="ANALYZING...")
    status_card.config(highlightbackground=BORDER)
    status_icon.config(text="◈", fg=ACCENT)
    status_label.config(text="PROCESSING…", fg=TEXT)
    detail_label.config(text="Running facial recognition\nand OCR extraction…", fg=SUBTEXT)
    conf_label.config(text="")
    ocr_label.config(text="")

    # Start animations
    progress_running[0] = True
    progress_val[0]     = 0
    pulsing[0]          = True
    animate_progress()
    pulse_icon()

    def _run():
        time.sleep(0.3)   # tiny delay for effect
        try:
            gray     = np.array(Image.open(imgName).convert('L'), 'uint8')
            model_id, conf = recognizer.predict(gray)
            confidence     = round(100 - conf, 2)
            user           = get_user(model_id)
            aadhaar_ocr    = extract_aadhaar(imgName)

            def _show_success():
                pulsing[0] = False
                stop_progress(100)
                status_card.config(highlightbackground=SUCCESS)
                status_icon.config(text="✔", fg=SUCCESS,
                                   font=("Courier New", 46, "bold"))

                name, aadhaar_db = user
                type_text(status_label, "IDENTITY VERIFIED", delay=40)
                status_label.config(fg=SUCCESS)

                detail_label.config(
                    text=f"Name : {name}\nAadhaar: {aadhaar_db}",
                    fg=TEXT, font=("Courier New", 11, "bold"))

                conf_label.config(
                    text=f"Confidence Score: {confidence}%",
                    fg=ACCENT)

                if aadhaar_ocr:
                    ocr_label.config(text=f"OCR Extracted: {aadhaar_ocr}",
                                     fg=SUBTEXT)

                footer_label.config(
                    text="✔  Program completed successfully",
                    fg=SUCCESS)
                analyze_btn.config(state="normal", text="ANALYZE AGAIN")

            def _show_fail():
                pulsing[0] = False
                stop_progress(100)
                status_card.config(highlightbackground=DANGER)
                status_icon.config(text="✘", fg=DANGER,
                                   font=("Courier New", 46, "bold"))
                type_text(status_label, "VERIFICATION FAILED", delay=40)
                status_label.config(fg=DANGER)
                detail_label.config(
                    text="Face not recognised or\nconfidence below threshold.",
                    fg=SUBTEXT)
                conf_label.config(text=f"Confidence Score: {confidence}%", fg=DANGER)
                footer_label.config(
                    text="✔  Program completed successfully",
                    fg=SUCCESS)
                analyze_btn.config(state="normal", text="ANALYZE AGAIN")

            if user and confidence > 60:
                window.after(0, _show_success)
            else:
                window.after(0, _show_fail)

        except Exception as e:
            def _show_error():
                pulsing[0] = False
                stop_progress(0)
                status_icon.config(text="⚠", fg=DANGER,
                                   font=("Courier New", 42, "bold"))
                status_label.config(text="ERROR", fg=DANGER)
                detail_label.config(text=str(e)[:80], fg=DANGER)
                footer_label.config(
                    text="✔  Program completed successfully",
                    fg=SUCCESS)
                analyze_btn.config(state="normal", text="ANALYZE AGAIN")
            window.after(0, _show_error)

    threading.Thread(target=_run, daemon=True).start()

# ── Analyze button ─────────────────────────────────────────────
analyze_btn = tk.Button(
    window, text="ANALYZE IMAGE",
    command=analyze,
    font=("Courier New", 13, "bold"),
    fg=BG, bg=ACCENT,
    activebackground=SUCCESS, activeforeground=BG,
    relief="flat", cursor="hand2",
    padx=20, pady=10)
analyze_btn.place(x=30, y=480, width=500, height=46)

# Hover effect
def on_enter(e): analyze_btn.config(bg=SUCCESS)
def on_leave(e): analyze_btn.config(bg=ACCENT)
analyze_btn.bind("<Enter>", on_enter)
analyze_btn.bind("<Leave>", on_leave)

# ── Divider ────────────────────────────────────────────────────
tk.Canvas(window, width=500, height=1, bg=BORDER,
          highlightthickness=0).place(x=30, y=544)

# ── Footer ─────────────────────────────────────────────────────
footer_label = tk.Label(
    window,
    text="Awaiting analysis…",
    font=("Courier New", 9),
    fg=SUBTEXT, bg=BG)
footer_label.place(x=30, y=555)

tk.Label(window, text="SECURE  ·  ENCRYPTED  ·  OFFLINE",
         font=("Courier New", 8), fg=BORDER, bg=BG).place(x=330, y=555)

# ── Close handler ─────────────────────────────────────────────
def on_close():
    print("Application closed successfully.")
    window.destroy()

window.protocol("WM_DELETE_WINDOW", on_close)
window.mainloop()