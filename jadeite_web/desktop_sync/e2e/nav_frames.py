# -*- coding: utf-8 -*-
"""(2.17) هل تُرى الشاشة وهي تتكوّن؟ — يصوّر النافذة من عمليةٍ مستقلة أثناء الدخول إلى كل شاشة والخروج منها (بحلقة البرنامج
الحقيقية mainloop)، ويعدّ الصور **الوسيطة**: ليست الواجهة السابقة ولا الشاشة المكتملة.
التشغيل (من desktop_sync، على ويندوز أو تحت xvfb):
    python e2e/nav_frames.py <desktop_sync> <build> 1366x768 [out]
السطر: NAV اسم الشاشة | دخول: زمن الاكتمال وعدد الصور الوسيطة | خروج: كذلك"""
import os, sys, time, pickle, subprocess, tempfile

if sys.argv[1] == "--grab":
    from PIL import ImageGrab
    w, h, secs, out = int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    frames, end, last = [], time.time() + secs, None
    open(out + ".ready", "w").close()
    while time.time() < end and not os.path.exists(out + ".stop"):
        t = time.time()
        try:
            kw = {"include_layered_windows": True} if os.name == "nt" else {}     # الستارة نافذة طبقية: تُصوَّر كما تراها العين
            im = ImageGrab.grab(bbox=(0, 0, w, h), **kw).convert("L").reduce(4).tobytes()
        except Exception:
            continue
        if im != last:
            frames.append((t, im)); last = im
    pickle.dump(frames, open(out + ".tmp", "wb")); os.replace(out + ".tmp", out)
    sys.exit(0)

DESK, BUILD = sys.argv[1], sys.argv[2]
W, H = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1366x768").split("x"))
if os.name == "nt":
    import ctypes
    W, H = min(W, ctypes.windll.user32.GetSystemMetrics(0)), min(H, ctypes.windll.user32.GetSystemMetrics(1))
    print(f"SCREEN {W}x{H}", flush=True)
OUT = sys.argv[4] if len(sys.argv) > 4 else ""
TMP = tempfile.mkdtemp()
for k in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA"):
    os.environ[k] = TMP
import importlib.util, random, sqlite3
sys.path.insert(0, DESK); os.chdir(DESK)
import tkinter.messagebox as mb
for n in ("showinfo", "showwarning", "showerror"):
    setattr(mb, n, lambda *a, **k: None)
mb.askyesno = lambda *a, **k: False
spec = importlib.util.spec_from_file_location("app", os.path.join(DESK, BUILD) if not os.path.isabs(BUILD) else BUILD)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
G = mod.GoldSystemApp
for n in ("schedule_cloud_backup", "run_cloud_sync_cycle", "check_unclosed_previous_periods", "schedule_permission_refresh",
          "start_live_view", "live_auto_tick"):
    setattr(G, n, lambda self, *a, **k: None)
CID = "11111111-2222-3333-4444-555555555555"
os.makedirs(os.path.dirname(mod.client_db_path(CID)), exist_ok=True)
app = G(client_id=CID, client_name="مصنع", initial_can_edit=True)
app.geometry(f"{W}x{H}+0+0")
raised, phases = [0, 0], {"تصوير": [], "انتقال": [], "رسم": [], "المجموع": []}      # كم مرة رُفعت الستارة وظهرت فعلاً، وأزمنتها
if hasattr(mod, "ScreenCurtain"):
    _raise, _lower, _drop = mod.ScreenCurtain.raise_, mod.ScreenCurtain.lower, mod.ScreenCurtain.drop

    def _count(self):
        had, t = self.hwnd, time.perf_counter()
        _raise(self); raised[0] += 1; raised[1] += self.hwnd is not None and had is None
        if self.depth == 1: self._t = (t, time.perf_counter()); phases["تصوير"].append(self._t[1] - t)

    def _low(self):
        t = time.perf_counter()
        if self.depth == 1 and hasattr(self, "_t"): phases["انتقال"].append(t - self._t[1]); self._t2 = t
        _lower(self)

    def _dr(self):
        if self.hwnd is not None and hasattr(self, "_t2"):
            t = time.perf_counter(); phases["رسم"].append(t - self._t2); phases["المجموع"].append(t - self._t[0])
        _drop(self)
    mod.ScreenCurtain.raise_, mod.ScreenCurtain.lower, mod.ScreenCurtain.drop = _count, _low, _dr
random.seed(5)
MFG, ASM = [f"مصنّع {i}" for i in range(1, 13)], [f"مركّب {i}" for i in range(1, 7)]
for cat, names in (("المصنعين", MFG), ("المركبين", ASM), ("الموردين", ["مورد 1", "مورد 2"])):
    for nm in names:
        app.categories.setdefault(cat, []).append(nm); app.save_name_to_db(nm, cat)
