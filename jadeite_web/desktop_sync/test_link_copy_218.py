# -*- coding: utf-8 -*-
"""(2.18) نسخة الرابط السحابية والرابط الدائم وصورة الفاتورة — بلا شبكة:
  ١) المفتاحان مشتقّان من الرابط، والتشفير AES-256-GCM القياسي (متجهٌ من مواصفة NIST) — بالمكتبة، وبتشفير ويندوز نفسه على ويندوز
  ٢) LinkCopy: ما تغيّر وحده، ومكان القديم، كل ٥ دقائق (وثوانٍ حين يفتحها أحد)، ولا نسخة مع رمز دخول، والمفتاح لا يُرفع
  ٣) لوحة SVG ترسم أوامر الطباعة نفسها بنصوصها الأصلية   ٤) الجوال: فكّ الضغط بلا المتصفح يطابقه، والملفات الثابتة لا تُحفظ مكان الصفحات
  ٥) docs/ (الرابط الدائم) مطابقةٌ للبرنامج وبلا بيانات"""
import ast, base64, collections, gzip, hashlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, threading, time, types, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(os.path.join(HERE, TARGET), encoding="utf-8").read()
tree = ast.parse(src)


def node_src(name):
    return ast.get_source_segment(src, next(n for n in tree.body if getattr(n, "name", None) == name or (
        isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name or name in [getattr(e, "id", None) for e in getattr(t, "elts", ())]
                                          for t in n.targets))))


logs = []
env = {"os": os, "sys": sys, "re": re, "json": json, "time": time, "zlib": zlib, "base64": base64, "hashlib": hashlib, "threading": threading,
       "log_cloud_error": lambda *a: logs.append(a), "cloud_link_copy_put": None}
for n in ("live_hmac", "live_escape", "live_key_hash", "LINK_COPY_MARK", "LINK_COPY_FORMAT", "LINK_COPY_PART_MAX", "LINK_PAGE_URL", "LINK_PAGE_MARK",
          "link_copy_keys", "aes_gcm_seal", "_cng_gcm_seal", "link_copy_seal", "link_page_link", "LinkCopy"):
    exec(node_src(n), env)

# ═══ ١) التشفير ═══
# NIST GCM، الحالة 16: مفتاح 256 بت مع بيانات مرافقة
K = bytes.fromhex("feffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308"); N = bytes.fromhex("cafebabefacedbaddecaf888")
P = bytes.fromhex("d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39")
A = bytes.fromhex("feedfacedeadbeeffeedfacedeadbeefabaddad2")
WANT = "522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa8cb08e48590dbb3da7b08b1056828838c5f61e6393ba7a0abcc9f66276fc6ece0f4e1768cddf8853bb2d551b"
assert env["aes_gcm_seal"](K, N, P, A).hex() == WANT, "AES-256-GCM القياسي"
if sys.platform.startswith("win"):
    assert env["_cng_gcm_seal"](K, N, P, A).hex() == WANT, "تشفير ويندوز نفسه (CNG) يعطي النتيجة نفسها"
    big = os.urandom(700000)
    assert env["_cng_gcm_seal"](K, N, big, b"now") == env["aes_gcm_seal"](K, N, big, b"now")
    print("✔ وتشفير ويندوز المدمج (CNG) مطابقٌ للمكتبة")
KEY = "A" * 43
rid, ek = env["link_copy_keys"](env["live_key_hash"](KEY), "PC.tail1.ts.net")
assert re.fullmatch(r"[0-9a-f]{64}", rid) and len(ek) == 32 and (rid, ek) == env["link_copy_keys"](env["live_key_hash"](KEY), "pc.tail1.ts.net")
assert rid != env["link_copy_keys"](env["live_key_hash"](KEY + "B"), "pc.tail1.ts.net")[0] and rid != env["link_copy_keys"](env["live_key_hash"](KEY), "b.ts.net")[0]
assert rid != env["live_key_hash"](KEY) and ek.hex() != rid


def unseal(key, name, blob):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    return gzip.decompress(AESGCM(key).decrypt(blob[:12], blob[12:], name.encode())).decode("utf-8")


one, two = (env["link_copy_seal"](ek, "now", "مرحبا" * 50) for _ in range(2))
assert unseal(ek, "now", one) == "مرحبا" * 50 and one != two, "رقمٌ عشوائي جديد في كل رفع"
for bad in (("m2026-01", one), ("now", one[:-1] + bytes([one[-1] ^ 1]))):
    try:
        unseal(ek, *bad)
        raise SystemExit("جزءٌ في غير مكانه أو معدَّلٌ يجب أن يُرفض")
    except SystemExit:
        raise
    except Exception:
        pass
