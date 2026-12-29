# (2.18) «مباشر» على إنترنتٍ بطيء أو متقطع أو يقطع الطلب المعلّق: الجديد يظهر، والمصنع يعود فيعود «مباشر» خلال ثوانٍ (كان 27 ثانية أو لا يعود)
# LAT رحلة الاتصال بالثواني، DROP نسبة ما ينقطع، HOLD أقصى عمرٍ للاتصال — وبلا متغيّرات: الأحوال الأربع متوازيةً
import collections, subprocess, threading, socket, random
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
fill_month(); app.recalculate_all(); pump(.2); KEY = "testkey-abcdef1234567890"; CASES = {"سريع": (.05, 0, None), "بطيء": (1.5, 0, None), "متقطع": (.5, .2, None), "قاطع": (.3, 0, 5)}
pend = collections.deque()
def up(port=0):
    s = mod.LiveViewServer(KEY, pend); s.secret = mod.live_device_secret(); s.allow_post = True; p = s.start(port)
    app._live = {"server": s, "pending": pend, "msgs": {}, "nonces": collections.deque(maxlen=500), "tick_at": time.time(), "auto_check_at": time.time() + 1e9}; app._live_tick(); return s, p
srv, PORT = up()
# وسيطٌ بطيء كطريق الإنترنت: اتصال جديد = 3 رحلات، وكل جوابٍ رحلة، وسرعة 400 ك.ب/ث
def pipe(a, b, rate):
    try:
        while True:
            d = a.recv(16384)
            if not d: break
            time.sleep(len(d) / rate); b.sendall(d)
    except OSError: pass
    for x in (a, b):
        try: x.shutdown(socket.SHUT_RDWR)
        except OSError: pass
def relay(LAT, DROP, HOLD):
    def conn(c):
        time.sleep(LAT * 1.5)
        if random.random() < DROP: c.close(); return
        try: u = socket.create_connection(("127.0.0.1", PORT), 3)
        except OSError: c.close(); return
        u.settimeout(HOLD); threading.Thread(target=pipe, args=(c, u, 1e9), daemon=True).start(); pipe(u, c, 400e3)
    ls = socket.socket(); ls.bind(("127.0.0.1", 0)); ls.listen(64)
    def acc():
        while True: c, _ = ls.accept(); threading.Thread(target=conn, args=(c,), daemon=True).start()
    threading.Thread(target=acc, daemon=True).start(); return ls.getsockname()[1]


n, waiting, down = 0, [], False; runs = []
for name, case in CASES.items():
    q = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_slow.js"), f"http://127.0.0.1:{relay(*case)}{mod.LIVE_PATH_PREFIX}/m/{KEY}/", name], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    d = collections.deque(); threading.Thread(target=lambda q=q, d=d: [d.append(l.rstrip()) for l in q.stdout], daemon=True).start(); runs.append((name, q, d))
def say(q, x): q.stdin.write(x + "\n"); q.stdin.flush()
END = time.time() + 170
while any(q.poll() is None or d for _n, q, d in runs) and time.time() < END:
    pump(.03); alive = [q for _n, q, _d in runs if q.poll() is None]
    for name, q, d in runs:
        while d:
            l = d.popleft()
            if l == "@@add": n += 1; w = f"{70 + n}.{n % 9 + 1}3"; say(q, w); worker("المصنعين")(name="أحمد", day=5, set=str(20 + n), صرف_ذهب=w); app.update()
            elif l in ("@@off", "@@on"): waiting.append((q, l))
            elif l[:2] in ("✔ ", "✘ "): ok(l[0] == "✔", l[2:])
            else: print("  ", l, flush=True)
    if waiting and len(waiting) >= len(alive):            # المصنع واحدٌ للأربعة: يُطفأ ويعود حين تصل كلها
        if waiting[0][1] == "@@off": srv.stop(); app._live = None
        else: srv, PORT = up(PORT)
        for q, _l in waiting: say(q, "ok")
        waiting = []
ok(all(q.poll() == 0 for _n, q, _d in runs), f"المتصفحات أكملت {[q.poll() for _n, q, _d in runs]}"); ok(not errors, f"بلا خطأ في سجل البرنامج {errors[:2]}")
