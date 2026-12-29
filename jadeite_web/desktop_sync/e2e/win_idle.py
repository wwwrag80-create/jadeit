# -*- coding: utf-8 -*-
"""(2.17.6) رسالة ويندوز الأصلية مفتوحة: هل يعمل after_idle خلفها؟ — به تُغلق العملية المكتملة قبل أن يقرأ المستخدم السؤال.
على ويندوز:  python e2e/win_idle.py"""
import ctypes, sys, threading, time, tkinter as tk
from tkinter import messagebox
U = ctypes.windll.user32; root = tk.Tk(); root.update(); ran = []; TITLE = "idle-probe"


def closer():
    for _ in range(100):
        h = U.FindWindowW("#32770", TITLE)
        if h:
            time.sleep(1.0); ran.append(("عند الإغلاق", list(ran))); U.PostMessageW(h, 0x0010, 0, 0); return
        time.sleep(0.1)


threading.Thread(target=closer, daemon=True).start()
root.after_idle(lambda: ran.append("idle")); messagebox.showinfo(TITLE, "x"); good = ("عند الإغلاق", ["idle"]) in ran
print("✔ after_idle يعمل والرسالة مفتوحة" if good else f"✘ لا يعمل: {ran}"); sys.exit(0 if good else 1)
