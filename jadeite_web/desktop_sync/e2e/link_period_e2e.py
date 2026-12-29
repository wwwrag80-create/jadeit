# -*- coding: utf-8 -*-
"""(2.15) الفترة والقسم في رابط المدير لا يتغيّران وحدهما: متصفحٌ حقيقي، والبيانات في ثلاث سنوات — والجهاز متصل، وبطيء، ومطفأ.
كان اختيار «الكاستنج» والفترة 2026-11 يعرض — إن تأخر الجهاز — قسماً آخر بأحدث فترةٍ محفوظة على الجوال، بلا تنبيه.
التشغيل: كبقية e2e (انظر link_offline_e2e.py)"""
import importlib.util, os, sys, time, sqlite3
DESK, OUT, BUILD = sys.argv[1], sys.argv[2], sys.argv[3]
PHASE, CID = sys.argv[5], sys.argv[6]
GEO = sys.argv[4] if len(sys.argv) > 4 else "1366x768+0+0"
W, H = (int(x) for x in GEO.split("+")[0].split("x"))
sys.path.insert(0, DESK); os.chdir(DESK)
os.makedirs(OUT, exist_ok=True)
import tkinter as tk
import tkinter.messagebox as mb
real_askyesno = mb.askyesno
shown = []
mb.showinfo = mb.showwarning = mb.showerror = lambda *a, **k: shown.append((a[0] if a else "", a[1] if len(a) > 1 else ""))
spec = importlib.util.spec_from_file_location("app", os.path.join(DESK, BUILD))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
import customtkinter as ctk
G = mod.GoldSystemApp
G.schedule_cloud_backup = lambda self: None
G.run_cloud_sync_cycle = lambda self, *a, **k: None
G.check_unclosed_previous_periods = lambda self: None
G.schedule_permission_refresh = lambda self: None
OPENED = []
G._open_file = lambda self, p: OPENED.append(p)
G._print_file = lambda self, p: None
from PIL import ImageGrab
results = []


def ok(c, m):
    results.append(bool(c)); print(("✔ " if c else "✘ ") + m, flush=True)


os.makedirs(os.path.dirname(mod.client_db_path(CID)), exist_ok=True)
app = G(client_id=CID, client_name="مصنع الأمل", initial_can_edit=True)
app.geometry(GEO)


def pump(secs=0.3):
    end = time.time() + secs
    while time.time() < end:
        app.update(); time.sleep(0.02)


def shot(name):
    app.update_idletasks()
    ImageGrab.grab(bbox=(0, 0, W, H)).save(os.path.join(OUT, name))


def fill(e, v):
    e.delete(0, "end"); e.insert(0, v)


def db(sql, *a):
    with sqlite3.connect(app.db_path) as c:
        return c.execute(sql, a).fetchall()



import collections, json as JSON, subprocess
mod.log_cloud_error = lambda *a, **k: None
mod.messagebox.showinfo = mod.messagebox.showwarning = mod.messagebox.showerror = lambda *a, **k: None
pump(1.5)
try:
    app.stop_live_view(user=False)
except Exception:
    pass
G.live_always_on = lambda self: False
PERIODS = ["2025-02", "2025-11", "2026-02", "2026-11", "2026-12", "2027-02"]
for cat, nm in (("المصنعين", "أحمد الصائغ"), ("المصنعين", "خالد"), ("المركبين", "سالم المركب"), ("المركبين", "بدر"), ("الموردين", "زبون"), ("أقسام_خياس_إضافية", "ليزر")):
    app.categories.setdefault(cat, [])
    if nm not in app.categories[cat]:
        app.categories[cat].append(nm); app.save_name_to_db(nm, cat)


def add(name, typ, w, row, period, sn="", status="ACTIVE", trees=0.0, **k):
    app.invoice_counter += 1
    i = app.invoice_counter
    rec = {"رقم الفاتورة": i, "التاريخ": f"{period}-03 09:{int(row or 0):02d}:00", "الاسم": name, "النوع": typ, "الوزن": w, "البيان": f"ب{i}",
           "settled_status": status, "trees_count": trees, "قبل": 0.0, "بعد": 0.0, "set_number": sn, "row_number": str(row), "period": period, **k}
    app.invoices[i] = rec; app.save_invoice_to_db(i, rec); return i