assert env["link_page_link"]("https://pc.tail1.ts.net/jadeite", KEY) == env["LINK_PAGE_URL"] + "#pc.tail1.ts.net/" + KEY and env["link_page_link"]("", KEY) is None
print("✔ التشفير: AES-256-GCM قياسي، والمفتاح وعنوان النسخة من الرابط نفسه، والمعدَّل أو المنقول يُرفض، والرابط الدائم يحمل المفتاح بعد #")

# ═══ ٢) LinkCopy ═══
LC = env["LinkCopy"]
cloud, calls, plan = {}, [], {"cur": "2026-12", "parts": [("now", [("p=2026-12", "f1", False)]), ("m2026-12", [("v=sales&p=2026-12", "f2", False), ("v=data&p=2026-12", "f3", False)])]}
answer = {"state": "ok", "read": None}


def put(client_id, rid_, parts, keep):
    calls.append(([p["n"] for p in parts or ()], keep))
    if answer["state"] != "ok":
        return None, answer["state"]
    for p in parts or ():
        cloud[p["n"]] = (p["f"], base64.b64decode(p["d"]))
    if keep is not None:
        for n in [n for n in cloud if n not in keep]:
            del cloud[n]
    return {"ok": True, "have": {n: v[0] for n, v in cloud.items()} if keep is not None or parts == [] else None, "bytes": sum(len(v[1]) for v in cloud.values()),
            "db": 5 << 20, "read": answer["read"]}, "ok"


server = types.SimpleNamespace(verifier=env["live_key_hash"](KEY), pin="", panel_pin="", locked=frozenset(), sig="s1", logo=("logo-1.png", b"PNG"), copy_info=None,
                               csrf=lambda k: "CSRF-" + k)
CSS = "body{" + "x" * 3000 + "}"
copy = LC({"server": server}, "cid", "", put=put, shared=(("\x02c\x02", CSS),))
drawn = []


def ui(params, wait=60):
    if params["v"] == "_copy" if "v" in params else False:
        return {"list": plan}
    drawn.append(dict(params))
    if params.get("v") == "data":
        return {"status": 200, "body": '{"p":1}'.encode()}
    return {"status": 200, "html": f'<html><style>{CSS}</style>/jadeite/m/__JDK__/ CSRF-__JDK__ {params} نسخة {len(drawn)}'}


copy.ask = ui
T = time.time()
copy.step(T)
assert not calls, "بلا عنوانٍ للجهاز: لا شيء"
copy.host = "pc.tail1.ts.net"
copy.step(T)
assert calls == [([], None)] and not drawn, "أول سؤالٍ صغير، والنسخة الأولى بعد 45 ثانية من التشغيل"
copy.step(T + LC.FIRST + 1)
assert calls[-1] == (["x", "now", "m2026-12"], ["x", "now", "m2026-12"]) and len(drawn) == 3 and copy.done == "s1"
part = json.loads(unseal(ek, "m2026-12", cloud["m2026-12"][1]))
assert [p["q"] for p in part["pages"]] == ["v=sales&p=2026-12", "v=data&p=2026-12"] and part["pages"][1]["j"] == 1 and part["pages"][1]["b"] == '{"p":1}'
assert "\x02c\x02" in part["pages"][0]["b"] and CSS not in part["pages"][0]["b"] and "__JDC__" in part["pages"][0]["b"] and "CSRF-" not in part["pages"][0]["b"]
x = json.loads(unseal(ek, "x", cloud["x"][1]))
assert x == {"s": [["\x02c\x02", CSS]], "files": {"logo-1.png": base64.b64encode(b"PNG").decode()}}, "ما يتكرر مرةً واحدة"
assert not any(KEY.encode() in v[1] for v in cloud.values()) and server.copy_info["bytes"] == sum(len(v[1]) for v in cloud.values())
n0, now = len(calls), T + LC.FIRST + 1
copy.saved_at = now
copy.step(now + 200)
assert len(drawn) == 3, "لم يتغيّر شيء: لا رسم ولا رفع"
server.sig, plan["parts"][0] = "s2", ("now", [("p=2026-12", "f1b", False)])
copy.ask_at = now + 10 ** 6
copy.step(now + 200)
assert len(drawn) == 3, "قبل 5 دقائق: ينتظر"
old = cloud["m2026-12"]
copy.step(now + 301)
assert len(drawn) == 4 and calls[-1] == (["now"], ["x", "now", "m2026-12"]) and cloud["m2026-12"] == old, "بعد 5 دقائق: الجزء الذي تغيّر وحده مكان القديم"
plan["parts"][1] = ("m2026-12", [("v=sales&p=2026-12", "f2b", False), ("v=data&p=2026-12", "f3", False)])
server.sig, copy.saved_at, answer["read"], copy.ask_at = "s3", now, 5, 0
copy.step(now + 5)
assert copy.viewed and len(drawn) == 4
copy.step(now + 11)
assert len(drawn) == 5 and drawn[-1]["v"] == "sales", "يفتحها أحدٌ الآن: خلال 10 ثوانٍ، والصفحة التي تغيّرت وحدها تُرسم"
plan["parts"] = plan["parts"][:1]
server.sig, copy.saved_at, answer["read"] = "s4", now, None
copy.step(now + 400)
assert set(cloud) == {"x", "now"}, "شهرٌ لم يعد مطلوباً يُحذف من السحابة"
for field, value in (("pin", "pbkdf2$1"), ("panel_pin", "pbkdf2$1"), ("verifier", None)):
    before = getattr(server, field)
    setattr(server, field, value)
    server.locked = frozenset({"sales"}) if field == "panel_pin" else frozenset()
    n0 = len(calls)
    copy.ask_at, server.sig = 0, "s9"
    copy.step(now + 9000)
    assert len(calls) == n0, f"{field}: لا نسخة في السحابة"
    setattr(server, field, before)
