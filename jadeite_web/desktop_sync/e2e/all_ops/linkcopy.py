# (2.18) نسخة الرابط السحابية بمتصفحٍ حقيقي: المصنع يعمل ← مباشر، والمصنع مطفأ ← النسخة السحابية على جوالٍ فتح الرابط من قبل وعلى جوالٍ لم
# يفتحه قط (الرابط الدائم docs/)، ونسخةٌ واحدة لا تتراكم، ومشفّرة، والتغيير يصل، والنقر على الفاتورة يفتح صورتها، ورجوع المصنع يعيد «مباشر»
import base64, collections, http.server, json, subprocess, tempfile, threading
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
fill_month(); app.sb_post("11", "p1_before", 60); app.recalculate_all(); pump(.2); KEY = "testkey-abcdef1234567890"; OUTD = os.environ.get("WALK_OUT") or tempfile.mkdtemp()
# ── سحابةٌ صغيرة بقواعد 28_link_copy.sql نفسها (الملف نفسه تختبره supabase/tests/90) ──
STATE, PARTS, LOG = {}, {}, collections.Counter(); LOCK = threading.Lock(); CLOUD_UP = [True]


def cloud_put(client_id, rid, parts=None, keep=None):
    if not CLOUD_UP[0]: return None, "offline"
    with LOCK:
        LOG["put"] += 1; LOG["up"] += sum(len(p["d"]) for p in parts or ())
        for r in [r for r in STATE if r != rid]: STATE.pop(r); PARTS.pop(r)
        st = STATE.setdefault(rid, {"saved": None, "read": None, "seen": time.time()}); mine = PARTS.setdefault(rid, {})
        for p in parts or (): mine[p["n"]] = (p["f"], base64.b64decode(p["d"]), int(time.time()))
        if keep is not None:
            for n in [n for n in mine if n not in keep]: del mine[n]
            st["saved"] = time.time()
        st["seen"] = time.time(); size = sum(len(v[1]) for v in mine.values())
        return {"ok": True, "bytes": size, "db": 38 << 20, "have": {n: v[0] for n, v in mine.items()} if keep is not None or parts == [] else None,
                "saved": st["saved"], "read": None if st["read"] is None else int(time.time() - st["read"])}, "ok"


def cloud_get(rid, have):
    with LOCK:
        st = STATE.get(rid); LOG["get"] += 1
        if not st or not st["saved"]: return None
        st["read"] = time.time(); mine = PARTS[rid]; new = sorted((n for n in mine if have.get(n) != mine[n][0]), key=lambda n: (len(n), [-ord(c) for c in n]))
        out = [{"n": n, "f": mine[n][0], "s": mine[n][2], "d": base64.b64encode(mine[n][1]).decode()} for n in new[:4]]; LOG["down"] += sum(len(x["d"]) for x in out)
        return {"at": int(st["seen"]), "saved": int(st["saved"]), "now": int(time.time()), "bytes": sum(len(v[1]) for v in mine.values()), "db": 38 << 20,
                "parts": out, "more": len(new) > 4, "keep": list(mine)}


if os.environ.get("COPY_PG"):          # الملف 28_link_copy.sql نفسه على PostgreSQL محلي بدل المحاكاة
    def pg(sql):
        r = subprocess.run(["psql", "-X", "-Atq", "-v", "ON_ERROR_STOP=1", "-d", os.environ["COPY_PG"]], input=sql, capture_output=True, text=True, encoding="utf-8"); assert r.returncode == 0, r.stderr[:300]; return r.stdout.strip()
    pg(f"insert into tenants(id,business_name) values ('{CID}','مصنع') on conflict do nothing; insert into clients(client_id,username,password_hash,business_name,can_edit,is_active) values ('{CID}','pgcopy',encode(sha256('x'::bytea),'hex'),'مصنع',true,true) on conflict do nothing; delete from link_copy_state;")
    TOK = pg("select out_sync_token from client_login_v2('pgcopy',encode(sha256('x'::bytea),'hex'),'pc-pg','جهاز','2.18.0')"); lit = lambda x: "null" if x is None else "$q$" + (x if isinstance(x, str) else json.dumps(x)) + "$q$"
    def cloud_put(client_id, rid, parts=None, keep=None):
        if not CLOUD_UP[0]: return None, "offline"
        LOG["put"] += 1; LOG["up"] += sum(len(p["d"]) for p in parts or ()); k = "null" if keep is None else "array[" + ",".join(f"'{x}'" for x in keep) + "]::text[]"
        j = json.loads(pg(f"select link_copy_put('{CID}','{TOK}','pc-pg','{rid}',{lit(parts)}::jsonb,{k})") or "null"); got = {l.split("|")[0]: ("", bytes.fromhex(l.split("|")[1][2:])) for l in pg(f"select part, data from link_copy_parts where rid='{rid}'").splitlines()}
        PARTS[rid] = got; STATE[rid] = {"saved": j and j["saved"]}; [(STATE.pop(r), PARTS.pop(r)) for r in list(STATE) if r != rid]
        return (j, "ok") if j else (None, "refused")
    def cloud_get(rid, have): LOG["get"] += 1; j = json.loads(pg(f"select link_copy_get('{rid}',{lit(have)}::jsonb)") or "null"); LOG["down"] += sum(len(x["d"]) for x in (j or {}).get("parts", ())); return j


