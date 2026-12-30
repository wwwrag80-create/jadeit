# (2.18.1) كل اللوحات والأقسام بوقتٍ واحدٍ صحيح: المصنع يعمل ← «مباشر» بوقته الآن في كل صفحة بلا إعادة تحميلٍ متكررة، ومطفأ ← آخر وقتٍ
# اتصل فيه الجوال، والرصيد أعلى الصفحات رقمٌ واحد. ساعة المصنع تُقدَّم هنا (كانت الصفحة تعرض وقت رسمها القديم وتُعاد كل ٤ ثوانٍ)
import collections, datetime as _dt, subprocess, threading, types
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
fill_month(); app.recalculate_all(); pump(.2); KEY = "testkey-abcdef1234567890"; OFF = [0]


class Clock(_dt.datetime):
    @classmethod
    def now(cls, tz=None): return _dt.datetime.now(tz) + _dt.timedelta(minutes=OFF[0])


shim = types.ModuleType("datetime"); shim.__dict__.update(_dt.__dict__); shim.datetime = Clock; mod.datetime = shim; mod.LiveViewServer.CLOUD = ("", ""); pend = collections.deque()


def up(port=0):
    s = mod.LiveViewServer(KEY, pend); s.secret = mod.live_device_secret(); s.allow_post = True; p = s.start(port)
    app._live = {"server": s, "pending": pend, "msgs": {}, "nonces": collections.deque(maxlen=500), "tick_at": time.time(), "auto_check_at": time.time() + 1e9}; app._live_tick(); return s, p


srv, PORT = up()
p = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_time.js"), f"http://127.0.0.1:{PORT}{mod.LIVE_PATH_PREFIX}/m/{KEY}/", CUR, PREV], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
lines = collections.deque(); threading.Thread(target=lambda: [lines.append(l.rstrip()) for l in p.stdout], daemon=True).start(); n = 0
def say(x): p.stdin.write(x + "\n"); p.stdin.flush()
while p.poll() is None or lines:
    pump(.02)
    while lines:
        l = lines.popleft()
        if l.startswith("@@clock"): OFF[0] += int(l.split()[1]); say(Clock.now().strftime("%Y-%m-%d %H:%M"))
        elif l == "@@now": say(Clock.now().strftime("%Y-%m-%d %H:%M"))
        elif l == "@@add": n += 1; w = f"{70 + n}.{n}3"; worker("المصنعين")(name="أحمد", day=5, set=str(20 + n), صرف_ذهب=w); app.update(); say(w)
        elif l == "@@sig": say(app.live_data_sig())
        elif l == "@@bal": b = app.live_bal_info(); say(b["t"] + "|" + b["w"])
        elif l == "@@off": srv.stop(); app._live = None; say("ok")
        elif l == "@@on": srv, PORT = up(PORT); say("ok")
        elif l[:2] in ("✔ ", "✘ "): ok(l[0] == "✔", l[2:])
        else: print("  ", l, flush=True)
ok(p.returncode == 0, f"المتصفح أكمل ({p.returncode})"); ok(not errors, f"بلا خطأ في سجل البرنامج {errors[:2]}")
