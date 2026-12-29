# الرابط كما يستعمله المدير: متصفحٌ حقيقي يضغط كل رابطٍ وزرٍّ وصفٍّ وصورةٍ في كل لوحة (بيانات شهرين) — كل نقرةٍ تفتح ما تقوله، ولا نقرة ترجع
# إلى الرئيسية وحدها، ولا صورة لا تظهر، ولا خطأ في المتصفح
import collections, json, subprocess, tempfile, threading
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
fill_month(); app.recalculate_all(); pump(.2); KEY = "testkey-abcdef1234567890"
pend = collections.deque(); srv = mod.LiveViewServer(KEY, pend); srv.secret = mod.live_device_secret(); srv.allow_post = True; PORT = srv.start(0)
app._live = {"server": srv, "pending": pend, "msgs": {}, "nonces": collections.deque(maxlen=500), "tick_at": time.time(), "auto_check_at": time.time() + 1e9}
app._live_tick(); OUTD = os.environ.get("WALK_OUT") or tempfile.mkdtemp()
p = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_walk.js"), f"http://127.0.0.1:{PORT}{mod.LIVE_PATH_PREFIX}/m/{KEY}/", OUTD, os.environ.get("WALK_SECS", "150")], stdout=subprocess.PIPE, text=True, encoding="utf-8")
lines = []; threading.Thread(target=lambda: [lines.append(l.rstrip()) for l in p.stdout], daemon=True).start(); done = 0
while p.poll() is None or done < len(lines):
    pump(.03)
    while done < len(lines):
        l = lines[done]; done += 1
        if l[:2] in ("✔ ", "✘ "): ok(l[0] == "✔", l[2:])
        else: print("  ", l, flush=True)
ok(p.returncode == 0, f"المتصفح أكمل الجولة ({p.returncode})"); ok(not errors, f"بلا خطأ في سجل البرنامج {errors[:2]}")