class Cloud(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, body=b"", ctype="application/json"):
        self.send_response(code); self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*"); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self.reply(204)
    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not CLOUD_UP[0]: return self.reply(503)
        self.reply(200, json.dumps(cloud_get(q["p_rid"], q.get("p_have") or {})).encode()) if self.path.endswith("/rpc/link_copy_get") and self.headers.get("apikey") else self.reply(401)


class Page(Cloud):          # GitHub Pages: ملفات docs/ تحت /jadeit/، وغيرها 404.html برمز 404
    def do_GET(self):
        path = self.path.split("?")[0]; name = path[len("/jadeit/"):] or "index.html"; LOG["keyleak"] += KEY in self.path; LOG["f:" + name[:14]] += 1; f = os.path.join(DOCS, name)
        if path.startswith("/jadeit/") and "/" not in name and os.path.exists(f): data, code = open(f, "rb").read(), 200
        else: data, code, name = open(os.path.join(DOCS, "404.html"), "rb").read(), 404, "x.html"
        if name == "sw.js": data = data.replace(mod.SUPABASE_URL.encode(), CLOUD_URL.encode())
        self.reply(code, data, {"js": "application/javascript", "html": "text/html; charset=utf-8", "png": "image/png", "ttf": "font/ttf"}.get(name.rsplit(".", 1)[-1], "text/plain"))


def serve(cls):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), cls); s.daemon_threads = True; threading.Thread(target=s.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{s.server_address[1]}"


DOCS = os.path.join(os.path.dirname(os.path.dirname(DESK)), "docs"); CLOUD_URL, SITE = serve(Cloud), serve(Page)
mod.LiveViewServer.CLOUD = (CLOUD_URL, "pub"); C = mod.LinkCopy; C.FIRST = 0; C.EVERY = 6; C.ASK = 3; pend = collections.deque(); copy = None
slices = []; real_serve = app.live_copy_serve


def timed(live, rush=False):
    t = time.perf_counter(); did = real_serve(live, rush)
    if did: slices.append(time.perf_counter() - t)
    return did


app.live_copy_serve = timed


def up(port=0):
    global copy
    s = mod.LiveViewServer(None, pend, verifier=mod.live_key_hash(KEY)); s.secret = mod.live_device_secret(); s.allow_post = True; p = s.start(port)
    app._live = {"server": s, "pending": pend, "msgs": {}, "nonces": collections.deque(maxlen=500), "tick_at": time.time(), "auto_check_at": time.time() + 1e9}
    copy = app._live["copy"] = C(app._live, CID, "127.0.0.1", put=cloud_put, shared=app.live_copy_shared()).start(); app._live_tick(); return s, p


t0 = time.time(); srv, PORT = up()
while copy.done is None and time.time() - t0 < 90: pump(.02)
rid = next(iter(STATE), ""); size = sum(len(v[1]) for v in PARTS.get(rid, {}).values()); names = sorted(PARTS.get(rid, {}))
ok(names and names[-1] == "x", f"أول نسخةٍ رُفعت خلال {time.time() - t0:.0f} ث: {size / 1024:.0f} ك.ب، {len(slices)} صفحة، الأجزاء {names}")
ok(max(slices) < .5, f"رسم الصفحات متقطع صفحةً صفحة: المتوسط {1000 * sum(slices) / len(slices):.0f}ms والأطول {1000 * max(slices):.0f}ms")
blob = b"".join(v[1] for v in PARTS[rid].values()); ok(not any(w.encode() in blob for w in ("أحمد", "المصنعين", "table", KEY)) and rid != mod.live_key_hash(KEY), "المحفوظ في السحابة مشفّر: لا اسم ولا رقم ولا مفتاح")
env = dict(os.environ, LIVE=f"http://127.0.0.1:{PORT}{mod.LIVE_PATH_PREFIX}/m/{KEY}/", SITE=f"{SITE}/jadeit/#127.0.0.1:{PORT}/{KEY}", OUT=OUTD, CUR=CUR, PREV=PREV, KIND=app.TREASURY_KINDS[0][0])
if os.environ.get("PROBE"):
    srv.stop(); copy.stop(); app._live = None; q = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_probe.js"), env["SITE"]], stdout=subprocess.PIPE, text=True, encoding="utf-8")
    for l in q.stdout:
        print(l.rstrip() if "⇒" in l else "  ⇒ الطلبات قبل: " + str({k: v for k, v in LOG.items() if k[:2] == "f:" or k == "get"}) if l.startswith("@@") else l, flush=True)
    print("  ⇒ الطلبات آخراً: " + str({k: v for k, v in LOG.items() if k[:2] == "f:" or k == "get"}), flush=True); os._exit(0)
p = subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_copy.js")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", env=env)
lines = collections.deque(); threading.Thread(target=lambda: [lines.append(l.rstrip()) for l in p.stdout], daemon=True).start()


