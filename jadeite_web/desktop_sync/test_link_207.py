# -*- coding: utf-8 -*-
"""2.07 رابط المدير الكامل: المسار /m/<المفتاح>/ (والقديم ?k= يُحوَّل إليه)، وعلامة الجهاز X-MW، ورمز الدخول (بصمته وحدها،
ملف تعريفٍ موقَّع، قفلٌ ربع ساعة بعد ١٠ محاولات)، ورمز النماذج الثابت (CSRF)، و«X-MW-Gone»/«X-MW-Wait»، واللوحات المقفلة
(١٢ ساعة على الجوال الذي أدخل رمزها)، و/ver ودفعه المعلّق، وقائمة الحفظ وحُزَمها، والترحيل في معاملةٍ ذرّية واحدة مع
الرقم الفريد (web_nonces)، والتحقق الصارم من الأرقام، وحارس الطريق بطبقاته."""
import ast, collections, datetime, hashlib, io, json, os, re, shutil, sqlite3, subprocess, sys, tempfile, textwrap, \
    threading, time, types, contextlib, base64

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    node = next(m for m in cls.body if (isinstance(m, ast.FunctionDef) and m.name == name)
                or (isinstance(m, ast.Assign) and getattr(m.targets[0], "id", "") == name))
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
    return textwrap.dedent("\n".join(lines[start - 1:node.end_lineno]))


def module_node(name):
    return next(n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets)))


def module_src(name):
    return ast.get_source_segment(src, module_node(name))


env = {"re": re, "time": time, "threading": threading, "sys": sys, "os": os, "hashlib": hashlib, "json": json,
       "datetime": datetime, "io": io, "base64": base64, "sqlite3": sqlite3, "collections": collections,
       "APP_VERSION": "2.07.0", "APP_DATA_DIR": tempfile.mkdtemp(), "APP_LOGO_B64": "",
       "log_cloud_error": lambda *a: None, "live_run_capture": lambda cmd, timeout=30: (0, "")}
for fn in ("live_escape", "live_same", "live_key_hash", "live_hmac", "LIVE_SECRET_FILE", "LIVE_PIN_PREF", "live_device_secret",
           "live_pin_make", "live_pin_check", "live_pin_valid", "LIVE_LINK_RE", "live_link", "LIVE_OFFLINE_LAYOUT",
           "LIVE_PATH_PREFIX", "live_is_ours", "live_device_addr"):
    exec(module_src(fn), env)
env["LIVE_SW_JS"] = "/*sw*/"
exec(module_src("live_sw_text"), env)
exec(module_src("_LiveTxnConn"), env)
exec(module_src("LiveViewServer"), env)
exec(module_src("LIVE_GUARD_LOG") + "\n" + module_src("live_mark_probe") + "\n" + module_src("LiveGuard"), env)
LVS = env["LiveViewServer"]

# ═══ ١) سرّ الجهاز ورمز الدخول ═══
import hmac as _std_hmac
for key, msg in ((b"k" * 32, "csrf|abc"), (b"x" * 100, "طويل"), (b"", "")):
    assert env["live_hmac"](key, msg) == _std_hmac.new(key, msg.encode(), hashlib.sha256).hexdigest(), "HMAC قياسي"
for mod_name in ("secrets", "hmac", "http.server"):
    assert not re.search(rf"^\s*import {mod_name}\b", src, re.M), f"{mod_name}: قد لا يحمله exe الحالي"
d = tempfile.mkdtemp()
s1 = env["live_device_secret"](d)
assert len(s1) == 32 and env["live_device_secret"](d) == s1, "سرٌّ عشوائي يُحفظ مرةً على الجهاز ويبقى"
assert open(os.path.join(d, "link_secret.key")).read() == s1.hex()
rec = env["live_pin_make"]("2468")
assert rec.startswith("pbkdf2$") and "2468" not in rec and env["live_pin_check"](rec, "2468")
assert not env["live_pin_check"](rec, "2469") and not env["live_pin_check"]("", "2468")
assert env["live_pin_valid"]("1234") and not env["live_pin_valid"]("12a4") and not env["live_pin_valid"]("123")
link = env["live_link"]("https://factory.tail1.ts.net/jadeite", "A" * 40)
assert link == "https://factory.tail1.ts.net/jadeite/m/" + "A" * 40 + "/" and env["LIVE_LINK_RE"].match(link)
assert env["LIVE_LINK_RE"].match("https://factory.tail1.ts.net/m/" + "A" * 40 + "/")
class Hd(dict):
    pass
