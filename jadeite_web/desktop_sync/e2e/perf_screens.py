# -*- coding: utf-8 -*-
"""(2.12) قياس سرعة فتح الشاشات والعودة منها على البرنامج الحقيقي ببياناتٍ كبيرة (~20 ألف حركة في 12 فترة):
يُشغَّل على ويندوز في GitHub Actions (أبطأ رسماً من لينكس) فتظهر الأرقام الحقيقية، ومعه تحليل أبطأ الشاشات.
التشغيل (من desktop_sync):  python e2e/perf_screens.py %CD% out rageh-CLIENT.py 1366x768+0+0 A 11111111-2222-3333-4444-555555555555
"""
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
    pass


def fill(e, v):
    e.delete(0, "end"); e.insert(0, v)


def db(sql, *a):
    with sqlite3.connect(app.db_path) as c:
        return c.execute(sql, a).fetchall()


dialogs, plan = [], []


def answer(path, how, tries=0):
    try:
        exists = int(app.tk.call("winfo", "exists", path)) and int(app.tk.call("winfo", "ismapped", path))
    except tk.TclError:
        exists = 0
    if not exists:
        if tries < 100:
            app.after(50, answer, path, how, tries + 1)
        return
    app.update_idletasks()
    focus = str(app.tk.call("focus"))
    if how == "enter":
        app.tk.call("event", "generate", focus, "<Return>")
    else:
        app.tk.call(path + ".no", "invoke")


def spy_askyesno(title, message, **kw):
    how = plan.pop(0) if plan else "enter"
    dialogs.append({"title": title, "message": message})
    parent = kw.get("parent")
    base = str(parent) if parent is not None and str(parent) != "." else ""
    app.after(150, answer, base + ".__tk__messagebox", how)
    return real_askyesno(title, message, **kw)


mb.askyesno = spy_askyesno
mod.messagebox.askyesno = spy_askyesno
import random, cProfile, pstats, io as _io
random.seed(7)
pump(2.0)
MFG = [f"مصنّع {i}" for i in range(1, 21)]
ASM = [f"مركّب {i}" for i in range(1, 11)]
SUP = [f"مورد {i}" for i in range(1, 9)]
for cat, names in (("المصنعين", MFG), ("المركبين", ASM), ("الموردين", SUP)):
    for nm in names:
        if nm not in app.categories.get(cat, []):
            app.categories.setdefault(cat, []).append(nm); app.save_name_to_db(nm, cat)
CUR = app.current_display_month
y, m = int(CUR[:4]), int(CUR[5:7])
PER = []
for k in range(11, -1, -1):
    t = y * 12 + (m - 1) - k
    PER.append(f"{t // 12}-{t % 12 + 1:02d}")
rows = []
iid = app.invoice_counter
def rec(name, typ, w, period, row="", sn="", note=""):
    global iid
    iid += 1
    rows.append((iid, f"{period}-{random.randint(1, 27):02d} {random.randint(8, 17):02d}:{random.randint(0, 59):02d}:00", name, typ,
                 round(w, 2), 0.0, 0.0, note, "ACTIVE", 0.0, sn, row, "", period, ""))
for p in PER:
    for nm in MFG:
        for r in range(1, 16):
            s = random.uniform(50, 300); sn = str(random.randint(10000, 99999))
            rec(nm, "صرف ذهب", s, p, str(r), sn); rec(nm, "المفنش ٨ بالالف", s * .5, p, str(r)); rec(nm, "المفنش ٤ بالالف", s * .3, p, str(r))
            rec(nm, "قبض ذهب", s * .1, p, str(r))
    for nm in ASM:
        for r in range(1, 16):
            s = random.uniform(30, 200)
            rec(nm, "صرف ذهب", s, p, str(r), str(random.randint(10000, 99999))); rec(nm, "قبض ذهب", s * .97, p, str(r))
    for k in range(120):
        rec(random.choice(SUP), "وارد ذهب", random.uniform(100, 2000), p) if "وارد ذهب" else None
with sqlite3.connect(app.db_path) as c:
    c.executemany("INSERT OR REPLACE INTO invoices (invoice_id, date_time, name, op_type, weight, before_w, after_w, note, settled_status, "
                  "trees_count, set_number, row_number, manual_no, period, sale_kind) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    c.commit()
t0 = time.perf_counter()
app.load_data_from_db(); app.recalculate_all(); pump(0.5)
print(f"DATA {len(app.invoices)} حركة — التحميل والحساب {time.perf_counter() - t0:.2f} ث", flush=True)
app.show_home_screen() if hasattr(app, "show_home_screen") else None
pump(1.0)
SCREENS = [s[0] for s in app.SIDEBAR_PRIMARY + app.SIDEBAR_SECONDARY]
def timed(fn):
    t = time.perf_counter(); fn(); app.update_idletasks(); app.update(); return time.perf_counter() - t
res = {}
for rnd in (1, 2):
    for name in SCREENS:
        try:
            t_open = timed(lambda: app.navigate_to_screen(name))
            t_home = timed(lambda: app.show_home_screen())
        except Exception as e:
            t_open, t_home = -1, -1
            print("ERR", name, e, flush=True)
        res.setdefault(name, []).append((round(t_open, 2), round(t_home, 2)))
for name, v in sorted(res.items(), key=lambda kv: -kv[1][-1][0]):
    print(f"SCREEN {name}: أول فتح {v[0][0]} ث، عودة {v[0][1]} ث | ثاني فتح {v[1][0]} ث، عودة {v[1][1]} ث", flush=True)
# أبطأ ثلاث في الفتح الثاني: تحليل
slow = sorted(res, key=lambda n: -res[n][1][0])[:4]
for name in slow + ["__home__"]:
    pr = cProfile.Profile()
    if name == "__home__":
        app.navigate_to_screen(slow[0]); app.update()
        pr.enable(); app.show_home_screen(); app.update_idletasks(); app.update(); pr.disable()
    else:
        pr.enable(); app.navigate_to_screen(name); app.update_idletasks(); app.update(); pr.disable()
        app.show_home_screen(); app.update()
    s = _io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(28)
    open(os.path.join(OUT, f"prof_{name.replace('/', '_')}.txt"), "w", encoding="utf-8").write(s.getvalue())
    print(f"PROFILE {name}:\n" + "\n".join(s.getvalue().splitlines()[8:22]), flush=True)
import json as _json
_json.dump(res, open(os.path.join(OUT, "screens.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("PHASE OK", flush=True)
os._exit(0)
