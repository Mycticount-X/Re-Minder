import ctypes
import time
import tkinter as tk
from datetime import datetime, timedelta

class LastInput (ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

def getIdle_seconds() -> float:
    limput = LastInput()
    limput.cbSize = ctypes.sizeof(LastInput)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(limput))
    elapsed_ms = (ctypes.windll.kernel32.GetTickCount() - limput.dwTime) & 0xFFFFFFFF
    return elapsed_ms / 1000.0


def draw_rounded_rect(canvas: tk.Canvas, x1, y1, x2, y2, r, **kwargs):
    # Button Pill
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + r, y1, x1 + r, y1,
        x2 - r, y1, x2 - r, y1,
        x2, y1, x2, y1 + r, x2, y1 + r,
        x2, y2 - r, x2, y2 - r,
        x2, y2, x2 - r, y2, x2 - r, y2,
        x1 + r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y2 - r,
        x1, y1 + r, x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=36, **kwargs)


def make_pill_button(
    canvas: tk.Canvas,
    x1, y1, x2, y2,
    text: str,
    bg_color: str,
    hover_color: str,
    command,
    tag: str,
):
    radius = (y2 - y1) / 2
    bg_id = draw_rounded_rect(canvas, x1, y1, x2, y2, radius, fill=bg_color, outline="", tags=tag)
    canvas.create_text(
        (x1 + x2) / 2,
        (y1 + y2) / 2,
        text=text,
        fill="#FFFFFF",
        font=("Segoe UI", 9, "bold"),
        tags=tag,
    )

    def on_enter(_event):
        canvas.itemconfig(bg_id, fill=hover_color)
        canvas.config(cursor="hand2")

    def on_leave(event):
        if not (x1 <= event.x <= x2 and y1 <= event.y <= y2):
            canvas.itemconfig(bg_id, fill=bg_color)
            canvas.config(cursor="")

    canvas.tag_bind(tag, "<Enter>", on_enter)
    canvas.tag_bind(tag, "<Leave>", on_leave)
    canvas.tag_bind(tag, "<Button-1>", lambda _event: command())

def re_minder(current_time: str, duration_ms: int = 6000) -> str | None:
    action: str | None = None
    after_id: str | None = None

    def choose(selected: str) -> None:
        nonlocal action
        action = selected
        if after_id is not None:
            root.after_cancel(after_id)
        root.destroy()
    
    CHROMA_KEY = "#010203"
    CREAM_BG = "#F9E6B0"
    CREAM_BORDER = "#F3C45C"
    AMBER = "#FFB42C"
    RING_SOFT = "#F3C86A"
    TEXT_DARK = "#1E1E1E"
    TEXT_MUTED = "#6E624A"
    TEXT_AMBER_DARK = "#5C3E08"

    GREEN_BTN = "#2E9A5E"
    GREEN_HOVER = "#237B4A"
    BLUE_BTN = "#2D7CD6"
    BLUE_HOVER = "#2161AA"

    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.95)
    root.attributes("-transparentcolor", CHROMA_KEY)
    root.configure(bg=CHROMA_KEY)

    # Kanan Atas
    width, height = 420, 144
    x = root.winfo_screenwidth() - width - 24
    y = 24
    root.geometry(f"{width}x{height}+{x}+{y}")

    canvas = tk.Canvas(
        root,
        width=width,
        height=height,
        bg=CHROMA_KEY,
        highlightthickness=0,
        bd=0,
    )
    canvas.pack(fill="both", expand=True)

    draw_rounded_rect(
        canvas, 2, 2, width - 2, height - 2, 24,
        fill=CREAM_BG, outline=CREAM_BORDER, width=2,
    )

    canvas.create_oval(258, 16, 282, 40, outline=RING_SOFT, width=2)
    canvas.create_oval(270, 96, 294, 120, outline=RING_SOFT, width=2)
    canvas.create_oval(286, 62, 294, 70, fill=RING_SOFT, outline="")

    draw_rounded_rect(canvas, 306, 16, 404, 128, 20, fill=AMBER, outline="")
    canvas.create_oval(341, 34, 369, 62, fill=TEXT_DARK, outline="")
    canvas.create_oval(349, 29, 377, 57, fill=AMBER, outline="")
    canvas.create_text(355, 86, text=current_time, fill=TEXT_DARK, font=("Segoe UI", 16, "bold"))
    canvas.create_text(355, 108, text="ISTIRAHAT", fill=TEXT_AMBER_DARK, font=("Segoe UI", 7, "bold"))

    canvas.create_oval(24, 21, 32, 29, fill=AMBER, outline="")
    canvas.create_oval(29, 21, 37, 29, fill=TEXT_DARK, outline="")
    canvas.create_text(43, 25, text="RE-MINDER", fill="#B07512", font=("Segoe UI", 8, "bold"), anchor="w")

    canvas.create_text(
        24, 38,
        text="Waktunya Istirahat",
        fill=TEXT_DARK,
        font=("Segoe UI", 15, "bold"),
        anchor="nw",
    )
    canvas.create_text(
        24, 67,
        text="Tutup game & tidur sekarang.",
        fill=TEXT_MUTED,
        font=("Segoe UI", 9),
        anchor="nw",
    )

    # Button
    make_pill_button(
        canvas, 24, 92, 132, 124,
        text="Snooze",
        bg_color=GREEN_BTN,
        hover_color=GREEN_HOVER,
        command=lambda: choose("snooze"),
        tag="btn_green",
    )
    make_pill_button(
        canvas, 144, 92, 252, 124,
        text="Stop",
        bg_color=BLUE_BTN,
        hover_color=BLUE_HOVER,
        command=lambda: choose("stop"),
        tag="btn_blue",
    )

    root.update_idletasks()
    hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
    GWL_EXSTYLE = -20
    WS_EX_NOACTIVATE = 0x08000000
    WS_EX_TOOLWINDOW = 0x00000080
    style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    ctypes.windll.user32.SetWindowLongW(
        hwnd, GWL_EXSTYLE, style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
    )

    after_id = root.after(duration_ms, root.destroy)
    root.mainloop()
    return action

# def Test():
#     time.sleep(5)
#     re_minder(datetime.now().strftime("%H:%M"))

# Test()

snooze_until: datetime | None = None
last_slot = None

while True:
    now = datetime.now()
    in_window = (now.hour >= 22) or (now.hour < 3) or (now.hour == 3 and now.minute == 0)

    if not in_window:
        snooze_until = None
        last_slot = None
        time.sleep(60)
        continue

    current_slot = (now.date(), now.hour, now.minute)
    is_snooze_due = snooze_until is not None and now >= snooze_until
    is_regular_due = (
        snooze_until is None
        and now.minute % 30 == 0
        and current_slot != last_slot
    )

    if is_snooze_due or is_regular_due:
        if is_regular_due:
            last_slot = current_slot
        if is_snooze_due:
            snooze_until = None

        if getIdle_seconds() < 180:
            action = re_minder(now.strftime("%H:%M"))
            if action == "snooze":
                snooze_until = datetime.now() + timedelta(minutes=5)
            elif action == "stop":
                snooze_until = None

    time.sleep(10)