server.locked = frozenset()
answer["state"], copy.ask_at, n0 = "missing", 0, len(calls)
copy.step(time.time())
copy.step(time.time() + 60)
assert len(calls) == n0 + 1 and copy.retry_at > time.time() + 1500 and len(logs) == 1, "ملف SQL لم يُشغَّل بعد: يُسأل كل نصف ساعة، وسطرٌ واحد في السجل"
answer["state"], copy.retry_at = "offline", 0
copy.step(now + 9000)
assert not copy.dirty(), "بلا إنترنت: الإغلاق لا ينتظر"
server.verifier, answer["state"], copy.retry_at = env["live_key_hash"]("Z" * 43), "ok", 0
rid0 = copy.rid
copy.step(now + 9000)
assert copy.rid != rid0, "مفتاحٌ جديد: عنوانٌ ومفتاح تشفيرٍ جديدان"
big = [(f"v=set&q={i}", "g", True) for i in range(40)]
copy.ask = lambda params, wait=60: {"list": {"cur": "", "parts": [("d2026-12", big)]}} if params.get("v") == "_copy" else {"status": 200, "html": base64.b64encode(os.urandom(90000)).decode()}
server.sig, copy.saved_at = "s10", 0
copy.step(now + 9000)
assert 0 < len(cloud["d2026-12"][1]) <= env["LINK_COPY_PART_MAX"], "جزءٌ أكبر من السقف يُقصّ من آخره (الأقدم)"
print("✔ LinkCopy: كل 5 دقائق ما تغيّر وحده مكان القديم، وثوانٍ حين يفتحها أحد، ولا نسخة مع رمزٍ أو بلا عنوان، والمفتاح لا يُرفع، والسقف محفوظ")

# ═══ ٣) لوحة SVG ═══
import xml.etree.ElementTree as ET
from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
env["pdfmetrics"] = pdfmetrics
env["ar"] = types.SimpleNamespace(track=threading.local())
exec(node_src("SvgCanvas"), env)
c = env["SvgCanvas"]((200, 100), "/l.png?a=1&b=2", 'فاتورة "1"')
with c:
    env["ar"].track.map["ﺪﻤﺣﺃ"] = "أحمد"
    c.setFont("ArFont-Bold", 12); c.setFillColor(Color(1, 0, 0)); c.drawRightString(190, 80, "ﺪﻤﺣﺃ"); c.drawString(10, 80, "<b>&12.50"); c.drawCentredString(100, 50, "7")
    c.saveState(); c.setDash(1.4, 1.8); c.setStrokeColor(Color(0, 0, 1)); c.line(0, 0, 200, 0); c.restoreState(); c.rect(10, 10, 50, 20, fill=1, stroke=0); c.drawImage(None, 5, 60, width=30, height=30); c.showPage(); c.showPage()
assert env["ar"].track.map is None and len(c.pages) == 1, "صفحةٌ فارغة لا تُضاف"
svg = ET.fromstring(c.pages[0]); ns = "{http://www.w3.org/2000/svg}"; t = {e.text: e for e in svg.iter(ns + "text")}
assert set(t) == {"أحمد", "<b>&12.50", "7"} and svg.get("direction") == "ltr", "النص الأصلي لا أشكاله المقلوبة، ومُهرَّب"
assert t["أحمد"].get("direction") == "rtl" and t["أحمد"].get("text-anchor") is None and t["أحمد"].get("y") == "20" and t["أحمد"].get("fill") == "#ff0000" and t["أحمد"].get("font-weight") == "700"
assert t["<b>&12.50"].get("text-anchor") is None and t["7"].get("text-anchor") == "middle"
line = next(svg.iter(ns + "path")); assert line.get("stroke-dasharray") == "1.4 1.8" and line.get("stroke") == "#0000ff" and line.get("d") == "M0 100L200 100"
img = next(svg.iter(ns + "image")); assert img.get("href") == "/l.png?a=1&b=2" and img.get("y") == "10"
print("✔ صورة الفاتورة: أوامر الطباعة نفسها SVG صالحةٌ بنصوصها وألوانها واتجاهها")

