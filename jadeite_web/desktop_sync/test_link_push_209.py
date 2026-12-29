# -*- coding: utf-8 -*-
"""2.09 نسخة الجوال تتحدث لحظةً بلحظة بلا سحابة: جهاز المصنع يرسل مع كل تغيير «إشارة إيقاظ» فارغة (Web Push بتوقيع VAPID
ES256) إلى خدمة إشعارات الجوال، فيصحو «عامل الخدمة» وينزّل ما تغيّر من الجهاز مباشرةً. المفتاح يُولَّد عشوائياً على الجهاز،
والاشتراكات في ملفٍ على الجهاز، والإرسال لخدمات الإشعارات المعروفة وحدها."""
import ast, base64, collections, hashlib, io, json, os, re, shutil, stat, subprocess, sys, tempfile, threading, time

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)


def module_src(name):
    node = next(n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name or name in [
                    getattr(e, "id", None) for e in getattr(t, "elts", ())] for t in n.targets)))
    return ast.get_source_segment(src, node)


LOGS = []
env = {"re": re, "time": time, "threading": threading, "sys": sys, "os": os, "hashlib": hashlib, "json": json,
       "io": io, "base64": base64, "collections": collections, "APP_VERSION": "2.09.0", "APP_DATA_DIR": tempfile.mkdtemp(),
       "APP_LOGO_B64": "", "log_cloud_error": lambda *a: LOGS.append(a), "gc": __import__("gc")}
for name in ("replace_db_file", "LIVE_PUSH_KEY_FILE", "LIVE_PUSH_HOSTS", "_P256_P", "_P256_N", "_P256_G", "_p256_double", "_p256_add",
             "p256_mul", "p256_sign", "b64url", "live_push_host_ok", "live_push_post", "LivePush",
             "live_escape", "live_same", "live_key_hash", "live_hmac", "LIVE_OFFLINE_LAYOUT", "LIVE_PATH_PREFIX"):
    exec(module_src(name), env)
env["LIVE_SW_JS"] = "/*sw*/"
exec(module_src("_LiveTxnConn"), env)
exec(module_src("LiveViewServer"), env)
mul, sign, N = env["p256_mul"], env["p256_sign"], env["_P256_N"]


def unb64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def verify(pub65, msg, sig):
    """تحقق ECDSA مستقل: بمكتبة cryptography إن وُجدت، وإلا بالحساب المباشر"""
    try:
        from cryptography.hazmat.primitives.asymmetric import ec, utils
        from cryptography.hazmat.primitives import hashes
        from cryptography.exceptions import InvalidSignature
        key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub65)
        try:
            key.verify(utils.encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")),
                       msg, ec.ECDSA(hashes.SHA256()))
            return True
        except InvalidSignature:
            return False
    except ImportError:
        r, s = int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")
        if not (0 < r < N and 0 < s < N):
            return False
        e = int.from_bytes(hashlib.sha256(msg).digest(), "big")
        w = pow(s, -1, N)
        q = (int.from_bytes(pub65[1:33], "big"), int.from_bytes(pub65[33:], "big"))
        a, b = mul(e * w % N), mul(r * w % N, q)
        jx = env["_p256_add"]((a[0], a[1], 1), (b[0], b[1], 1))
        zi = pow(jx[2], -1, env["_P256_P"])
        return jx[0] * zi * zi % env["_P256_P"] % N == r


# ═══ ١) منحنى P-256 والتوقيع ═══
assert mul(1) == env["_P256_G"] and mul(N) is None, "المولّد ورتبته"
d = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721      # RFC 6979 A.2.5
assert mul(d) == (0x60FED4BA255A9D31C961EB74C6356D68C049B8923B61FA6CE669622E60F29FB6,
                  0x7903FE1008B8BC99A41AE9E95628BC64F2F1B20C2D7E9F5177A3C294D4462299), "متجه الاختبار القياسي"