def say(x): p.stdin.write(x + "\n"); p.stdin.flush()


def saved_after(t):
    while time.time() - t < 40 and copy.done != app.live_data_sig(): pump(.02)
    return copy.done == app.live_data_sig()


n = 0
while p.poll() is None or lines:
    pump(.02)
    while lines:
        l = lines.popleft()
        if l == "@@add": n += 1; w = f"{70 + n}.{n}3"; worker("المصنعين")(name="أحمد", day=5, set=str(20 + n), صرف_ذهب=w); app.update(); say(w)
        elif l == "@@sale": issue("G7", "ذهب", ("77", dict(gold="23.45", gems="1", stones="3")))(); app.update(); say("23.45")
        elif l == "@@copied": say(str(saved_after(time.time())))
        elif l == "@@off": srv.stop(); copy.stop(); app._live = None; say("ok")
        elif l == "@@on": srv, PORT = up(PORT); say("ok")
        elif l == "@@size": say(json.dumps({"rids": len(STATE), "parts": len(PARTS[next(iter(STATE))]), "bytes": sum(len(v[1]) for v in PARTS[next(iter(STATE))].values())}))
        elif l[:2] in ("✔ ", "✘ "): ok(l[0] == "✔", l[2:])
        else: print("  ", l, flush=True)
ok(p.returncode == 0, f"المتصفح أكمل ({p.returncode})"); ok(LOG["keyleak"] == 0, "المفتاح لم يُرسل إلى صفحة الرابط الدائم قط"); ok(not errors, f"بلا خطأ في سجل البرنامج {errors[:2]}")
print("  ", dict(LOG), f"رفع {LOG['up'] / 1024:.0f} ك.ب، تنزيل {LOG['down'] / 1024:.0f} ك.ب", flush=True)
# والمصنع مطفأ: كل رابطٍ ظاهرٍ في كل صفحة من النسخة السحابية يفتح صفحته، على جوالٍ جديد وعلى لابتوب جديد
if app._live: srv.stop(); copy.stop(); app._live = None
def stroll(w): return subprocess.Popen(["node", os.path.join(DESK, "e2e", "link_walk.js"), env["SITE"], OUTD, "60"], stdout=subprocess.PIPE, text=True, encoding="utf-8", env=dict(os.environ, **w))
together = os.environ.get("BROWSER", "chromium") == "chromium"; kinds = (("لابتوب", {"WIDE": "1"}), ("جوال", {})); walks = [stroll(w) for _n, w in kinds] if together else [None, None]
for (name, w), run in zip(kinds, walks):
    for l in (run or stroll(w)).communicate()[0].splitlines(): ok(l[0] == "✔", f"النسخة السحابية على {name}: {l[2:]}") if l[:2] in ("✔ ", "✘ ") else print("  ", l, flush=True)
# إغلاق البرنامج بعد تغيير: آخر نسخةٍ تُرفع قبل أن يُغلق
if app._live: copy.stop(); srv.stop()
C.EVERY = 300; srv, PORT = up(0); copy.saved_at = 0
while copy.done is None and time.time() - t0 < 400: pump(.02)
worker("المصنعين")(name="خالد", day=6, set="55", صرف_ذهب="12.34"); t = time.time(); done = app.live_copy_flush(8); ok(done and copy.done == app.live_data_sig(), f"عند الإغلاق رُفع آخر تغييرٍ خلال {time.time() - t:.1f} ث"); app.deiconify()
CLOUD_UP[0] = False; copy.ask_at = 0; worker("المصنعين")(name="خالد", day=6, set="56", صرف_ذهب="1.34"); pump(3.5); t = time.time(); app.live_copy_flush(8); ok(time.time() - t < 1, f"بلا إنترنت: الإغلاق لا ينتظر ({time.time() - t:.1f} ث)"); app.deiconify()
copy.stop(); srv.stop(); app._live = None