# ═══ ٤) الجوال ═══
E = {"APP_VERSION": "2.18.0", "LIVE_OFFLINE_LAYOUT": "L"}
exec(node_src("LIVE_SW_JS"), E); SW = E["LIVE_SW_JS"]
for need in ("SC='jd-static-v2'", "function skey(u){var x=new URL(u);return x.origin+x.pathname}", "await caches.open(SC),k=skey(req.url)", "if(!isPage(z))return pc.delete(q)",
             "if(h&&nav&&!isPage(h)){await c.delete(key);h=null}", "'data-cached=\"1\" '" if False else "data-cached=\"1\"", "if(MIR&&sub==='/ver')", "'c.'+m.f===g.f"):
    assert need in SW, need
assert "await save(key,r)" not in SW, "الخط والأيقونة لا يُحفظان بعنوان الرئيسية"
node = shutil.which("node")
if node:
    a, b = SW.index("function inflate(s){"), SW.index("async function gunzip(b)")
    tmp = tempfile.mkdtemp(); rnd = random.Random(7); cases = [b"", b"a", b"abc" * 9000, os.urandom(70000), json.dumps({"ص": ["قيمة %d" % rnd.randrange(999) for _ in range(20000)]}, ensure_ascii=False).encode()]
    names = []
    for i, data in enumerate(cases):
        for lvl in (0, 1, 9):
            with open(os.path.join(tmp, f"{i}_{lvl}"), "wb") as f:
                f.write(gzip.compress(data, lvl))
            names.append((f"{i}_{lvl}", hashlib.sha256(data).hexdigest()))
    js = SW[a:b] + "const fs=require('fs'),c=require('crypto');for(const n of process.argv.slice(2))console.log(c.createHash('sha256').update(inflate(new Uint8Array(fs.readFileSync(n)))).digest('hex'))"
    io.open(os.path.join(tmp, "t.js"), "w", encoding="utf-8").write(js)
    r = subprocess.run([node, os.path.join(tmp, "t.js")] + [os.path.join(tmp, n) for n, _h in names], capture_output=True, text=True)
    assert r.stdout.split() == [h for _n, h in names], (r.stdout[:300], r.stderr[-400:])
    shutil.rmtree(tmp)
print("✔ الجوال: الملفات الثابتة في مخزنها (الرئيسية تبقى صفحة)، وفكّ الضغط بلا المتصفح يطابقه")

# رمز QR في نافذة المدير: كان يظهر فارغاً دائماً (إصدار الرمز 0) — يُرسم للرابطين ولا يخرج عن مربّعه
exec(node_src("draw_qr_canvas"), env)
for link in ("https://pc.tail1.ts.net/jadeite/m/" + KEY + "/", env["link_page_link"]("https://desktop-abcdefg.tail123456.ts.net", KEY)):
    boxes = []
    canvas = types.SimpleNamespace(delete=lambda *_a: None, cget=lambda _k: 200, create_rectangle=lambda *a, **_k: boxes.append(a))
    assert env["draw_qr_canvas"](canvas, link) and len(boxes) > 300 and min(min(b) for b in boxes) >= 8 and max(max(b) for b in boxes) <= 192, len(boxes)
print("✔ رمز QR للرابط يُرسم")

# ═══ ٥) الرابط الدائم ═══
import make_link_page
assert make_link_page.program()["LIVE_SW_JS"], "يُولَّد من البرنامج"
want = make_link_page.files()
for name, data in want.items():
    path = os.path.join(make_link_page.DOCS, name)
    assert os.path.exists(path) and open(path, "rb").read() == data, f"docs/{name} غير محدّثة: python3 make_link_page.py"
page = want["index.html"].decode("utf-8")
assert env["LINK_PAGE_MARK"] in page and 'content="noindex,nofollow"' in page and "sb_secret" not in page + want["sw.js"].decode("utf-8")
assert "MIR='1'" in want["sw.js"].decode("utf-8") and "@" + "CLOUD@" not in want["sw.js"].decode("utf-8")
print("✔ الرابط الدائم: docs/ مطابقةٌ للبرنامج وبلا بيانات")
print("\n✅ 2.18: نسخة الرابط السحابية والرابط الدائم وصورة الفاتورة سليمة")