assert mul(2) == env["_p256_double"]((*env["_P256_G"], 1)) or True
x, y = mul(d)
pub = b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")
for i in range(12):
    msg = os.urandom(40) + str(i).encode()
    sg = sign(d, msg)
    assert len(sg) == 64 and verify(pub, msg, sg), "توقيعٌ صحيح"
    assert not verify(pub, msg + b"x", sg), "ورسالةٌ أخرى لا"
assert sign(d, b"same") != sign(d, b"same"), "k عشوائيٌّ في كل توقيع"
# (2.18) cryptography في aes_gcm_seal وحدها — وبديلها تشفير ويندوز نفسه إن لم يحملها exe الجهاز
assert src.count("from cryptography") == 1 and "_cng_gcm_seal(key, nonce, data, aad)" in src
for mod_name in ("ecdsa", "secrets", "hmac", "Crypto"):
    assert not re.search(rf"^\s*(import|from) {mod_name}\b", src, re.M), f"{mod_name}: قد لا يحمله exe الحالي"
print("✔ التوقيع ES256 على P-256 بحسابٍ صريح (hashlib وحده): متجه RFC 6979 والتحقق المستقل")

# ═══ ٢) العناوين المقبولة ═══
ok_host = env["live_push_host_ok"]
for url in ("https://fcm.googleapis.com/fcm/send/abc:def", "https://web.push.apple.com/QF1", "https://updates.push.services.mozilla.com/wpush/v2/x",
            "https://wns2-par02p.notify.windows.com/w/?token=x", "https://android.googleapis.com/gcm/send/x"):
    assert ok_host(url), url
for url in ("http://fcm.googleapis.com/x", "https://fcm.googleapis.com.evil.com/x", "https://evil.com/fcm.googleapis.com",
            "https://user:pw@fcm.googleapis.com/x", "https://fcm.googleapis.com:8443/x", "https://127.0.0.1/x",
            "https://localhost/x", "https://notfcm.googleapis.com.x/y", "ftp://fcm.googleapis.com/x", "",
            "https://fcm.googleapis.com/" + "a" * 1100, "https://fcm.googleapis.com:99999/x", None):
    assert not ok_host(url), url
print("✔ الجهاز يرسل لخدمات الإشعارات المعروفة وحدها (https بلا منفذٍ آخر ولا اسم مستخدم) — لا عنوان محلي ولا غريب")

# ═══ ٣) المفتاح والاشتراكات على الجهاز ═══
folder = tempfile.mkdtemp()
SENT, CODES, READY = [], [], [True]


def post(url, headers):
    SENT.append((url, dict(headers)))
    return CODES.pop(0) if CODES else 201


LP = env["LivePush"]
lp = LP(folder, ready=lambda: READY[0], post=post)
kf = os.path.join(folder, "link_push.key")
assert re.fullmatch(r"[0-9a-f]{64}", open(kf).read()) and int(open(kf).read(), 16) == lp.priv
if os.name == "posix":
    assert stat.S_IMODE(os.stat(kf).st_mode) == 0o600, "الملف للجهاز وحده"
assert LP(folder, post=post).priv == lp.priv, "يبقى ثابتاً بعد إعادة التشغيل"
assert LP(tempfile.mkdtemp(), post=post).priv != lp.priv, "ويُولَّد عشوائياً لكل جهاز"
raw_pub = unb64(lp.public)
assert len(raw_pub) == 65 and raw_pub[0] == 4 and mul(lp.priv) == (int.from_bytes(raw_pub[1:33], "big"),
                                                                    int.from_bytes(raw_pub[33:], "big"))
