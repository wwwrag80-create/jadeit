# -*- coding: utf-8 -*-
"""(2.07) تجربة متصفحٍ حقيقي (Playwright/Chromium) لرابط المدير على برنامج جهاز المصنع: يُحفظ كل شيء، ثم يُطفأ الخادم
فتعمل الصفحات والكشوف بكل فتراتها والبحث والتسجيل، ثم يعود فتُرسل العمليات مرةً واحدة بلا تكرار.
التشغيل (من desktop_sync، ومعه node وplaywright):
  xvfb-run -a python3.12 e2e/link_offline_e2e.py $PWD /tmp/out rageh-CLIENT.py 1366x768+0+0 A 11111111-2222-3333-4444-555555555555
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
import collections, subprocess, json as JSON
mod.log_cloud_error = lambda *a, **k: print("LOG", a, flush=True)
pump(2.0)
try:
    app.stop_live_view(user=False)
except Exception:
    pass
G.live_always_on = lambda self: False
for cat, nm in (("الموردين", "زبون الرابط"), ("المصنعين", "أحمد الصائغ")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
CUR = app.current_display_month


def add(name, typ, w, row, note="", sn=""):
    app.invoice_counter += 1
    i = app.invoice_counter
    rec = {"رقم الفاتورة": i, "التاريخ": f"{CUR}-02 09:00:00", "الاسم": name, "النوع": typ, "الوزن": w, "البيان": note,
           "settled_status": "ACTIVE", "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0, "set_number": sn, "row_number": row}
    app.invoices[i] = rec
    app.save_invoice_to_db(i, rec)


add("أحمد الصائغ", "صرف ذهب", 50.0, "1", "صرف", "88001")
add("أحمد الصائغ", "قبض ذهب", 48.5, "1", "قبض/كسر", "88001")
app.recalculate_all(); pump(0.5)
KEY = "testkey-abcdef1234567890"
pending = collections.deque()


SECRET = mod.live_device_secret()


def start(port=0, key=None):
    srv = mod.LiveViewServer(key or KEY, pending)
    srv.secret = SECRET
    p = srv.start(port)
    live = app.__dict__.get("_live") or {}
    live.update(server=srv, pending=pending, tick_at=time.time(), auto_check_at=time.time() + 1e9)
    live.setdefault("msgs", {}); live.setdefault("nonces", collections.deque(maxlen=500))
    app._live = live
    return srv, p


srv, PORT = start(0)
app.after(app.LIVE_TICK_MS, app._live_tick)
ctl = os.path.join(OUT, "ctl")
node = subprocess.Popen(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "link_offline_e2e.js"), OUT, str(PORT), KEY],
                        env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True,
                                                                       text=True).stdout.strip()))
end = time.time() + 900
while node.poll() is None and time.time() < end:
    pump(0.1)
    if os.path.exists(ctl):
        cmd = open(ctl).read().strip()
        os.remove(ctl)
        if cmd == "stop":
            srv.stop()
        elif cmd == "start":
            srv, _p = start(PORT)
        elif cmd == "gone":
            srv.stop()
            srv, _p = start(PORT, key="another-key-0987654321abcdef")
        elif cmd == "lock":
            srv.panel_pin, srv.locked = mod.live_pin_make("9999"), frozenset({"sales"})
        elif cmd == "unlock":
            srv.panel_pin, srv.locked = "", frozenset()
        elif cmd == "add":
            add("أحمد الصائغ", "صرف ذهب", 7.0, "2", "صرف", "88002")
            app.recalculate_all()
        open(os.path.join(OUT, "ack_" + cmd), "w").write("1")
pump(1.0)
res = JSON.load(open(os.path.join(OUT, "result.json"))) if os.path.exists(os.path.join(OUT, "result.json")) else {}
print("DBG", JSON.dumps({k: (v if not isinstance(v, str) else v[:200]) for k, v in res.items()}, ensure_ascii=False), flush=True)
ok(res.get("legacy"), f"الرابط القديم ?k= ينقل إلى /m/: {res.get('legacyUrl')}")
ok(res.get("controlled"), "الصفحة تحت «عامل الخدمة»")
ok(res.get("sv", {}).get("ok") and res.get("cacheCount", 0) > 30,
   f"حُفظ كل شيء: {res.get('cacheCount')} صفحة في {res.get('syncSecs')} ث، والنسبة ظهرت {res.get('progSeen')} وانتهت")
ok(res.get("gzip") == "gzip", "الصفحات تصل مضغوطة")
ok(res.get("stmtPrev") and res.get("stmtLastSel"), "الكشف: «رصيد سابق» أولاً، والأحدث أسفل محدّداً")
ok("صرف ذهب (1)" in (res.get("stmtOps") or "") and res.get("stmtSearch") == 1,
   f"«فرز» بالعملية بأعدادها، والبحث في الكشف: {res.get('stmtOps')}")
ok(res.get("stmtNorm"), "البحث عن «احمد» يجد «أحمد» (أ/إ/آ=ا)")
ok(res.get("offlineSame") and "آخر تحديث" in (res.get("offLive") or ""),
   f"الجهاز مطفأ: الصفحة نفسها من الجوال، والعلامة «{res.get('offLive')}»")
ok(res.get("offBookRows", 0) >= 2, f"والكشف بكل فتراته من الجوال: {res.get('offBookRows')} صف")
ok(res.get("noWait"), f"والجهاز مطفأ: كل صفحةٍ محفوظة تُفتح بلا انتظار ({res.get('waitAt') or 'الكل'})")
ok(res.get("named"), "(2.15) فترةٌ لم تُحفظ: تُسمّى ومعها روابط المحفوظ — ولا تُعرض فترةٌ أو قسمٌ غيرها")
ok(res.get("queuedBar") and "2 عملية" in res.get("queuedBar", "") or "3 عملية" in res.get("queuedBar", ""),
   f"التسجيل والجهاز مطفأ: «{res.get('queuedBar')}»")
ok(res.get("qdMsg"), "«محفوظة على الجوال — تُسجَّل في دفاتر المصنع وحدها حين يعود جهاز المصنع»")
ok(res.get("afterItems") == 1 and res.get("rejText"), f"عاد الجهاز: أُرسلت وحدها، والمرفوضة باقية بسببها: {res.get('rejText')}")
ok("[إزالة]" in (res.get("rejBar") or ""), "شريط المرفوضة مع [إزالة]")
rows = db("SELECT note FROM invoices WHERE note LIKE '%offline-%' OR note LIKE '%dup-test%' OR note LIKE '%neg-test%'")
notes = sorted(r[0] for r in rows)
print("DBG notes", notes, flush=True)
ok(sum("offline-1" in n for n in notes) == 2 and sum("offline-2" in n for n in notes) == 2
   and not any("neg-test" in n for n in notes), "كل عملية سُجّلت مرةً واحدة (قيدٌ بطرفيه)، والسالبة رُفضت")
d = res.get("dup") or [{}, {}]
ok(d[0].get("ok") and d[1].get("dup") and sum("dup-test" in n for n in notes) == 2,
   "الرقم الفريد نفسه مرتين: الثانية «سُجّلت من قبل» ولا تُكرَّر")
nz = db("SELECT user, ids FROM web_nonces")
ok(len(nz) >= 3 and all(u == "رابط المدير" for u, _i in nz), f"الأرقام الفريدة في web_nonces بالمستخدم «رابط المدير»: {len(nz)}")
ok(res.get("csrf") == 403, f"نموذجٌ بلا رمز الجهاز يُرفض: {res.get('csrf')}")
ok(res.get("pushSecs") is not None and res.get("pushSecs") <= 9, f"تغييرٌ على الجهاز ظهر على الجوال وحده خلال {res.get('pushSecs')} ث")
ok(res.get("locked"), "لوحةٌ مقفلة: «هذه اللوحة مقفلة، يرجى إدخال الرمز»")
ok(res.get("goneCaches") == 0, f"رابطٌ تغيّر: مُسحت نسخة الجوال ({res.get('goneCaches')})")
print("PHASE", "OK" if all(results) else "FAIL", f"{sum(results)}/{len(results)}", flush=True)
os._exit(0)