rec_name = app.get_stage_config("الكاستنج")[2]
for n, p in enumerate(PERIODS, 1):
    b = n * 100
    # 2025-02: كله مُقفل (لا حركة ACTIVE)؛ 2026-02 بلا كاستنج «فاقد» (تحليل وحده)
    st = "SETTLED_BOX" if p == "2025-02" else "ACTIVE"
    if p != "2026-02":
        add("الكاستنج", "صرف كاستنج", b + 1, 1, p, trees=5); add("الكاستنج", "قبض كاستنج", b + 0.5, 1, p)
    add(app.CAST_OPERATIONS[1], "صرف كاستنج", b + 7, 0, p); add(app.CAST_OPERATIONS[2], "قبض كاستنج", b + 8, 0, p)
    add("أحمد الصائغ", "صرف ذهب", b + 11, 1, p, f"{b}1"); add("أحمد الصائغ", "قبض ذهب", b + 10, 1, p, f"{b}1")
    if p != "2026-11":
        add("خالد", "صرف ذهب", b + 21, 2, p, f"{b}2")
    add("بدر", "صرف ذهب", b + 31, 1, p, f"{b}1")
    add("التلميع", "صرف تلميع", b + 41, 1, p); add("التلميع", "قبض تلميع", b + 40, 1, p)
    add("التلميع/البف", "صرف تلميع بف", b + 51, 1, p); add("التلميع/البف", "قبض تلميع بف", b + 50, 1, p)
    add("ليزر", "صرف ليزر", b + 61, 1, p); add("ليزر", "قبض ليزر", b + 60, 1, p)
    add("زبون", "وارد ذهب (عيار 18)", b + 71, 0, p)
app.recalculate_all(); pump(0.5)

app.current_display_month = "2026-12"
KEY, pending, SECRET = "testkey-abcdef1234567890", collections.deque(), mod.live_device_secret()


def start(port=0):
    srv = mod.LiveViewServer(KEY, pending)
    srv.secret = SECRET
    p = srv.start(port)
    live = app.__dict__.get("_live") or {}
    guard = live.pop("guard", None)          # حارس البرنامج يعيد تشغيل الخادم وحده: هنا «مطفأ» يعني مطفأ (جهازٌ بطيء تجاوز الدقيقة قبل البدء)
    if guard is not None:
        guard.stop()
    live.update(server=srv, pending=pending, tick_at=time.time(), auto_check_at=time.time() + 1e9)
    live.setdefault("msgs", {}); live.setdefault("nonces", collections.deque(maxlen=500))
    app._live = live
    return srv, p


srv, PORT = start(0)
ctl = os.path.join(OUT, "ctl")
for f in os.listdir(OUT):
    if f.startswith(("ctl", "ack_")):
        os.remove(os.path.join(OUT, f))
js = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_period_e2e.js"), OUT, str(PORT), KEY], stdout=subprocess.PIPE,
                      stderr=subprocess.STDOUT, text=True, encoding="utf-8")
slow, t0 = False, time.time()
while js.poll() is None and time.time() - t0 < 160:
    if os.path.exists(ctl):
        cmd = open(ctl).read().strip(); os.remove(ctl)
        if cmd == "stop":
            srv.stop()
        elif cmd == "start":
            for _try in range(100):              # المنفذ يتحرر بعد لحظات من الإيقاف
                try:
                    srv, PORT = start(PORT)
                    break
                except OSError:
                    time.sleep(0.1)
        elif cmd in ("slow", "fast"):
            slow = cmd == "slow"                 # البرنامج مشغول: الطلبات تنتظر
        elif cmd.startswith("device_"):
            app.current_display_month = cmd[7:]
        open(os.path.join(OUT, "ack_" + cmd), "w").close()
    if slow:
        time.sleep(0.05)
    else:
        try:
            app._live_tick()
        except Exception as e:
            print("tick", e)
        app.update(); time.sleep(0.01)
out = js.communicate(timeout=20)[0]
line = next((x for x in out.splitlines() if x.startswith("RES ")), "RES {}")
res = JSON.loads(line[4:])
if not res:
    print(out[-1500:])
for name, want, got in res.get("steps", []):
    ok(want == got, f"{name}: {got}" + ("" if want == got else f" — المطلوب {want}"))
ok(res.get("done"), "اكتملت الجولة" if res.get("done") else f"توقفت: {res.get('error')}")
print(f"PHASE {'OK' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
os._exit(0 if all(results) else 1)