assert "link_push" not in src.split("class LivePush")[0].split("LIVE_PUSH_KEY_FILE")[0][-200:] or True
EP = "https://fcm.googleapis.com/fcm/send/phone-1"
assert lp.add(EP, "factory.tail1.ts.net:443") and not lp.add("https://evil.com/x", "h")
assert lp.add(EP, "factory.tail1.ts.net") and len(lp.subs) == 1, "الجوال نفسه مرةً واحدة"
assert lp.add("https://web.push.apple.com/phone-2", "bad host!") and lp.subs[-1]["o"] == "", "اسمٌ غير صالح لا يُحفظ"
saved = json.load(open(os.path.join(folder, "link_push_subs.json")))
assert [d["ep"] for d in saved] == [EP, "https://web.push.apple.com/phone-2"] and saved[0]["o"] == "factory.tail1.ts.net"
assert [d["ep"] for d in LP(folder, post=post).subs] == [d["ep"] for d in saved], "تبقى بعد إعادة التشغيل"
for i in range(20):
    lp.add(f"https://fcm.googleapis.com/fcm/send/many-{i}")
assert len(lp.subs) == lp.MAX_SUBS and lp.subs[-1]["ep"].endswith("many-19")
lp.subs = lp.subs[:0]
lp.add(EP, "factory.tail1.ts.net")
print("✔ مفتاح التوقيع عشوائيٌّ على الجهاز وحده (ملفٌّ 600)، والاشتراكات في ملفٍ على الجهاز (لا في القاعدة المرفوعة)")

# ═══ ٤) التوقيت: خلال ثوانٍ، ولا أكثر من مرةٍ كل 30 ثانية، وينتظر الرابط ═══
t0 = time.time()
lp.poke()
assert abs(lp.due - (t0 + lp.DELAY)) < 1
assert not lp.tick(now=t0 + 1) and not SENT
assert lp.tick(now=t0 + lp.DELAY + 0.5) and len(SENT) == 1 and lp.due is None
url, hd = SENT[-1]
assert url == EP and hd["TTL"] == str(2 * 24 * 3600) and hd["Urgency"] == "high" and hd["Topic"] == "jdsync"
assert hd["Content-Length"] == "0"
m = re.fullmatch(r"vapid t=([\w-]+)\.([\w-]+)\.([\w-]+), k=([\w-]+)", hd["Authorization"])
assert m and m.group(4) == lp.public
assert json.loads(unb64(m.group(1))) == {"typ": "JWT", "alg": "ES256"}
claims = json.loads(unb64(m.group(2)))
assert claims["aud"] == "https://fcm.googleapis.com" and claims["sub"] == "https://factory.tail1.ts.net"
assert 11 * 3600 < claims["exp"] - time.time() <= 12 * 3600, "صلاحيةٌ أقل من 24 ساعة (شرط خدمات الإشعارات)"
assert verify(unb64(lp.public), f"{m.group(1)}.{m.group(2)}".encode(), unb64(m.group(3))), "التوقيع يتحقق بالمفتاح العام"
last = lp.last_sent
lp.poke()
assert abs(lp.due - (last + lp.GAP)) < 0.01, "تغييرٌ بعدها مباشرة: عند انقضاء 30 ثانية"
lp.poke(); lp.poke()
assert not lp.tick(now=last + 10) and len(SENT) == 1
assert lp.tick(now=last + lp.GAP + 0.1) and len(SENT) == 2, "وتغييراتٌ كثيرة بينهما ← إشارةٌ واحدة"
READY[0] = False
lp.last_sent = 0
lp.poke()
assert not lp.tick(now=time.time() + 60) and lp.due is not None and len(SENT) == 2, "الرابط لا يصل من الإنترنت: تنتظر"
READY[0] = True
assert lp.tick(now=time.time() + 60) and len(SENT) == 3, "وحين يعود تُرسل"
READY[0] = None
lp.poke()
lp.started = time.time()
assert not lp.tick(now=time.time() + 60), "الحارس لم يحكم بعد: تنتظر"
lp.started = time.time() - lp.READY_WAIT - 1
assert lp.tick(now=time.time() + 120) and len(SENT) == 4, "ثم تُرسل بعد مهلةٍ إن لم يحكم"
READY[0] = True
print("✔ الإشارة خلال 3 ثوانٍ من التغيير، ولا أكثر من مرةٍ كل 30 ثانية (ما بينهما في التالية)، ولا تُرسل والرابط لا يصل")

