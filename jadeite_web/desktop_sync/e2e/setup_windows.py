# -*- coding: utf-8 -*-
"""ملفا التثبيت (العميل والمدير) على ويندوز حقيقي، بالخطوات التي يفعلها المستخدم:
جهازٌ عليه بيانات من البرنامج القديم ← التثبيت بالنقر ← الفتح من أيقونة سطح المكتب ← كل الشاشات والطباعة من البرنامج المثبَّت
← تحديث ‎.jup من داخله ← التثبيت مرةً أخرى وهو مفتوح ← الإزالة. والبيانات كما هي بعد كل خطوة.
التشغيل (على ويندوز، من desktop_sync):   python e2e/setup_windows.py <desktop_sync> <مجلد ملفي التثبيت>
(للتجربة على لينكس: python e2e/setup_windows.py <desktop_sync> --driver client <مجلد فارغ> — سائق الشاشات وحده بلا تثبيت)"""
import base64, glob, hashlib, importlib.util, io, json, os, re, shutil, sqlite3, subprocess, sys, tempfile, time

DESK = os.path.abspath(sys.argv[1])
CID = "22222222-3333-4444-5555-666666666666"
SRC = {"client": "rageh-CLIENT.py", "admin": "rageh-1-34-14-cloud.py"}
FOLDER = {"client": "FactorySystem", "admin": "FactorySystemAdmin"}
TITLE = {"client": "نظام المصنع", "admin": "نظام المصنع - المدير"}
ROWS = 240


def load(kind="client", desk=DESK):
    """البرنامج من مصدره (بلا نافذة) — لدوالّه: قاعدة الحساب وتثبيت الحزمة"""
    os.chdir(desk); sys.path.insert(0, desk)
    spec = importlib.util.spec_from_file_location("app", os.path.join(desk, SRC[kind]))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


