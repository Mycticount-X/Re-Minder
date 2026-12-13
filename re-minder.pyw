import ctypes
import time
from datetime import datetime
from winotify import Notification

class LastInput (ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

def getIdle_seconds():
    limput = LastInput()
    limput.cbSize = ctypes.sizeof(LastInput)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(limput))
    elapsed_ms = (ctypes.windll.kernel32.GetTickCount() - limput.dwTime) & 0xFFFFFFFF
    return elapsed_ms / 1000.0

def re_minder(current_time: str) -> None:
    toast = Notification(
        app_id="Re-Minder",
        title="Waktunya Istirahat",
        msg=f"Sudah jam {current_time}. Tutup laptop dan tidur.",
        duration="short",
    )
    toast.show()


while True:
    now = datetime.now()
    re_minder(now.strftime("%H:%M"))
    time.sleep(60)