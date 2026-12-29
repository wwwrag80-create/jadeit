import collections, subprocess, threading, socket, random
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
fill_month(); app.recalculate_all(); pump(.2); KEY = "testkey-abcdef1234567890"; OUTD = os.environ["WALK_OUT"]; LAT = float(os.environ["LAT"]); DROP = float(os.environ.get("DROP", "0")); HOLD = float(os.environ.get("HOLD", "0")) or None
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
def conn(c):
    time.sleep(LAT * 1.5)
    if random.random() < DROP: c.close(); return
    try: u = socket.create_connection(("127.0.0.1", PORT), 3)
    except OSError: c.close(); return
    u.settimeout(HOLD)
    threading.Thread(target=pipe, args=(c, u, 1e9), daemon=True).start(); pipe(u, c, 400e3)
ls = socket.socket(); ls.bind(("127.0.0.1", 0)); ls.listen(64)
def acc():
    while True: c, _ = ls.accept(); threading.Thread(target=conn, args=(c,), daemon=True).start()
threading.Thread(target=acc, daemon=True).start()
p = subprocess.Popen(["node", OUTD + "/slow.js", f"http://127.0.0.1:{ls.getsockname()[1]}{mod.LIVE_PATH_PREFIX}/m/{KEY}/", os.environ["NAME"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
lines = collections.deque(); threading.Thread(target=lambda: [lines.append(l.rstrip()) for l in p.stdout], daemon=True).start(); n = 0
def say(x): p.stdin.write(x + "\n"); p.stdin.flush()
while p.poll() is None or lines:
    pump(.03)
    while lines:
        l = lines.popleft()
        if l.startswith("@@add"):
            n += 1; w = f"{70 + n}.{n}3"; say(w if "home" not in l else "any")
            if "inbound" in l: inbound(no="1", w=w, day=2)
            else: worker("المصنعين")(name="أحمد", day=5, set=str(20 + n), صرف_ذهب=w)
            app.update()
        elif l == "@@off": srv.stop(); app._live = None; say("ok")
        elif l == "@@on": srv, PORT = up(PORT); say("ok")
        else: print("  ", l, flush=True)