P, rows, i = app.current_display_month, [], app.invoice_counter
for nm in MFG + ASM:
    for r in range(1, 13):
        s, sn = random.uniform(50, 300), str(random.randint(10000, 99999))
        for typ, w in (("صرف ذهب", s), ("قبض ذهب", s * .97)):
            i += 1
            rows.append((i, f"{P}-0{random.randint(1, 9)} 10:00:00", nm, typ, round(w, 2), 0.0, 0.0, "", "ACTIVE", 0.0, sn, str(r), "", P, ""))
with sqlite3.connect(app.db_path) as c:
    c.executemany("INSERT INTO invoices (invoice_id, date_time, name, op_type, weight, before_w, after_w, note, settled_status, trees_count, "
                  "set_number, row_number, manual_no, period, sale_kind) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
app.load_data_from_db(); app.recalculate_all()
SCREENS = [s[0] for s in app.SIDEBAR_PRIMARY + app.SIDEBAR_SECONDARY]
# (الاسم، دخول/خروج/داخل، الفعل): كل شاشة دخولاً وخروجاً، ثم التنقل داخل الشاشات (الأقسام والتبويبات)
ACTS = [x for n in SCREENS for x in ((n, "in", lambda n=n: app.navigate_to_screen(n)), (n, "out", lambda: app.tabview._go_home()))]
ACTS += [("مراحل التصنيع", "in", lambda: app.navigate_to_screen("مراحل التصنيع"))]
ACTS += [(f"قسم {c}", "inner", lambda c=c: app.switch_op_stage(c)) for c in ("الكاستنج", "المركبين", "التلميع", "التلميع/البف", "المصنعين")]
ACTS += [("صناديق الخياس", "in", lambda: app.navigate_to_screen("صناديق الخياس"))]
ACTS += [(f"خياس {c}", "inner", lambda c=c: app.switch_category_view(c)) for c in ("المركبين", "الكاستنج", "المصنعين")]
ACTS += [("المبيعات", "in", lambda: app.navigate_to_screen("المبيعات"))]
ACTS += [(f"المبيعات/{c}", "inner", lambda c=c: app.switch_sales_subtab(c)) for c in ("العمليات", "المعلقات", "المبيعات")]
marks, GAP = [], 750
out = os.path.join(TMP, "frames.pkl")
grab = None


def warmed():
    return all(not app.screen_needs_warm(n) for n in SCREENS)


def probe():
    """على ويندوز: صورة النافذة من سطحها (GetDCEx) = صورتها من الشاشة؟ وزمن كلٍّ منهما"""
    import ctypes
    from PIL import Image, ImageGrab
    c = mod.ScreenCurtain(app); u, g = c.api["u"], c.api["g"]
    x, y, w, h = app.winfo_rootx(), app.winfo_rooty(), app.winfo_width(), app.winfo_height()
    out = {}
    for name in ("الشاشة", "النافذة"):
        t = []
        for _ in range(5):
            a = time.perf_counter(); scr = u.GetDC(None); mem = g.CreateCompatibleDC(scr); bmp = g.CreateCompatibleBitmap(scr, w, h); old = g.SelectObject(mem, bmp)
            src = scr if name == "الشاشة" else u.GetDCEx(c._owner(), None, 2)
            g.BitBlt(mem, 0, 0, w, h, src, x if name == "الشاشة" else 0, y if name == "الشاشة" else 0, 0x00CC0020)
            t.append((time.perf_counter() - a) * 1000)
            head = (ctypes.c_uint32 * 10)(40, w, ctypes.c_uint32(-h & 0xFFFFFFFF).value, 1 | (32 << 16), 0, 0, 0, 0, 0, 0)
            buf = ctypes.create_string_buffer(w * h * 4); g.SelectObject(mem, old)
            G2 = ctypes.WinDLL("gdi32"); G2.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
            G2.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(head), 0)
            g.DeleteObject(bmp); g.DeleteDC(mem); u.ReleaseDC(c._owner() if name == "النافذة" else None, src)
            if name == "النافذة": u.ReleaseDC(None, scr)
        out[name] = (Image.frombuffer("RGBX", (w, h), buf.raw, "raw", "BGRX", 0, 1).convert("L"), sorted(t)[2])
    a, b = out["الشاشة"][0].tobytes(), out["النافذة"][0].tobytes()
    same = sum(1 for p, q in zip(a[::7], b[::7]) if abs(p - q) < 8) / len(a[::7])
    print(f"PROBE تطابق الصورتين {same:.1%} — الزمن: الشاشة {out['الشاشة'][1]:.1f} م.ث، النافذة {out['النافذة'][1]:.1f} م.ث", flush=True)


def begin(tries=0):
    global grab
    if not warmed() and tries < 200:
        return app.after(150, begin, tries + 1)
    print(f"WARM {warmed()} بعد {tries * 0.15:.1f} ث", flush=True)
    if os.name == "nt" and hasattr(mod, "ScreenCurtain"):
        try:
            probe()
        except Exception as e:
            print("PROBE", type(e).__name__, e, flush=True)
    grab = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--grab", str(W), str(H), str(len(ACTS) * GAP / 1000 + 15), out],
                            env=dict(os.environ))
    app.after(200, wait_grab)