assert env["live_is_ours"](Hd({"X-Jd": "1", "X-Mw": "1"}), "") and not env["live_is_ours"](Hd({"X-Mw": "1"}), "جاديت")
assert env["live_is_ours"](Hd(), "<title>جاديت</title>") and not env["live_is_ours"](Hd(), "404")
da = env["live_device_addr"]
assert da("https://f.ts.net", "2.07.1") == "https://f.ts.net/jadeite" and da("https://f.ts.net/", "2.10.0") == \
    "https://f.ts.net/jadeite", "برنامج المدير يضيف مسار البرنامج (السحابة تحفظ العنوان وحده)"
assert da("https://f.ts.net", "2.07.0") == "https://f.ts.net" and da("https://f.ts.net/jadeite", "2.07.1") == \
    "https://f.ts.net/jadeite" and da(None) is None, "الأقدم على الجذر كما كان"
assert 're.sub(r"^(https://[^/?#]+).*$", r"\\1", str(url or ""))' in module_src("cloud_live_sync"), \
    "الجهاز يرسل العنوان وحده (السحابة لا تقبل مساراً)"
assert "live_device_addr(dev.get(\"live_url\"), dev.get(\"app_version\"))" in src
print("✔ (2.07.1) مسار البرنامج /jadeite على عنوان Tailscale المشترك، وعلامته X-JD تميّزه عن برنامجٍ آخر على الجهاز نفسه")
assert env["LIVE_LINK_RE"].match("https://factory.tail1.ts.net/?k=" + "A" * 40), "والشكل القديم"
print("✔ سرّ الجهاز عشوائيٌّ ثابت على الجهاز وحده، ورمز الدخول ببصمته وحدها (PBKDF2)، والرابط /m/<المفتاح>/ (والقديم مقبول)")

# ═══ ٢) الخادم ═══
KEY = "k" * 30
pending = collections.deque()
srv = LVS(KEY, pending)
srv.FAIL_DELAY = 0
srv.WAIT_SECONDS = 2


def req(path, method="GET", body=b"", headers=()):
    h = "".join(f"{k}: {v}\r\n" for k, v in headers)
    raw = f"{method} {path} HTTP/1.1\r\nHost: x\r\n{h}".encode() + (
        f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(body)}\r\n".encode() if method == "POST"
        else b"") + b"\r\n" + body
    return srv.respond(raw)


def answer(html="<p>ok</p>", **extra):
    """يردّ عن البرنامج على أول طلبٍ في الطابور (كخيط الواجهة)"""
    def run():
        for _ in range(200):
            if pending:
                params, box = pending.popleft()
                box.update(dict({"status": 200, "html": html, "headers": [("X-MW-V", "sig1")]}, **extra))
                box["params"] = params
                box["event"].set()
                answer.last = params
                return
            time.sleep(0.01)
    threading.Thread(target=run, daemon=True).start()