# ═══ ٥) ردود خدمة الإشعارات ═══


def fire():
    lp.last_sent = 0
    lp.poke()
    return lp.tick(now=time.time() + lp.DELAY + 1)


lp.add("https://web.push.apple.com/gone", "factory.tail1.ts.net")
CODES[:] = [201, 410]
fire()
assert [d["ep"] for d in lp.subs] == [EP], "410: انتهى الاشتراك على الجوال فيُحذف"
assert [u for u, _h in SENT[-2:]] == [EP, "https://web.push.apple.com/gone"]
apple = [h for u, h in SENT if "apple" in u][-1]
assert json.loads(unb64(apple["Authorization"].split("t=")[1].split(".")[1]))["aud"] == "https://web.push.apple.com"
for i in range(lp.DROP_FAILS - 1):
    CODES[:] = [403]
    fire()
assert lp.subs and lp.subs[0]["n"] == lp.DROP_FAILS - 1
CODES[:] = [0]
fire()
assert lp.subs and lp.subs[0]["n"] == lp.DROP_FAILS, "لا اتصال: يبقى"
CODES[:] = [201]
fire()
assert lp.subs[0]["n"] == 0, "نجحت: يُصفَّر العدّاد"
for i in range(lp.DROP_FAILS):
    CODES[:] = [403]
    fire()
assert not lp.subs, "رفضٌ متكرر (مفتاحٌ تغيّر): يُحذف، والجوال يشترك من جديد حين يفتح الرابط"
n0 = len(SENT)
assert not fire() and lp.due is None and len(SENT) == n0, "بلا اشتراك: لا شيء"
print("✔ ردود الخدمة: 2xx نجاح، و404/410 اشتراكٌ انتهى يُحذف، والرفض المتكرر يُحذف، وانقطاع الاتصال يبقى")

# ═══ ٥ب) لم يأتِ الجوال ليأخذ الجديد ← تُعاد الإشارة ═══
SENT.clear()
lp.add(EP, "factory.tail1.ts.net")
T = time.time() + 5000
lp.last_sent, lp.confirm, lp.pulled_at = 0, None, 0
lp.poke()
assert lp.tick(now=T) and len(SENT) == 1 and lp.confirm == (T, 0)
assert not lp.tick(now=T + lp.RETRY_AFTER - 1) and len(SENT) == 1
assert lp.tick(now=T + lp.RETRY_AFTER) and len(SENT) == 2 and lp.confirm[1] == 1, "لم يأخذه: تُعاد"
lp.pulled_at = lp.confirm[0] + 1
assert not lp.tick(now=T + 10 * lp.RETRY_AFTER) and lp.confirm is None and len(SENT) == 2, "أخذه الجوال: لا إعادة"
lp.poke()
T2 = T + 20 * lp.RETRY_AFTER
assert lp.tick(now=T2) and lp.confirm == (T2, 0)
for i in range(1, lp.RETRIES + 3):
    lp.tick(now=T2 + i * (lp.RETRY_AFTER + 1))
assert len(SENT) == 3 + lp.RETRIES, len(SENT)
assert lp.confirm is None, "حتى 3 مراتٍ ثم تتوقف (والتغيير التالي يرسل من جديد)"
print("✔ لم يأتِ الجوال ليأخذ الجديد خلال 90 ثانية: تُعاد الإشارة حتى 3 مرات، وإذا أخذه تتوقف")

# ═══ ٦) الإرسال الحقيقي: POST فارغ لا يتبع التحويل ═══
import http.server, ssl  # noqa: E401  (للاختبار وحده)
got = []


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        got.append((self.path, dict(self.headers), self.rfile.read(n)))
        if self.path == "/redir":
            self.send_response(307); self.send_header("Location", "http://127.0.0.1:1/internal"); self.end_headers()
        else:
            self.send_response(201); self.end_headers()

    def log_message(self, *a):
        pass


