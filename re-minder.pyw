import ctypes
import time
import tkinter as tk
from datetime import datetime

class LastInput (ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

def getIdle_seconds() -> float:
    limput = LastInput()
    limput.cbSize = ctypes.sizeof(LastInput)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(limput))
    elapsed_ms = (ctypes.windll.kernel32.GetTickCount() - limput.dwTime) & 0xFFFFFFFF
    return elapsed_ms / 1000.0


def re_minder(current_time: str, duration_ms: int = 6000) -> None:
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.88)
    root.configure(bg="#1e1e2e")

    # Kanan Atas
    width, height = 400, 120
    x = root.winfo_screenwidth() - width - 24
    y = 24
    root.geometry(f"{width}x{height}+{x}+{y}")

    label = tk.Label(
        root,
        text=f"Waktunya Istirahat ({current_time})\nTutup game & tidur.",
        fg="#cdd6f4",
        bg="#1e1e2e",
        font=("Segoe UI", 10, "bold"),
        justify="left",
        padx=14,
        pady=12,
    )
    label.pack(fill="both", expand=True)

    # Click Through
    root.update_idletasks()
    hwnd = root.winfo_id()
    GWL_EXSTYLE = -20
    WS_EX_TRANSPARENT = 0x00000020
    WS_EX_NOACTIVATE = 0x08000000
    style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    ctypes.windll.user32.SetWindowLongW(
        hwnd, GWL_EXSTYLE, style | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
    )

    root.after(duration_ms, root.destroy)
    root.mainloop()

# def Test():
#     time.sleep(5)
#     re_minder(datetime.now().strftime("%H:%M"))

# Test()

while True:
    now = datetime.now()
    in_window = (now.hour >= 22) or (now.hour < 3) or (now.hour == 3 and now.minute == 0)

    if in_window and now.minute % 15 == 0:
        if getIdle_seconds() < 180:
            re_minder(now.strftime("%H:%M"))
        time.sleep(60)
    else:
        time.sleep(20)