B = f"/jadeite/m/{KEY}/"
assert ("X-MW", "1") in srv.HEADERS and ("X-JD", "1") in srv.HEADERS and "manifest-src 'self'" in dict(srv.HEADERS)["Content-Security-Policy"]
st, _b, _h, hd = req(f"/?k={KEY}&v=khayas&p=2026-12")
assert st == 302 and dict(hd)["Location"] == B + "?v=khayas&p=2026-12", "الرابط القديم يُحوَّل إلى /m/"
answer()
st, b, _h, hd = req(B + "?v=khayas")
assert st == 200 and b == b"<p>ok</p>" and answer.last["k"] == KEY and answer.last["v"] == "khayas"
assert dict(hd)["X-MW-V"] == "sig1"
answer()
assert req(f"/m/{KEY}/?v=khayas")[0] == 200, "(2.07.1) ومن غير مسار البرنامج (Tailscale يحذفه أحياناً)"
st, _b, _h, hd = req("/jadeite/m/" + "z" * 30 + "/")
assert st == 404 and dict(hd)["X-MW-Gone"] == "1", "رابطٌ أُوقف أو تغيّر: X-MW-Gone"
st, _b, _h, hd = req("/")
assert st == 404 and "X-MW-Gone" not in dict(hd), "بلا مفتاح: لا شيء"
wait = LVS(None, collections.deque())
st, _b, _h, hd = wait.respond(f"GET {B} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
assert st == 503 and dict(hd)["X-MW-Wait"] == "1", "البرنامج لم يجهّز الرابط: انتظار (لا «أُوقف»)"
st, man, _h, hd = req(B + "manifest.webmanifest")
m = json.loads(man)
assert st == 200 and m["start_url"] == B and m["icons"][0]["src"] == B + "icon-192.png" and m["display"] == "standalone"
assert m["scope"] == "/jadeite/"
st, _b, _h, hd = req(B + "icon-192.png")
assert st == 200 and dict(hd)["Content-Type"] == "image/png"
print("✔ الخادم: علامة X-MW على كل رد، والقديم ?k= يُحوَّل، والمفتاح الخطأ «X-MW-Gone»، والبرنامج غير الجاهز «X-MW-Wait»، "
      "والأيقونة وملف التطبيق")

# ═══ ٣) CSRF ═══
cs = srv.csrf(KEY)
assert cs == srv.csrf(KEY) and cs != LVS(KEY, collections.deque()).csrf(KEY), "ثابتٌ بسرّ الجهاز"
st, _b, _h, hd = req(B, "POST", b"a=add&n=uid12345678")
assert st == 403 and dict(hd)["X-MW-Reject"] == "csrf" and not pending, "نموذجٌ بلا رمز الجهاز يُرفض"
st, _b, _h, hd = req(B, "POST", b"a=add&n=uid12345678&_cs=" + b"0" * 32)
assert st == 403
answer(location="/m/x/?m=1")
st, _b, _h, hd = req(B, "POST", f"a=add&n=uid12345678&c=cat&_cs={cs}".encode())
assert st == 303 and answer.last["c"] == "cat" and answer.last["k"] == KEY, "رمز النماذج لا يمسّ خانة القسم c"
print("✔ رمز النماذج الثابت HMAC(سرّ الجهاز، csrf|المفتاح): بلا رمزٍ صحيح يُرفض قبل أن يصل البرنامج")

# ═══ ٤) رمز الدخول ═══
srv.pin = env["live_pin_make"]("2468")
st, b, _h, hd = req(B + "?v=khayas")
assert st == 200 and dict(hd)["X-MW-Auth"] == "1" and dict(hd)["X-MW-Offline"] == "no" and "رمز الدخول".encode() in b
st, _b, _h, hd = req(B, "POST", f"a=add&n=uid12345679&_cs={cs}".encode())
assert st == 401 and dict(hd)["X-MW-Auth"] == "1", "عمليةٌ محفوظة على الجوال تنتظر الرمز ولا تُرفض"
st, _b, _h, hd = req(B + "login", "POST", f"pin=2468&_cs={cs}".encode())
cookie = dict(hd)["Set-Cookie"]
assert st == 303 and cookie.startswith("mw_a=") and "HttpOnly" in cookie and "Max-Age=31536000" in cookie
ck = ("Cookie", cookie.split(";")[0])
answer()
assert req(B + "?v=khayas", headers=[ck])[0] == 200 and not dict(req(B + "?v=sig", headers=[ck])[3]).get("X-MW-Auth")
srv.pin = env["live_pin_make"]("1357")
assert dict(req(B + "?v=khayas", headers=[ck])[3]).get("X-MW-Auth") == "1", "تغيير الرمز يُخرج كل الأجهزة"
for i in range(9):
    assert req(B + "login", "POST", f"pin=0000&_cs={cs}".encode())[0] == 200
st, b, _h, _hd = req(B + "login", "POST", f"pin=0000&_cs={cs}".encode())
assert st == 429 and "ربع ساعة".encode() in b, "١٠ محاولات خاطئة ← قفل ربع ساعة"
assert req(B + "login", "POST", f"pin=1357&_cs={cs}".encode())[0] == 429, "ولو بالرمز الصحيح"
srv._pin_fails["until"] = 0
srv.pin = ""
srv.allow_post = False
st, _b, _h, hd = req(B, "POST", f"a=add&n=uid32345678&_cs={cs}".encode())
assert st == 401 and dict(hd)["X-MW-Auth"] == "off" and not pending, "«السماح بالتسجيل» مقفل: تنتظر على الجوال (لا تُرفض)"
srv.allow_post = True
srv.pin = env["live_pin_make"]("1357")
st, _b, _h, hd = req(B + "logout")
assert st == 303 and any(v.startswith("mw_a=;") for k, v in hd if k == "Set-Cookie"), "«خروج» يُبطل ملف الدخول"
srv.pin = ""
print("✔ رمز الدخول: صفحته لا تُحفظ، وملف تعريفٍ موقَّع لسنة، وتغيير الرمز يُخرج الكل، و١٠ أخطاء ← قفل ربع ساعة، و«خروج»")

# ═══ ٥) اللوحات المقفلة ═══
srv.panel_pin, srv.locked = env["live_pin_make"]("9999"), frozenset({"sales", "add", "control"})
st, b, _h, hd = req(B + "?v=sales&p=2026-12")
assert st == 200 and dict(hd)["X-MW-Lock"] == "sales" and dict(hd)["X-MW-Offline"] == "no" and \
    "مقفلة".encode() in b and not pending
answer()
assert req(B + "?v=khayas")[0] == 200, "غير المقفلة مفتوحة"
st, _b, _h, hd = req(B, "POST", f"a=add&n=uid22345678&_cs={cs}".encode())
assert st == 401 and dict(hd)["X-MW-Auth"] == "panel", "تسجيلٌ في لوحةٍ مقفلة انتهى فتحها: ينتظر الرمز"
st, _b, _h, hd = req(B + "unlock", "POST", f"pin=9999&back={B}%3Fv%3Dsales&_cs={cs}".encode())
uc = dict(hd)["Set-Cookie"]
assert st == 303 and dict(hd)["Location"] == B + "?v=sales" and uc.startswith("mw_u=") and "Max-Age=43200" in uc
uk = ("Cookie", uc.split(";")[0])
answer()
st, _b, _h, hd = req(B + "?v=sales", headers=[uk])
until = int(dict(hd)["X-MW-Until"])
assert st == 200 and dict(hd)["X-MW-Lock"] == "sales" and 43100 < until - time.time() <= 43200, \
    "الصفحة تحمل لوحتها ونهاية فتحها (١٢ ساعة)"
ts = str(int(time.time()) - 43300)
old = ("Cookie", f"mw_u={ts}.{srv.unlock_value(KEY, ts)}")
assert dict(req(B + "?v=sales", headers=[old])[3]).get("X-MW-Auth") == "panel", "بعد ١٢ ساعة يُقفل (يتحقق الجهاز)"
assert req(B + "unlock", "POST", f"pin=9999&back=https://evil/&_cs={cs}".encode())[3][0] == ("Location", B), \
    "العودة داخل الرابط وحده"
print("✔ اللوحات المقفلة: بلا رمزها صفحة «مقفلة» لا تُحفظ، وبرمزها تُفتح ١٢ ساعة يتحقق منها الجهاز، والصفحة تحمل "
      "X-MW-Lock وX-MW-Until، والتسجيل فيها بعد انتهاء الفتح ينتظر الرمز")

# ═══ ٦) قائمة الحفظ وحُزَمها ═══
body = json.dumps({"v": "s1", "a": "2.07.0", "pages": [{"u": B + "?v=sales&p=2026-12", "f": "x", "r": 60},
                                                     {"u": B + "?v=khayas&p=2026-12", "f": "y", "r": 60}]}).encode()
L = json.loads(srv.list_filter(body, KEY, {}))
assert [p["u"] for p in L["pages"]] == [B + "?v=khayas&p=2026-12"] and L["cs"] == cs, \
    "جوالٌ لم يُدخل رمز اللوحات لا يُحفظ عليه منها شيء"
assert len(json.loads(srv.list_filter(body, KEY, {"cookie": uk[1]}))["pages"]) == 2
srv.panel_pin, srv.locked = "", frozenset()
answer("<p>p1</p>")
st, b, _h, hd = req(B + "offline/pack", "POST", f"_cs={cs}&u={B}%3Fv%3Dkhayas&u=https://evil/".encode())
pk = json.loads(b)
assert st == 200 and len(pk["pages"]) == 1 and pk["pages"][0]["b"] == "<p>p1</p>" and pk["pages"][0]["h"]["X-MW"] == "1"
assert req(B + "offline/pack", "POST", b"u=x")[0] == 403
print("✔ قائمة الحفظ لكل جوالٍ بأقفاله ومعها رمز النماذج، والحُزمة تُرسم بالمعالج نفسه (روابط الرابط وحدها)")

# ═══ ٧) /ver ودفعه المعلّق ═══
srv.sig = "v1"
st, b, _h, _hd = req(B + "ver")
assert st == 200 and json.loads(b)["v"] == "v1" and json.loads(b)["a"] == srv.app_version
srv.POLL_SECONDS = 5
t0 = time.monotonic()
threading.Timer(0.4, lambda: setattr(srv, "sig", "v2")).start()
st, b, _h, _hd = req(B + "ver?w=v1")
assert json.loads(b)["v"] == "v2" and time.monotonic() - t0 < 2, "تغيّرت البصمة: يصل خلال أقل من ثانية"
srv.POLL_SECONDS = 0.3
assert json.loads(req(B + "ver?w=v2")[1])["v"] == "v2", "لم يتغيّر شيء: يعود بعد المهلة"
srv._waiters = srv.MAX_WAITERS
t0 = time.monotonic()
req(B + "ver?w=v2")
assert time.monotonic() - t0 < 0.2, "أقصى المنتظرين معاً: يُجاب فوراً"
srv._waiters = 0
print("✔ /ver: بصمة البيانات وإصدار البرنامج من خيط الخادم، ومع w= يبقى معلّقاً حتى تتغيّر (أقل من ثانية) أو المهلة، "
      "وأقصى المنتظرين ٢٤")

# ═══ ٨) الضغط ═══
big = ("<p>" + "ذهب " * 600 + "</p>").encode()
assert srv.compress(b"GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n", 200, big, ())[1][-2:] == (
    ("Content-Encoding", "gzip"), ("Vary", "Accept-Encoding"))
assert srv.compress(b"GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n", 200, b"x" * 1300, ())[1] == (), "أقل من 1400: كما هو"
print("✔ الضغط gzip للنصوص الأكبر من 1400 بايت")

# ═══ ٩) معاملةٌ ذرّية واحدة مع الرقم الفريد ═══
db = os.path.join(tempfile.mkdtemp(), "t.db")
with sqlite3.connect(db) as c:
    c.execute("CREATE TABLE invoices (id INTEGER PRIMARY KEY, note TEXT)")
ns = dict(env, contextlib=contextlib)
exec("class App:\n" + textwrap.indent("\n".join(member(m) for m in (
    "WEB_NONCES_SQL", "LIVE_USER", "LIVE_OPS_SQL", "live_txn", "live_op_result")), "    ") + '''
    def __init__(self, db):
        self.db_path, self.reloaded = db, 0
    def load_data_from_db(self):
        self.reloaded += 1
    def recalculate_all(self):
        pass
''', ns)
app = ns["App"](db)


def save(note):
    with sqlite3.connect(db) as conn:
        conn.execute("INSERT INTO invoices (note) VALUES (?)", (note,))
        conn.commit()


with app.live_txn("uid-ok-000001") as tx:
    save("a1")
    save("a2")
    tx["commit"] = {"ok": True, "lines": ["✔"], "ids": [1, 2]}
rows = sqlite3.connect(db).execute("SELECT note FROM invoices").fetchall()
nz = sqlite3.connect(db).execute("SELECT nonce, user, ids FROM web_nonces").fetchall()
assert rows == [("a1",), ("a2",)] and nz == [("uid-ok-000001", "رابط المدير", "[1, 2]")], (rows, nz)
assert app.live_op_result("uid-ok-000001")["ids"] == [1, 2]
try:
    with app.live_txn("uid-bad-00001") as tx:
        save("b1")
        raise RuntimeError("خطأ في المنتصف")
except RuntimeError:
    pass
assert sqlite3.connect(db).execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 2 and app.reloaded == 1, \
    "خطأٌ بعد حفظٍ جزئي: لا شيء يبقى، والذاكرة تعود كالقاعدة"
with app.live_txn("uid-rej-00001") as tx:
    save("c1")
    tx["commit"] = {"ok": False, "lines": ["✘ مرفوضة"]}
assert sqlite3.connect(db).execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 2
assert app.live_op_result("uid-rej-00001") is None, "المرفوضة لا يُحفظ رقمها: تُصحَّح وتُرسل"
with app.live_txn("uid-fail-0001") as tx:
    try:
        with sqlite3.connect(db) as conn:
            conn.execute("INSERT INTO invoices (note) VALUES ('d1')")
            raise ValueError("فشل حفظٍ داخلي")
    except ValueError:
        pass
    tx["commit"] = {"ok": True, "ids": [9]}
assert sqlite3.connect(db).execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 2 and \
    app.live_op_result("uid-fail-0001") is None, "حفظٌ فشل داخلها: تُلغى كلها ولو قالت الدالة «تم»"
assert sqlite3.connect is not None and sqlite3.connect.__name__ == "connect"
other = []
th = threading.Thread(target=lambda: other.append(type(sqlite3.connect(db)).__name__))
with app.live_txn("uid-thr-00001") as tx:
    th.start()
    th.join()
assert other == ["Connection"], "خيطٌ آخر يتصل بالقاعدة كعادته"
print("✔ كل عملية في معاملةٍ ذرّية واحدة بدوالّ البرنامج نفسها: تُحفظ كلها مع رقمها في web_nonces (والمستخدم «رابط المدير») "
      "أو لا شيء، والمرفوضة لا يُحفظ رقمها، والذاكرة تعود إن أُلغيت")

post = member("live_post")
assert "with self.live_txn(nonce) as txn:" in post and "bad = self.live_bad_numbers(params)" in post
assert "if nonce in nonces:" in post and "self.live_op_save" not in post
assert 'detail = f"{detail} · {self.LIVE_USER}"' in member("_log_change")
nb = {"re": re}
exec("class N:\n" + textwrap.indent(member("_LIVE_BAD_NUM") + "\n" + member("live_bad_numbers"), "    ") + '''
    def live_form(self, key, params):
        return {"fields": [("w", "الوزن", "num", None, ""), ("note", "البيان", "text", None, "")],
                "rows": [("رقم التشغيل", "set_number"), ("الوزن", "w")]}
''', nb)
n = nb["N"]()
assert n.live_bad_numbers({"a": "add", "w": "12.5", "note": "-5"}) == ""
assert n.live_bad_numbers({"a": "add", "w": "-1"}) == "الوزن"
assert n.live_bad_numbers({"a": "add", "w": "abc"}) == "الوزن"
assert n.live_bad_numbers({"a": "add", "w": "1", "r0_1": "-2", "r0_0": "-9"}) == "الوزن"
assert n.live_bad_numbers({"a": "je_save", "amount": "inf"}) == "amount" and n.live_bad_numbers({"x": "NaN"}) == "x"
print("✔ التحقق الصارم قبل الترحيل: لا نصّ ولا سالب ولا ما لا نهاية في خانات الأرقام (وأسطر البيع)")

# ═══ ١٠) حارس الطريق ═══
P = {"local": [], "public": []}


class Relay:
    exe, url, state, action_url, LOGIN_STATES = "ts", "https://f.ts.net", "ready", "", ("NeedsLogin",)

    def __init__(self):
        self.reroute_ev, self.backend = threading.Event(), "Running"

    def status(self):
        return {"BackendState": self.backend}


relay, RUN = Relay(), []


def probe(url, timeout=4):
    q = P["local" if "127.0.0.1" in url else "public"]
    return q.pop(0) if q else (200, True)


SERVE = {"out": '{"Web":{"x:443":{"Handlers":{"/":{"Proxy":"http://127.0.0.1:5050"},"/jadeite":{"Proxy":'
                '"http://127.0.0.1:47815"}}}}}'}
g = env["LiveGuard"](lambda: 47815, lambda: relay, tempfile.mkdtemp(), probe,
                     lambda cmd, timeout=30: (RUN.append(cmd), (0, SERVE["out"]))[1])
assert g.serve_ok(relay, 47815), "الجذر لبرنامجٍ آخر ومسارنا لنا: سليم"
SERVE["out"] = '{"Web":{"x:443":{"Handlers":{"/":{"Proxy":"http://127.0.0.1:47815"}}}}}'
assert not g.serve_ok(relay, 47815), "مسارنا غائب: يُعاد"
relay.root_only = True
assert g.serve_ok(relay, 47815), "Tailscale قديم (الجذر لنا): سليم"
relay.root_only = False
SERVE["out"] = '{"Web":{"x:443":{"Handlers":{"/jadeite":{"Proxy":"http://127.0.0.1:47815"}}}}}'
g.check(now=1000)
assert g.ok is True and RUN[-1] == ["ts", "serve", "status", "--json"]
P["local"] = [(0, False)] * 3
for i in range(3):
    g.check(now=1005 + i * 5)
assert g.need_restart and g.ok is False and "لا يردّ" in g.why, "ثلاثة ردودٍ فاشلة ← الخادم يُعاد"
g.need_restart = False
P["public"] = [(502, False), (502, False)]
g.check(now=1100)
assert not relay.reroute_ev.is_set() and g.ok, "ردٌّ خاطئ واحد: لا حكم"
g.check(now=1131)
assert relay.reroute_ev.is_set() and "الوسيط" in g.why, "ردّان خاطئان متتاليان ← إعادة توجيه"
relay.reroute_ev.clear()
P["public"] = [(502, False), (502, False)]
g.check(now=1162)
g.check(now=1193)
assert not relay.reroute_ev.is_set(), "مرةً كل ٥ دقائق على الأكثر (بلا تذبذب)"
P["public"] = [(200, True)]
g.check(now=1224)
assert g.ok and any("عاد الرابط" in t for _ts, t in g.events)
relay.backend = "Stopped"
RUN.clear()
g.check(now=1300)
assert ["ts", "up"] in RUN and g.ok is False
RUN.clear()
g.check(now=1320)
assert ["ts", "up"] not in RUN, "يُعاد وصله مرةً كل ١٠ دقائق على الأكثر"
relay.backend = "Running"
relay.state, relay.error = "enable", "فعّل Funnel"
g.check(now=2000)
assert g.ok is False and g.why == "فعّل Funnel", "الوسيط لم يجهز: منقطعٌ بسببه (لا «يعمل»)"
relay.state = "ready"
g2 = env["LiveGuard"](lambda: 47815, lambda: None, tempfile.mkdtemp(), probe, lambda cmd, timeout=30: (0, ""))
g2.check(now=10)
assert g2.ok is False and "Tailscale" in g2.why, "بلا وسيط: منقطع"
log = open(g.log_path, encoding="utf-8").read()
assert "أصلح: خادم الرابط العالق" in log and "أصلح: توجيه Tailscale" in log and "أصلح: وصل Tailscale" in log
low = {"x-mw": "1"}
assert "str(k).lower() == \"x-jd\"" in module_src("live_mark_probe")
lt = ast.get_source_segment(src, module_node("LiveTailscale"))
assert '"--set-path", LIVE_PATH_PREFIX' in lt and 'self.root_only = True' in lt and 'f"https://{dns}{LIVE_PATH_PREFIX}"' in lt
print("✔ حارس الطريق: كل ٥ ثوانٍ البرنامج (٣ فشل ← يُعاد الخادم)، وكل ١٥ ثانية Tailscale (موقوف ← يُوصل مرةً كل ١٠ دقائق)، "
      "وكل ٣٠ ثانية الاسم الثابت (ردّان بلا علامة ← إعادة توجيه مرةً كل ٥ دقائق)، والعلامة بأي حالة حروف، وسجلّه")
tick = member("_live_tick")
assert "guard.need_restart" in tick and "self.live_restart_server()" in tick
assert "configured = False" in ast.get_source_segment(src, module_node("LiveTailscale")) or \
    "self.reroute_ev.clear()" in src

# ═══ ١١) الصفحة: CSRF في النماذج، والمسار، والأيقونة، و«المزيد»، والأقفال ═══
form = member("live_form_html")
assert "_cs=srv.csrf(params.get(\"k\"))" in form and 'data-k="{esc(k)}"' in form
url = member("live_url")
assert 'f"{LIVE_PATH_PREFIX}/m/{quote(str(key), safe=\'\')}/"' in url
html = member("live_html")
assert 'rel="manifest"' in html and "apple-touch-icon" in html and 'data-app="{esc(APP_VERSION)}"' in html
assert '<details class="more" open><summary>المزيد</summary>' in html and '<div class="navtrack"><i></i></div>' in html
assert '("v", "c", "w", "kind", "f", "op", "s")' in html, "نماذج GET بلا المفتاح (في المسار)"
assert "live_locks_html" not in src and "self.live_clear_pins()" in member("open_live_view_dialog"), "2.15: بلا لوحة تحكم"
print("✔ الصفحات: رمز النماذج في كل نموذج، والروابط /m/، والأيقونة، و«المزيد» مفتوحاً، وشريط الأقسام")

# ═══ ١٢) البرامج الثلاثة على الجوال ═══
SW = ast.literal_eval(module_node("LIVE_SW_JS").value.func.value.func.value)
CLIENT = ast.literal_eval(module_node("LIVE_CLIENT_JS").value)
BOOK = ast.literal_eval(next(m for m in cls.body if isinstance(m, ast.Assign)
                             and getattr(m.targets[0], "id", "") == "LIVE_BOOK_JS").value)
node = shutil.which("node")
if node:
    tmp = tempfile.mkdtemp()
    for name, js in (("sw", SW), ("client", CLIENT), ("book", BOOK)):
        path = os.path.join(tmp, name + ".js")
        io.open(path, "w", encoding="utf-8").write(js)
        r = subprocess.run([node, "--check", path], capture_output=True, text=True)
        assert r.returncode == 0, (name, r.stderr[-400:])
for need in ("PC='jd-pages-v1'", "MINE=/^(jd-|jadeite-)/", "return k!==PC&&k!==SC&&MINE.test(k)", "h.delete('Content-Encoding');h.delete('Content-Length')", "r.headers.get('X-MW-Offline')!=='no'",
             "if(r.headers.get('X-MW-Gone')){why='gone';ev.waitUntil(wipe())", "if(!mw(r)){downAt=Date.now();why='proxy'",
             "ms=nav?(hit?(st.v&&!downAt?4500:2000):9000)", "return fromCache(hit,t,key,!downAt)", "if(r.status===401){state='auth';break}",
             "it.rej=(j&&j.lines&&j.lines[0])", "e.tag==='mw-out'", "e.tag==='mw-pages'", "offline/pack",
             "تعديل هذا المستند يحتاج جهاز المصنع", "هذه اللوحة مقفلة، يرجى إدخال الرمز", "locked(hit)?lockedPage(u)",
             "!/[?&](m|qd)=/.test(u)", "alt=hit||direct||!nav?null:await find(c,u,true)", "return waitPage(u,why,code,await others(c,u))",
             "if(DROP.indexOf(k)<0&&v!=='')", "var PACK=8;", "while(todo.length&&fails<5)", "(p.t||1)===1", "sv.v!==v||!sv.ok||(sv.due&&now>=sv.due)||now-sv.t>30*60000"):
    assert need in SW, need
for need in ("ver'+(hold?'?w='+encodeURIComponent(last):'')", "Date.now()-touch>=1500", "navigator.storage.persist()",
             "periodicSync.register('mw-pages'", "register(PRE+'/sw.js',{scope:PRE+'/'})", "mine(localStorage)", "'● آخر تحديث '+GEN", "عملية محفوظة على الجوال — تُسجَّل وحدها حين يعود جهاز المصنع",
             "[إزالة]", "بِيع على الجوال وينتظر الإرسال", "location.href=MIR?PRE+'/':B+'logout'", "neg?-f*m:m-f*m", "g.update()",
             "Date.now()-prT>20000", "Math.min(5000,wait+1000)"):
    assert need in CLIENT, need
assert "if(++tries>3)" not in CLIENT, "(2.08) يُستأنف الحفظ وحده بلا حدٍّ للمحاولات"
for need in ():
    assert need in CLIENT, need
for need in ("[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/ـ/g,'')", "(d.getDay()+1)%7", "رصيد سابق",
             "حركة أقدم — تُرى باختيار فترة", "فرز: كل العمليات (", "last.className='sel';box.scrollTop=box.scrollHeight",
             'class="pty"', 'class="rb"', "data-d=", "data-b="):
    assert need in BOOK, need
print("✔ الجوال: «عامل الخدمة» (الجهاز أولاً والمحفوظ بعد ثانيتين، والفتح الفوري للحالية، والحُزَم، وما لا يُحفظ، والمسح "
      "بـX-MW-Gone، والطابور بالمرفوض وانتظار الرمز)، والصفحة (الدفع المعلّق، والتحديث بعد ٣ ثوانٍ سكون، والإصدار)، والكشف")
btn = member("update_live_button")
assert "🔗 مباشر · يعمل" in btn and "⛔ مباشر · منقطع" in btn and "self.update_live_button()" in member("update_link_indicator")
assert "_HoverTip(self.btn_live_view, self.live_guard_tip)" in src and "lbl_link_guard" not in src, \
    "(2.07.3) الحارس داخل زر «مباشر» لا أسفل الشاشة"
assert "lbl_bar_link" not in src and "update_link_pill" not in src, "(2.17.4) لا خانة للرابط أسفل الشاشة: حاله في زر «مباشر» وحده"
assert "الحارس يفحص الطريق لحظة بلحظة ويصلحه وحده." in member("live_guard_lines") and "انقر لفتح «رابط المدير»." in \
    member("live_guard_tip")
win = member("open_live_view_dialog")
assert "السماح بالتسجيل من الرابط" not in win and "📖 الخطوات" not in win and "رابطٌ ثابت لا يتغير" not in win
assert "self.live_guard_lines(events=3)" in win
print("✔ (2.07.1) الحارس في زر «مباشر» وحده («🔗 رابط المدير يعمل» وآخر فحصٍ وأحداثه، والنقر يفتح النافذة)، والنافذة بلا شروح "
      "ولا «السماح» — كله تلقائي")
print("\n✅ 2.07: رابط المدير الكامل — الخادم والأمان والأقفال والترحيل الذرّي والحارس سليمة")