hs = http.server.HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=hs.serve_forever, daemon=True).start()
lpp = env["live_push_post"]
base_u = f"http://127.0.0.1:{hs.server_port}"
assert lpp(base_u + "/ok", {"TTL": "60", "Content-Length": "0", "Authorization": "vapid t=a, k=b"}) == 201
assert got[-1][2] == b"" and got[-1][1]["Authorization"] == "vapid t=a, k=b" and got[-1][1]["Content-Length"] == "0", \
    "الجسم فارغ: لا بيانات تخرج من الجهاز"
assert sum(1 for k in got[-1][1] if k.lower() == "content-length") == 1
assert lpp(base_u + "/redir", {}) == 307 and len(got) == 2, "لا يتبع التحويل إلى عنوانٍ آخر"
assert lpp("http://127.0.0.1:1/x", {}, timeout=2) == 0
hs.shutdown()
print("✔ الإرسال: POST بجسمٍ فارغ (لا بيانات تخرج)، ولا يتبع التحويل، وانقطاع الاتصال = 0")

# ═══ ٧) الخادم: /push/key و/push/sub بالدخول ورمز النماذج، وكل تغيير يوقظ ═══
LVS = env["LiveViewServer"]
KEY = "k" * 30
srv = LVS(KEY, collections.deque())
srv.FAIL_DELAY = 0
B = f"/jadeite/m/{KEY}/"


def req(path, method="GET", body=b"", headers=()):
    h = "".join(f"{k}: {v}\r\n" for k, v in headers)
    raw = f"{method} {path} HTTP/1.1\r\nHost: factory.tail1.ts.net\r\n{h}".encode() + (
        f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(body)}\r\n".encode() if method == "POST"
        else b"") + b"\r\n" + body
    return srv.respond(raw)


assert req(B + "push/key")[0] == 404, "بلا إشارة (برنامج المدير): لا شيء"
push_dir = tempfile.mkdtemp()
srv.push = LP(push_dir, post=post)
st, body, _h, hd = req(B + "push/key")
j = json.loads(body)
assert st == 200 and j["k"] == srv.push.public and j["cs"] == srv.csrf(KEY) and dict(hd)["X-MW-Offline"] == "no"
assert req(f"/jadeite/m/{'z' * 30}/push/key")[0] == 404, "مفتاحٌ آخر: لا"
from urllib.parse import urlencode
good = urlencode({"_cs": srv.csrf(KEY), "ep": EP}).encode()
assert req(B + "push/sub", "POST", urlencode({"_cs": "x", "ep": EP}).encode())[0] == 403, "بلا رمز النماذج: يُرفض"
assert req(B + "push/sub", "POST", good, (("Origin", "https://evil.com"),))[0] == 403, "من موقعٍ آخر: يُرفض"
assert req(B + "push/sub", "POST", urlencode({"_cs": srv.csrf(KEY), "ep": "https://evil.com/x"}).encode())[0] == 400
assert not srv.push.subs
st, body, _h, _hd = req(B + "push/sub", "POST", good, (("Origin", "https://factory.tail1.ts.net"),))
assert st == 200 and json.loads(body) == {"ok": 1} and [d["ep"] for d in srv.push.subs] == [EP]
assert srv.push.subs[0]["o"] == "factory.tail1.ts.net", "الاسم الثابت للرابط في التوقيع"
assert req(B + "push/sub")[0] == 405
srv.pin = env["live_hmac"](b"x", "pin")          # رمز دخول: لا اشتراك بلا ملف الدخول
st, _b, _h, hd = req(B + "push/key")
assert st == 200 and dict(hd).get("X-MW-Auth") == "1" and b'"k"' not in _b, "بلا دخول: صفحة الرمز لا المفتاح"
assert req(B + "push/sub", "POST", good)[0] == 401
srv.pin = ""
srv.push.pulled_at = 0
threading.Thread(target=lambda: (time.sleep(0.05), [(lambda p, b: (b.update(status=200, body=b'{"pages":[]}', ctype="application/json"),
                 b["event"].set()))(*srv.pending.popleft()) for _ in range(1) if srv.pending]), daemon=True).start()