# ───── أوامر في عمليةٍ مستقلة ─────
if len(sys.argv) > 2 and sys.argv[2] == "--seed":          # بيانات الحساب كما يتركها البرنامج القديم على الجهاز
    import tkinter.messagebox as mb
    for n in ("showinfo", "showwarning", "showerror"):
        setattr(mb, n, lambda *a, **k: None)
    mb.askyesno = lambda *a, **k: False
    mod = load()
    for n in dir(mod):
        if n.startswith("cloud_") and callable(getattr(mod, n)):
            setattr(mod, n, lambda *a, **k: None)
    G = mod.GoldSystemApp
    for n in ("schedule_cloud_backup", "run_cloud_sync_cycle", "check_unclosed_previous_periods", "schedule_permission_refresh",
              "start_live_view", "live_auto_tick"):
        setattr(G, n, lambda self, *a, **k: None)
    os.makedirs(os.path.dirname(mod.client_db_path(CID)), exist_ok=True)
    app = G(client_id=CID, client_name="مصنع", initial_can_edit=True)
    names = [f"مصنّع {i}" for i in range(1, 7)]
    for nm in names:
        app.categories.setdefault("المصنعين", []).append(nm); app.save_name_to_db(nm, "المصنعين")
    P = app.current_display_month
    with sqlite3.connect(app.db_path) as c:
        c.executemany("INSERT INTO invoices (invoice_id, date_time, name, op_type, weight, before_w, after_w, note, settled_status, "
                      "trees_count, set_number, row_number, manual_no, period, sale_kind) VALUES (?,?,?,?,?,0,0,'','ACTIVE',0,?,?,'',?,'')",
                      [(1000 + i, f"{P}-0{i % 9 + 1} 10:00:00", names[i % 6], "قبض ذهب" if i % 2 else "صرف ذهب",
                        50 + i, str(20000 + i // 2), str(i // 12 + 1), P) for i in range(ROWS)])
    print("SEED " + app.db_path, flush=True)
    os._exit(0)
if len(sys.argv) > 2 and sys.argv[2] == "--hot":           # تثبيت حزمة ‎.jup بدالّة البرنامج نفسها
    mod = load(sys.argv[4])
    print("HOT", mod.install_hot_package(mod.read_jup_package(sys.argv[3]), sys.argv[4]), flush=True)
    os._exit(0)

# ───── حزمتا التجربة: الأولى تفتح الشاشات من داخل البرنامج المثبَّت ثم تحدّثه إلى الثانية ─────
DRIVER = r'''
import json, os, sys, tempfile, time, traceback, types
OUT = os.path.join(tempfile.gettempdir(), "setup_test_@KIND@.json")
if os.path.exists(OUT):
    os._exit(0)
res, errs = {"exe": sys.executable, "hot": bool(getattr(sys, "_jadeite_hot_running", False)),
             "embedded": getattr(sys, "_jadeite_embedded", None), "meipass": getattr(sys, "_MEIPASS", "")}, []
_app = None
try:
    import tkinter.messagebox as mb
    said = []
    for n in ("showinfo", "showwarning", "showerror"):
        setattr(mb, n, lambda *a, _n=n, **k: said.append([_n] + [str(x)[:200] for x in a[:2]]))
    mb.askyesno = mb.askokcancel = lambda *a, **k: False
    entry = os.path.join(os.path.dirname(os.path.abspath(__file__)), "@ENTRY@")
    mod = types.ModuleType("app"); mod.__file__ = entry; sys.modules["app"] = mod
    exec(program_code(entry), mod.__dict__)
    res["version"], res["key"], res["root"] = mod.APP_VERSION, mod.SUPABASE_SECRET_KEY, mod.hot_update_root()
    own = mod.embedded_client_package()
    res["client_jup"] = mod.read_jup_package(own)["build"] if own else None
    res["sb"] = type(mod._sb_create_client(mod.SUPABASE_URL, mod.SUPABASE_PUBLISHABLE_KEY)).__name__
    import serial.tools.list_ports, reportlab.graphics.barcode
    for n in dir(mod):
        if n.startswith("cloud_") and callable(getattr(mod, n)):
            setattr(mod, n, lambda *a, **k: None)
    G = mod.GoldSystemApp
    for n in ("schedule_cloud_backup", "run_cloud_sync_cycle", "check_unclosed_previous_periods", "schedule_permission_refresh",
              "start_live_view", "live_auto_tick"):
        setattr(G, n, lambda self, *a, **k: None)
    opened = []
    G._open_file = lambda self, p: opened.append(p)
    app = _app = G(client_id="@CID@", client_name="مصنع", initial_can_edit=True)
    app.report_callback_exception = lambda *a: errs.append("".join(traceback.format_exception(*a))[-900:])

    def pump(secs):
        end = time.time() + secs
        while time.time() < end:
            app.update(); time.sleep(0.02)
    pump(1.5)
    res["rows"] = sum(len(v) for v in [app.invoices]) if isinstance(getattr(app, "invoices", None), (list, dict)) else None
    import sqlite3
    with sqlite3.connect(app.db_path) as c:
        res["db"], res["db_rows"] = app.db_path, c.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
    res["screens"] = []
    for s in app.SIDEBAR_PRIMARY + app.SIDEBAR_SECONDARY:
        t = time.time(); app.navigate_to_screen(s[0]); app.update(); res["screens"].append([s[0], round(time.time() - t, 2)]); pump(0.25)
        if s[0] == "مراحل التصنيع":
            flag = os.path.join(tempfile.gettempdir(), "setup_shot_@KIND@")        # الصورة تأخذها عملية الاختبار
            pump(0.6); open(flag, "w").close(); pump(2.5)
    app.print_generic_table_screen("تجربة", ["الاسم", "الوزن"], [2, 1], [["مصنّع 1", "12.50"]], "setup_test")
    res["pdf"] = [os.path.getsize(p) for p in opened if p.endswith(".pdf") and os.path.isfile(p)]
    nxt = os.path.join(tempfile.gettempdir(), "setup_next_@KIND@.jup")
    if os.path.isfile(nxt):
        mod.install_hot_package(mod.read_jup_package(nxt))
        res["updated_to"] = mod.read_hot_pointer()["version"]
    res["said"] = said
except BaseException:
    errs.append(traceback.format_exc()[-1500:])
res["errors"] = errs
with open(OUT + ".tmp", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False)
os.replace(OUT + ".tmp", OUT)
if _app is not None and res.get("updated_to"):
    _app._relaunch()                    # كزر «تحديث»: يُغلق ويُفتح الإصدار الجديد وحده
os._exit(0)
'''
NEXT = r'''
import json, os, sys, tempfile
with open(os.path.join(tempfile.gettempdir(), "setup_next_@KIND@.json"), "w", encoding="utf-8") as f:
    json.dump({"exe": sys.executable, "version": "@VERSION@", "pid": os.getpid()}, f)
'''


def make_package(kind, patch, out, driver):
    """حزمة ‎.jup حقيقية من نسخةٍ مؤقتة للمشروع برقمٍ أحدث"""
    base = tempfile.mkdtemp()
    desk = os.path.join(base, "desk")
    shutil.copytree(DESK, desk, ignore=shutil.ignore_patterns("dist", "build", "perf", "__pycache__", "e2e", "*.jup", "*.exe"))
    src = os.path.join(desk, SRC["admin"])
    text = io.open(src, encoding="utf-8").read()
    old = re.search(r'^APP_VERSION = "([^"]+)"', text, re.M).group(1)
    version = ".".join(old.split(".")[:2] + [str(patch)])
    io.open(src, "w", encoding="utf-8", newline="\n").write(text.replace(f'APP_VERSION = "{old}"', f'APP_VERSION = "{version}"', 1))
    spec = importlib.util.spec_from_file_location(f"mup_{kind}_{patch}", os.path.join(desk, "make_update_package.py"))
    mup = importlib.util.module_from_spec(spec); spec.loader.exec_module(mup)
    code = mup.LAUNCHER_CODE
    head, tail = code.split('\n\n__file__ = ', 1)
    extra = (DRIVER if driver else NEXT).replace("@KIND@", kind).replace("@CID@", CID).replace("@VERSION@", version)
    mup.LAUNCHER_CODE = head + "\n" + extra + "\n\n__file__ = " + tail
    path = mup.build_package(kind, os.path.join(base, "out"), allow_missing_notes=True)
    shutil.copy2(path, out)
    shutil.rmtree(base, ignore_errors=True)
    return version


results = []


def ok(cond, text):
    results.append(bool(cond)); print(("✔ " if cond else "✘ ") + text, flush=True)
    return bool(cond)


def image(tag, im, width=900):
    """الصورة في سجل التشغيل (ملفات GitHub لا تُنزَّل من كل مكان): IMG الاسم الجزء/الأجزاء base64"""
    im = im.convert("RGB")
    im = im.resize((width, im.height * width // im.width)).quantize(48)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    parts = [data[i:i + 6000] for i in range(0, len(data), 6000)]
    for i, p in enumerate(parts, 1):
        print(f"IMG {tag} {i}/{len(parts)} {p}", flush=True)


if sys.argv[2] == "--driver":                              # لينكس/ويندوز بلا تثبيت: السائق وحده يعمل؟
    kind, work = sys.argv[3], os.path.abspath(sys.argv[4])
    os.makedirs(os.path.join(work, "data"), exist_ok=True); os.makedirs(os.path.join(work, "tmp"), exist_ok=True)
    env = dict(os.environ, LOCALAPPDATA=os.path.join(work, "data"), TMPDIR=os.path.join(work, "tmp"), TEMP=os.path.join(work, "tmp"),
               TMP=os.path.join(work, "tmp"))
    seed = subprocess.Popen([sys.executable, os.path.abspath(__file__), DESK, "--seed"], env=env)
    v = make_package(kind, 98, os.path.join(work, "p1.jup"), True)
    v2 = make_package(kind, 99, os.path.join(work, "tmp", f"setup_next_{kind}.jup"), False)
    seed.wait(120)
    subprocess.run([sys.executable, os.path.abspath(__file__), DESK, "--hot", os.path.join(work, "p1.jup"), kind], env=env, check=True)
    entry = {"client": "start_client.py", "admin": "start_admin.py"}[kind]
    subprocess.run([sys.executable, os.path.join(work, "data", "JadeiteERP", "App", kind, v, entry)], env=env, timeout=150)
    res = json.load(open(os.path.join(work, "tmp", f"setup_test_{kind}.json"), encoding="utf-8"))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0 if not res["errors"] and res.get("updated_to") == v2 and res.get("db_rows") == (ROWS if kind == "client" else 0) else 1)

# ═════════════════════════ ويندوز ═════════════════════════
import ctypes
from ctypes import wintypes
from PIL import ImageGrab

DIST = os.path.abspath(sys.argv[2])
U, K, SH = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32"), ctypes.WinDLL("shell32")
K.OpenProcess.restype = wintypes.HANDLE; K.CloseHandle.argtypes = [wintypes.HANDLE]
K.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
K.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
U.SendMessageW.argtypes = U.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
LOCAL, TEMP = os.environ["LOCALAPPDATA"], tempfile.gettempdir()
DATA = os.path.join(LOCAL, "JadeiteERP")


def known(csidl):
    buf = ctypes.create_unicode_buffer(520); SH.SHGetFolderPathW(None, csidl, None, 0, buf)
    return buf.value


DESKTOP, PROGRAMS = known(0x10), known(0x02)


def app_exe(kind):
    return os.path.join(LOCAL, "Programs", FOLDER[kind], FOLDER[kind] + ".exe")


def links(kind):
    return [os.path.join(DESKTOP, TITLE[kind] + ".lnk"), os.path.join(PROGRAMS, TITLE[kind] + ".lnk")]


def image_of(pid):
    h = K.OpenProcess(0x1000, False, pid)
    if not h:
        return ""
    buf, n = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
    good = K.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)); K.CloseHandle(h)
    return buf.value if good else ""


ENUM = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)


def text_of(h):
    b = ctypes.create_unicode_buffer(512); U.GetWindowTextW(h, b, 512); return b.value


def class_of(h):
    b = ctypes.create_unicode_buffer(256); U.GetClassNameW(h, b, 256); return b.value


def windows(match):
    """النوافذ الظاهرة: (hwnd, pid, العنوان، الصنف، مسار البرنامج) التي يقبلها match(المسار، الصنف)"""
    out = []

    def cb(h, _l):
        if U.IsWindowVisible(h):
            pid = wintypes.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(pid))
            path = image_of(pid.value)
            if match(path, class_of(h)):
                out.append((h, pid.value, text_of(h), class_of(h), path))
        return True
    U.EnumWindows(ENUM(cb), 0)
    return out


def app_windows(kind):
    want = os.path.normcase(app_exe(kind))
    return [w for w in windows(lambda p, c: os.path.normcase(p) == want) if w[2]]


def wait(fn, secs, gap=0.1):
    end = time.time() + secs
    while time.time() < end:
        v = fn()
        if v:
            return v
        time.sleep(gap)
    return None


def kill(kind):
    name = FOLDER[kind] + ".exe"
    subprocess.run(["taskkill", "/F", "/T", "/IM", name], capture_output=True)
    wait(lambda: name.lower() not in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower(), 15)


def buttons(wiz):
    out = []

    def cb(h, _l):
        if U.IsWindowVisible(h) and U.IsWindowEnabled(h) and class_of(h) == "TNewButton":
            out.append((h, text_of(h).replace("&", "")))
        return True
    U.EnumChildWindows(wiz, ENUM(cb), 0)
    return out


def setup_file(kind):
    found = glob.glob(os.path.join(DIST, "**", {"client": "Factory-Client-Setup-*.exe", "admin": "Factory-Admin-Setup-*.exe"}[kind]), recursive=True)
    assert len(found) == 1, found
    return found[0]


def silent(kind, log):
    t = time.time()
    p = subprocess.run([setup_file(kind), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={os.path.join(TEMP, log)}"], timeout=240)
    return p.returncode, time.time() - t


def by_hand(kind):
    """التثبيت كما يفعله المستخدم: نقرتان على الملف ثم زر التثبيت ثم الإنهاء (وخيار التشغيل مُعلَّم)"""
    proc = subprocess.Popen([setup_file(kind)])
    seen, clicks, t0, last = [], [], time.time(), None
    while time.time() - t0 < 240 and proc.poll() is None:
        wiz = windows(lambda p, c: c == "TWizardForm")
        if not wiz:
            time.sleep(0.2); continue
        h = wiz[0][0]
        go = [(b, t) for b, t in buttons(h) if not re.search(r"إلغاء|رجوع|السابق|Cancel|Back", t)]
        if not go:
            time.sleep(0.2); continue
        page = go[0][1]
        if page != last:
            time.sleep(0.8)
            r = wintypes.RECT(); U.GetWindowRect(h, ctypes.byref(r))
            U.SetForegroundWindow(h); time.sleep(0.3)
            image(f"wizard_{kind}_{len(seen) + 1}", ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom)), 600)
            seen.append(f"{text_of(h)} [{' | '.join(t for _b, t in buttons(h))}]"); last = page
        clicks.append(page); U.PostMessageW(go[0][0], 0x00F5, None, None)          # BM_CLICK
        time.sleep(1.2)
    return proc.wait(30), seen, len(seen), time.time() - t0


def full_size(h):
    r = wintypes.RECT(); U.GetWindowRect(h, ctypes.byref(r))
    w, hgt = U.GetSystemMetrics(0), U.GetSystemMetrics(1)
    return (r.right - r.left) >= w * 0.98 and (r.bottom - r.top) >= hgt * 0.90, f"{r.right - r.left}x{r.bottom - r.top} من {w}x{hgt}"


def open_icon(kind, secs=60):
    """نقرتان على أيقونة سطح المكتب ← النافذة، والزمن"""
    t = time.time(); os.startfile(links(kind)[0])
    w = wait(lambda: app_windows(kind), secs, 0.03)
    return w, round(time.time() - t, 2)


def sha(path):
    """بصمة كل ما في القاعدة: الجداول والصفوف (لا بايتات الملف: دمج ملف WAL يغيّرها بلا تغيير بيانات)"""
    c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return hashlib.sha256("\n".join(c.iterdump()).encode()).hexdigest()
    finally:
        c.close()


def rows(db):
    c = sqlite3.connect(db)
    try:
        return c.execute("SELECT COUNT(*), ROUND(SUM(weight), 2) FROM invoices").fetchone()
    finally:
        c.close()


U.SetProcessDPIAware()
me = [sys.executable, os.path.abspath(__file__), DESK]
print("— جهازٌ عليه بيانات من البرنامج القديم، وحزم التجربة", flush=True)
seed = subprocess.Popen(me + ["--seed"], stdout=subprocess.PIPE, text=True, encoding="utf-8")
P1 = {k: os.path.join(TEMP, f"p1_{k}.jup") for k in SRC}
V1, V2 = {}, {}
for k in SRC:
    V1[k] = make_package(k, 98, P1[k], True)
    V2[k] = make_package(k, 99, os.path.join(TEMP, f"setup_next_{k}.jup"), False)
DB = seed.communicate(timeout=180)[0].split("SEED ", 1)[1].splitlines()[0].strip()
seeded, before = rows(DB), sha(DB)
print(f"   {DB}: {seeded[0]} حركة", flush=True)
keyfile = os.path.join(DATA, "admin_secret.key")
old_key = os.path.join(os.environ["USERPROFILE"], "Downloads", "برنامج المدير", "admin_secret.key")
os.makedirs(os.path.dirname(old_key), exist_ok=True)
io.open(old_key, "w", encoding="utf-8").write("not-a-real-key-1")

print("— التثبيت", flush=True)
code, pages, n, secs = by_hand("client")
ok(code == 0 and n >= 2, f"نسخة العميل بالنقر: {n} نوافذ في {secs:.0f} ث — {' ← '.join(pages)}")
w = wait(lambda: app_windows("client"), 40)
ok(w, "زر الإنهاء فتح البرنامج" + (f": «{w[0][2]}»" if w else ""))
if w:
    time.sleep(4)
    w = app_windows("client")
    good, size = full_size(w[0][0])
    ok(good, f"شاشة الدخول بملء الشاشة ({size})")
    image("login_client", ImageGrab.grab())
kill("client")
code, secs = silent("admin", "admin1.log")
ok(code == 0, f"نسخة المدير: رمز الخروج {code} في {secs:.0f} ث")
for k in SRC:
    ok(os.path.isfile(app_exe(k)) and all(os.path.isfile(p) for p in links(k)), f"{k}: البرنامج واختصارا «{TITLE[k]}» في مكانهما")
ok(sha(DB) == before, "قاعدة البيانات كما هي بعد التثبيت (بصمة كل جداولها نفسها)")
ok(os.path.isfile(keyfile) and io.open(keyfile, encoding="utf-8").read() == "not-a-real-key-1", "مفتاح المدير وُجد بجانب برنامجه القديم وانتقل لمجلد البيانات")
ok(os.path.isfile(old_key), "وبقي الأصل مكانه")
inner = os.path.join(os.path.dirname(app_exe("admin")), "_internal", "client.jup")
ok(os.path.isfile(inner) and not os.path.exists(inner.replace(FOLDER["admin"], FOLDER["client"])), "حزمة العملاء داخل نسخة المدير وحدها («📢 نشر للعملاء»)")

print("— الفتح من أيقونة سطح المكتب", flush=True)
for k in SRC:
    times = []
    for _ in range(3):
        w, t = open_icon(k); times.append(t)
        if not w:
            break
        time.sleep(1.5); kill(k)
    ok(w, f"{k}: النافذة خلال {', '.join(map(str, times))} ث")

print("— كل الشاشات والطباعة من داخل البرنامج المثبَّت، ثم التحديث من داخله", flush=True)
for k in SRC:
    subprocess.run(me + ["--hot", P1[k], k], check=True, stdout=subprocess.DEVNULL)
    out, nxt = os.path.join(TEMP, f"setup_test_{k}.json"), os.path.join(TEMP, f"setup_next_{k}.json")
    open_icon(k, 5)
    if wait(lambda: os.path.isfile(os.path.join(TEMP, f"setup_shot_{k}")) or os.path.isfile(out), 60):
        image(f"stages_{k}", ImageGrab.grab(), 1100)
    if not ok(wait(lambda: os.path.isfile(out), 150), f"{k}: البرنامج المثبَّت شغّل الإصدار {V1[k]}"):
        kill(k); continue
    r = json.load(open(out, encoding="utf-8"))
    ok(os.path.normcase(r["exe"]) == os.path.normcase(app_exe(k)) and r["hot"] and r.get("version") == V1[k], f"{k}: من {r['exe']}")
    ok(not r["errors"], f"{k}: بلا أي خطأ" + "".join("\n" + e for e in r["errors"]))
    if k == "client":
        ok(r.get("db_rows") == seeded[0] and os.path.normcase(r.get("db", "")) == os.path.normcase(DB), f"{k}: قرأ بيانات البرنامج القديم ({r.get('db_rows')} حركة)")
    else:                                                  # المدير يعرض مرآة السحابة في مجلدٍ له، ولا يلمس قاعدة العميل على الجهاز
        ok("AdminMirror" in r.get("db", "") and rows(DB) == seeded, "admin: مجلده وحده، وقاعدة العميل على الجهاز لم تُمسّ")
    sc = r.get("screens", [])
    ok(len(sc) >= 10, f"{k}: {len(sc)} شاشة، أبطؤها {max(sc, key=lambda x: x[1]) if sc else '—'}")
    ok(r.get("pdf") and r["pdf"][0] > 5000 and r.get("sb"), f"{k}: ملف طباعة {r.get('pdf')} بايت، ومكتبة السحابة {r.get('sb')}")
    if k == "admin":
        ok(r.get("key") == "not-a-real-key-1" and r.get("client_jup") == "client", "المدير: قرأ مفتاحه ووجد حزمة العملاء")
    else:
        ok(not r.get("key") and r.get("client_jup") is None, "العميل: بلا مفتاح مدير ولا حزمة")
    ran = wait(lambda: os.path.isfile(nxt), 60)
    time.sleep(1)
    m = json.load(open(nxt, encoding="utf-8")) if ran else {}
    w = wait(lambda: app_windows(k), 40)
    ok(w and m.get("version") == V2[k] and os.path.normcase(m.get("exe", "")) == os.path.normcase(app_exe(k)),
       f"{k}: حدّث نفسه إلى {m.get('version')} وفتح وحده" + (f" «{w[0][2]}»" if w else ""))

print("— التثبيت مرةً أخرى والبرنامجان مفتوحان", flush=True)
io.open(keyfile, "w", encoding="utf-8").write("not-a-real-key-2")
for k in SRC:
    stale = os.path.join(os.path.dirname(app_exe(k)), "_internal", "من_إصدار_سابق.txt")
    io.open(stale, "w").write("x")
    was = len(app_windows(k))
    code, secs = silent(k, f"{k}2.log")
    if not ok(code == 0 and was and not os.path.exists(stale), f"{k}: رمز الخروج {code} في {secs:.0f} ث (كان مفتوحاً: {bool(was)})، ومكتبات الإصدار السابق أُزيلت"):
        print(io.open(os.path.join(TEMP, f"{k}2.log"), encoding="utf-8", errors="replace").read()[-2500:], flush=True)
    kill(k)
    if os.path.isfile(os.path.join(TEMP, f"setup_next_{k}.json")):
        os.remove(os.path.join(TEMP, f"setup_next_{k}.json"))
    w, t = open_icon(k)
    ok(w and wait(lambda: os.path.isfile(os.path.join(TEMP, f"setup_next_{k}.json")), 20), f"{k}: فتح بعدها في {t} ث بآخر تحديثٍ مثبَّت ({V2[k]})")
    kill(k)
ok(io.open(keyfile, encoding="utf-8").read() == "not-a-real-key-2", "المفتاح المحفوظ لا يُستبدل")
ok(rows(DB) == seeded, f"البيانات كما هي: {rows(DB)[0]} حركة")

print("— الإزالة", flush=True)
for k, other in (("client", "admin"), ("admin", None)):
    folder = os.path.dirname(app_exe(k))
    subprocess.run([os.path.join(folder, "unins000.exe"), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"], timeout=120)
    gone = wait(lambda: not os.path.exists(app_exe(k)) and not any(os.path.exists(p) for p in links(k)), 40)
    ok(gone, f"{k}: أُزيل البرنامج واختصاراه" + ("" if not os.path.isdir(folder) else f" (بقي: {os.listdir(folder)[:5]})"))
    if other:
        ok(os.path.isfile(app_exe(other)) and all(os.path.isfile(p) for p in links(other)), "ونسخة المدير باقية كما هي")
ok(rows(DB) == seeded and os.path.isfile(keyfile), f"البيانات باقية بعد الإزالة: {rows(DB)[0]} حركة")
print(f"\nSETUP {sum(results)}/{len(results)}", flush=True)
sys.exit(0 if all(results) else 1)