def wait_grab(tries=0):
    if not os.path.exists(out + ".ready") and tries < 100:
        return app.after(100, wait_grab, tries + 1)
    app.after(700, step, 0)


def step(k):
    if k >= len(ACTS):
        open(out + ".stop", "w").close()
        return app.after(300, app.quit)
    name, way, act = ACTS[k]
    marks.append((time.time(), name, way))
    act()
    app.after(GAP, step, k + 1)


app.after(500, begin)
app.after(130000, app.quit)
app.mainloop()
if grab is not None:
    grab.wait(40)
frames = pickle.load(open(out, "rb"))
gw, gh = (W + 3) // 4, (H + 3) // 4
use = gw * (gh - 20)                           # بلا الشريط السفلي (سعر الذهب والميزان يتغيّران وحدهما)


def diff(a, b):
    return sum(1 for x, y in zip(a[:use:3], b[:use:3]) if abs(x - y) > 24) / (use / 3)


res, bad_all, t_all, dumped = {}, {"nav": 0, "inner": 0}, {"nav": [], "inner": []}, 0


def dump(tag, raw):
    """صورةٌ صغيرة في سجل التشغيل نفسه (IMG اسم base64) — ملفات GitHub لا تُنزَّل من كل مكان"""
    import base64, io
    from PIL import Image
    buf = io.BytesIO(); Image.frombytes("L", (gw, len(raw) // gw), raw).save(buf, "PNG")
    print(f"IMG {tag} {base64.b64encode(buf.getvalue()).decode()}", flush=True)


for j, (t, name, way) in enumerate(marks):
    t2 = marks[j + 1][0] if j + 1 < len(marks) else t + GAP / 1000
    before = [f for ft, f in frames if ft <= t][-1:]
    win = [(ft, f) for ft, f in frames if t < ft < t2 - 0.02]
    if not before or not win:
        res.setdefault(name, {})[way] = ("—", 0); continue
    start, final = before[0], win[-1][1]
    mids = [(ft, f) for ft, f in win if diff(f, start) > 0.006 and diff(f, final) > 0.006]
    done = next((ft for n_, (ft, f) in enumerate(win) if all(diff(g, final) <= 0.006 for _x, g in win[n_:n_ + 6])), win[-1][0])
    res.setdefault(name, {})[way] = (round((done - t) * 1000), len(mids))
    kind = "inner" if way == "inner" else "nav"
    if way == "inner": print(f"NAVIN {name}: {round((done - t) * 1000)} م.ث ({len(mids)} وسيطة)", flush=True)
    if j < 4 or mids:
        print(f"  {j:02d} {way}: " + " ".join(f"{(ft - t) * 1000:.0f}:{diff(f, start) * 100:.0f}/{diff(f, final) * 100:.0f}" for ft, f in win[:14]), flush=True)
    bad_all[kind] += len(mids); t_all[kind].append((done - t) * 1000)
    if os.environ.get("NAV_DUMP") and mids and dumped < 6:
        dumped += 1; dump(f"{j:02d}_{way}_mid", mids[len(mids) // 2][1]); dump(f"{j:02d}_{way}_end", final)
    if OUT and mids:
        from PIL import Image
        os.makedirs(OUT, exist_ok=True)
        Image.frombytes("L", (len(final) // gh, gh), mids[len(mids) // 2][1]).save(os.path.join(OUT, f"{j:02d}_{way}.png"))
for name in SCREENS:
    a, b = res.get(name, {}).get("in", ("—", 0)), res.get(name, {}).get("out", ("—", 0))
    print(f"NAV {name}: دخول {a[0]} م.ث ({a[1]} وسيطة) | خروج {b[0]} م.ث ({b[1]} وسيطة)", flush=True)
rate = len(frames)
med = lambda x: sorted(x)[len(x) // 2] if x else 0
for kind, label in (("nav", "دخول وخروج"), ("inner", "داخل الشاشات")):
    print(f"NAVSUM {label}: الصور الوسيطة {bad_all[kind]} في {len(t_all[kind])} انتقالاً، الوسط {med(t_all[kind]):.0f} م.ث، الأبطأ "
          f"{max(t_all[kind] or [0]):.0f} م.ث", flush=True)
print(f"NAVSUM الستارة {raised[1]}/{raised[0]} باقية={getattr(getattr(app, '_curtain', None), 'hwnd', None)}، صورٌ مختلفة {rate} — أزمنتها (م.ث): "
      + "، ".join(f"{k} {med(v) * 1000:.0f} (الأقصى {max(v or [0]) * 1000:.0f})" for k, v in phases.items()), flush=True)
os._exit(0)