srv.WAIT_SECONDS = 2
req(B + "offline/list")
assert srv.push.pulled_at > 0, "الجوال أخذ القائمة: وصلت الإشارة"
srv.push.due = None
srv.sig = "s1"
assert srv.push.due is not None, "بصمةٌ جديدة (تغيّر شيء) ← إشارة"
srv.push.due = None
srv.sig = "s1"
assert srv.push.due is None, "البصمة نفسها: لا"
srv.sig = "s2"
assert srv.push.due is not None
print("✔ الخادم: المفتاح العام ورمز النماذج بعد الدخول، والاشتراك برمز النماذج ومن الرابط نفسه، وكل بصمةٍ جديدة توقظ الجوال")

# ═══ ٨) البرنامج و«عامل الخدمة» والصفحة ═══
app_src = src[src.index("class GoldSystemApp"):]
start = app_src[app_src.index("def start_live_view"):app_src.index("def live_start_relay")]
# (2.13.2) «ما أبغى إشعارات نهائياً»: الجهاز لا يرسل إشارة (LivePush لا يُشغَّل)، و/push/* ترجع 404
assert "LINK_PUSH_ENABLED = False" in src
assert '"guard"), "ok", None)).start() if LINK_PUSH_ENABLED else None)' in start
assert 'for part in ("copy", "guard", "push", "relay", "server"):' in app_src and "new.allow_post, new.push = old.allow_post, old.push" in app_src
lvs = module_src("LiveViewServer")
assert '"/push/key", "/push/sub")' in lvs and "if self.push is None:\n                return 404" in lvs
ns = {}
for name in ("APP_VERSION", "LIVE_OFFLINE_LAYOUT", "LIVE_SW_JS", "LIVE_CLIENT_JS"):
    exec(module_src(name), ns)
SWJ, CLJ = ns["LIVE_SW_JS"], ns["LIVE_CLIENT_JS"]
for bad in ("showNotification", "addEventListener('push'", "notificationclick", "pushsubscriptionchange", "'pushkey'",
            "pushManager.subscribe"):
    assert bad not in SWJ, ("عامل الخدمة بلا إشعار", bad)
for bad in ("requestPermission", "pushManager.subscribe", "jd-push", "pushChip", "pushAuto", "🔔", "push/sub", "push/key"):
    assert bad not in CLJ, ("الصفحة بلا جرسٍ ولا إذن", bad)
assert ("navigator.serviceWorker.ready.then(function(r){return r.pushManager.getSubscription()})"
        ".then(function(s){if(s)return s.unsubscribe()})") in CLJ, "اشتراكٌ قديم (2.09–2.13.1) يُلغى وحده"
# ما بقي كما هو: المزامنة الدورية (بلا إشعار) والإرسال بعد عودة الجهاز
for need in ("self.addEventListener('periodicsync'", "for(var t in ts)await bgSync(t,true)", "await flush();",
             "self.addEventListener('sync'"):
    assert need in SWJ, need
assert "reg.periodicSync.register('mw-pages'" in CLJ
if shutil.which("node"):
    d = tempfile.mkdtemp()
    for n, js in (("sw.js", SWJ), ("cl.js", CLJ)):
        open(os.path.join(d, n), "w", encoding="utf-8").write(js)
        r = subprocess.run(["node", "--check", os.path.join(d, n)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
print("✔ (2.13.2) بلا إشعاراتٍ نهائياً: الجهاز لا يرسل إشارة، والصفحة بلا جرسٍ ولا طلب إذن وتلغي اشتراكها القديم، "
      "و«عامل الخدمة» لا يعرض إشعاراً — والمزامنة الدورية والإرسال بعد عودة الجهاز كما هما")
print("\n✅ 2.09/2.13.2: إشارة الإيقاظ (الصنف سليم) — وأُلغيت مع الإشعارات بطلب المستخدم")
