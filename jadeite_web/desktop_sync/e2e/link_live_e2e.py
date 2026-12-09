# -*- coding: utf-8 -*-
"""(2.09.1) تجربة متصفحٍ حقيقي: الرابط مفتوح على لابتوب وجهاز المصنع يعمل — كل تغييرٍ يظهر وحده خلال ثوانٍ: والرابط أمامك،
والقائمة محدّدة بعد النقر، وبعد الكتابة في البحث (ولا يتجدّد وأنت تكتب، ويبقى ما كتبت)، ولا يتجدّد نموذجٌ بدأت تعبئته،
واللابتوب نام ثم صحا.
التشغيل (من desktop_sync، ومعه node وplaywright):
  xvfb-run -a python3.12 e2e/link_live_e2e.py $PWD /tmp/out rageh-CLIENT.py 1366x768+0+0 A 11111111-2222-3333-4444-555555555555
"""
import importlib.util, os, sys, time, sqlite3, shutil, json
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


PUSHED = []


def recorder(url, headers):
    """بدل خدمة الإشعارات: يسجّل الإشارة (عنوانها ورؤوسها وجسمها الفارغ) ويخبر المتصفح"""
    PUSHED.append({"url": url, "headers": dict(headers), "at": time.time()})
    open(os.path.join(OUT, "pushed_%d" % len(PUSHED)), "w").write(url)
    return 201


PUSH_DIR = os.path.join(OUT, "push")
shutil.rmtree(PUSH_DIR, ignore_errors=True)
PUSH = mod.LivePush(PUSH_DIR, ready=lambda: True, post=recorder)
PUSH.RETRY_AFTER = 6                                   # (للتجربة) بدل 90 ثانية
PUSH.start()


def start(port=0):
    srv = mod.LiveViewServer(KEY, pending)
    srv.secret = SECRET
    srv.push = PUSH
    p = srv.start(port)
    live = app.__dict__.get("_live") or {}
    live.update(server=srv, pending=pending, tick_at=time.time(), auto_check_at=time.time() + 1e9)
    live.setdefault("msgs", {}); live.setdefault("nonces", collections.deque(maxlen=500))
    app._live = live
    return srv, p


srv, PORT = start(0)
app.after(app.LIVE_TICK_MS, app._live_tick)
ctl = os.path.join(OUT, "ctl")
node = subprocess.Popen(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "link_live_e2e.js"), OUT, str(PORT), KEY],
                        env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True,
                                                                       text=True).stdout.strip()))
added_at = None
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
        elif cmd == "add":
            add("أحمد الصائغ", "صرف ذهب", 7.0, "2", "صرف", "88002")
            app.recalculate_all()
            added_at = time.time()
        elif cmd.startswith("addn"):
            n = int(cmd[4:])
            add("أحمد الصائغ", "صرف ذهب", 1.0 + n, str(10 + n), "صرف", str(89000 + n))
            app.recalculate_all()
        elif cmd == "add2":
            add("أحمد الصائغ", "صرف ذهب", 4.0, "3", "صرف", "88003")
            app.recalculate_all()
        open(os.path.join(OUT, "ack_" + cmd), "w").write("1")
pump(1.0)
PUSH.stop()
res = JSON.load(open(os.path.join(OUT, "result.json"))) if os.path.exists(os.path.join(OUT, "result.json")) else {}
print("DBG", JSON.dumps({k: (v if not isinstance(v, str) else v[:300]) for k, v in res.items()}, ensure_ascii=False), flush=True)
print("DBG pushed", [(p["url"], round(p["at"] - (added_at or p["at"]), 1)) for p in PUSHED], flush=True)
print("DBG", JSON.dumps(res, ensure_ascii=False), flush=True)
A, Bq, E = res.get("A_visible") or {}, res.get("B_selectFocused") or {}, res.get("E_wake") or {}
ok(A.get("seen") is not None and A["seen"] <= 5, f"الرابط أمامك: التغيير ظهر وحده خلال {A.get('seen')} ث")
ok(res.get("hasSelect") and Bq.get("seen") is not None and Bq["seen"] <= 6,
   f"القائمة بقيت محدّدة بعد النقر: يظهر أيضاً خلال {Bq.get('seen')} ث (كان لا يظهر أبداً)")
ok(res.get("C_typingReloads") == 0, "تكتب في البحث: لا تتجدّد الصفحة وأنت تكتب")
ok(res.get("C_reloaded") and res.get("C_afterSecs", 99) <= 25 and res.get("C_kept") == "احمد",
   f"ثم تتجدّد بعد {res.get('C_afterSecs')} ث ويبقى ما كتبت «{res.get('C_kept')}»")
ok(res.get("hasNote") and res.get("D_formReloads") == 0, "نموذج تسجيلٍ بدأت تعبئته: لا يتجدّد فيضيع ما كتبت")
ok("آخر تحديث" in (res.get("E_offLive") or "") and res.get("E_staleWhileOff"),
   f"انقطع النت عن اللابتوب: «{(res.get('E_offLive') or '').strip()}» ولا يتغيّر شيء")
ok(E.get("seen") is not None and E["seen"] <= 6 and E.get("reloads", 0) >= 1,
   f"رجع النت: حمّل ما فاته وحده خلال {E.get('seen')} ث")
print("PHASE", "OK" if all(results) else "FAIL", f"{sum(results)}/{len(results)}", flush=True)
os._exit(0)
