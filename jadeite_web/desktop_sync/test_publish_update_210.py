# -*- coding: utf-8 -*-
"""2.10 نشر تحديث العملاء من برنامج المدير: حزمة العملاء داخل حزمة المدير، وتوقيعها على جهاز المدير (P-256)، ورفعها مكان
المنشورة قبلها (صفٌّ واحد)، وتحقق العميل من الحجم والبصمة والتوقيع ومفتاح الناشر المثبَّت قبل أي تثبيت."""
import ast, base64, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, textwrap, zipfile

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
HERE = os.path.dirname(os.path.abspath(__file__))
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
IS_ADMIN = "IS_ADMIN_BUILD = True" in src


def module_src(name):
    node = next(n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name or name in [
                    getattr(e, "id", None) for e in getattr(t, "elts", ())] for t in n.targets)))
    return ast.get_source_segment(src, node)


LOGS = []
env = {"os": os, "re": re, "json": json, "base64": base64, "hashlib": hashlib, "zipfile": zipfile,
       "datetime": __import__("datetime"), "IS_ADMIN_BUILD": True, "log_cloud_error": lambda *a: LOGS.append(a),
       "CURRENT_SYNC_TOKEN": "tok-1", "time": __import__("time")}
for name in ("_P256_P", "_P256_N", "_P256_G", "_P256_B", "_p256_double", "_p256_add", "p256_mul", "p256_sign",
             "p256_verify", "b64url", "version_tuple", "JUP_FORMAT", "_jup_safe_name", "read_jup_package", "rpc_missing",
             "UPDATE_SIGN_FILE", "UPDATE_PIN_PREF", "UPDATE_SQL_MISSING", "update_sign_message", "update_sign_key",
             "update_public_b64", "_b64url_bytes", "verify_published_update", "cloud_admin_publish_update",
             "cloud_admin_published_update", "_UPDATE_ERR_LOGGED", "cloud_update_latest", "cloud_update_download"):
    exec(module_src(name), env)
verify, sign, mul, N = env["p256_verify"], env["p256_sign"], env["p256_mul"], env["_P256_N"]

# ═══ ١) التحقق من التوقيع ═══
d = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721
x, y = mul(d)
pub = b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")
for i in range(6):
    m = os.urandom(30) + bytes([i])
    sg = sign(d, m)
    assert verify(pub, m, sg) and not verify(pub, m + b"!", sg), "توقيعٌ صحيح ورسالةٌ أخرى لا"
    bad = bytearray(sg); bad[5] ^= 1
    assert not verify(pub, m, bytes(bad))
assert not verify(pub[:64], b"x", sg) and not verify(b"\x04" + b"\x01" * 64, b"x", sg), "نقطةٌ ليست على المنحنى"
assert not verify(pub, b"x", b"\x00" * 64) and not verify(pub, b"x", N.to_bytes(32, "big") * 2)
try:
    from cryptography.hazmat.primitives.asymmetric import ec, utils
    from cryptography.hazmat.primitives import hashes
    k = ec.generate_private_key(ec.SECP256R1())
    m = b"jadeite-update|client|2.10.0|" + b"a" * 64
    r, s = utils.decode_dss_signature(k.sign(m, ec.ECDSA(hashes.SHA256())))
    pn = k.public_key().public_numbers()
    kp = b"\x04" + pn.x.to_bytes(32, "big") + pn.y.to_bytes(32, "big")
    assert verify(kp, m, r.to_bytes(32, "big") + s.to_bytes(32, "big")), "توقيع مكتبةٍ مستقلة يُقبل"
    sg = sign(d, m)
    ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub).verify(
        utils.encode_dss_signature(int.from_bytes(sg[:32], "big"), int.from_bytes(sg[32:], "big")), m,
        ec.ECDSA(hashes.SHA256()))
    print("✔ التحقق متطابقٌ مع مكتبةٍ مستقلة في الاتجاهين")
except ImportError:
    pass
print("✔ تحقق ECDSA P-256 بحسابٍ صريح: الصحيح يُقبل، والمعدَّل والنقطة الخاطئة والقيم خارج المدى تُرفض")

# ═══ ٢) مفتاح الناشر على جهاز المدير ═══
kd = tempfile.mkdtemp()
k1 = env["update_sign_key"](kd)
assert env["update_sign_key"](kd) == k1 and 0 < k1 < N, "يُولَّد مرة ويبقى"
assert re.fullmatch(r"[0-9a-f]{64}", open(os.path.join(kd, "update_sign.key")).read())
if os.name == "posix":
    assert oct(os.stat(os.path.join(kd, "update_sign.key")).st_mode & 0o777) == "0o600"
assert env["update_sign_key"](tempfile.mkdtemp()) != k1, "عشوائيٌّ لكل جهاز"
assert len(env["update_public_b64"](k1)) == 87
print("✔ مفتاح النشر عشوائيٌّ على جهاز المدير وحده (ملف 600) وثابت")

# ═══ ٣) حزمة العملاء داخل حزمة المدير ═══
out = tempfile.mkdtemp()
r = subprocess.run([sys.executable, "-c", "import make_update_package as m, sys; sys.argv=['x']; "
                    f"print(m.build_package('admin', {out!r}, True))"], cwd=HERE, capture_output=True, text=True)
assert r.returncode == 0, r.stdout + r.stderr
admin_jup = r.stdout.strip().splitlines()[-1]
with zipfile.ZipFile(admin_jup) as zf:
    man = json.loads(zf.read("manifest.json"))
    inner = zf.read("client.jup")
assert man["kind"] == "admin" and man["files"]["client.jup"] == hashlib.sha256(inner).hexdigest()
with zipfile.ZipFile(io.BytesIO(inner)) as czf:
    cman = json.loads(czf.read("manifest.json"))
    assert cman["kind"] == "client" and cman["version"] == man["version"] and "client.jup" not in cman["files"]
    csrc = czf.read("rageh-CLIENT.py")
    assert b"IS_ADMIN_BUILD = False" in csrc and b'SUPABASE_SECRET_KEY = ""' in csrc, "نسخة عميل بلا مفتاح"
client_jup = os.path.join(out, f"Jadeite-Client-{man['version']}.jup")
assert open(client_jup, "rb").read() == inner
info = env["read_jup_package"](admin_jup)
assert "client.jup" in info["files"], "تُفكّ مع ملفات المدير فيجدها «📢 نشر للعملاء»"
print(f"✔ حزمة المدير {man['version']} تحمل حزمة العملاء بالإصدار نفسه (client.jup ببصمتها، نسخة عميل بلا مفتاح)")

# ═══ ٤) النشر من المدير ═══
class Q:
    def __init__(self, sb, table):
        self.sb, self.table, self.op, self.payload, self.kw, self.filters = sb, table, None, None, {}, []

    def upsert(self, row, **kw):
        self.op, self.payload, self.kw = "upsert", row, kw
        return self

    def select(self, cols):
        self.op, self.payload = "select", cols
        return self

    def eq(self, k, v):
        self.filters.append((k, v))
        return self

    def execute(self):
        self.sb.calls.append((self.table, self.op, self.payload, self.kw, self.filters))
        if self.sb.fail:
            raise Exception(self.sb.fail)
        if self.op == "upsert":
            self.sb.rows[self.payload["channel"]] = self.payload
            return type("R", (), {"data": [self.payload]})()
        return type("R", (), {"data": [{k: v for k, v in r.items() if k in ("version", "published_at", "size")}
                                       for r in self.sb.rows.values()]})()


class SB:
    def __init__(self):
        self.calls, self.rows, self.fail = [], {}, None

    def table(self, name):
        return Q(self, name)

    def rpc(self, name, args):
        self.calls.append(("rpc", name, args))
        sbx = self

        class R:
            def execute(self_inner):
                if sbx.fail:
                    raise Exception(sbx.fail)
                row = sbx.rows.get("client")
                if name == "app_update_latest":
                    data = [] if not row else [{"out_" + k: row[k] for k in ("version", "runtime", "size", "sha256",
                                                                              "sig", "pub", "notes")}]
                else:
                    data = row["data"] if row and row["version"] == args["p_version"] else None
                return type("D", (), {"data": data})()
        return R()


sb = SB()
env["get_supabase_admin_client"] = lambda: sb
env["get_supabase_public_client"] = lambda: sb
ok_, why = env["cloud_admin_publish_update"](admin_jup, kd)
assert not ok_ and "حزمة المدير لا تُنشر" in why and not sb.calls, "حزمة المدير لا تُنشر أبداً"
ok_, ver = env["cloud_admin_publish_update"](client_jup, kd)
assert ok_ and ver == man["version"]
table, op, row, kw, _f = sb.calls[-1]
raw = open(client_jup, "rb").read()
assert table == "app_updates" and op == "upsert" and kw == {"on_conflict": "channel"} and row["channel"] == "client"
assert base64.b64decode(row["data"]) == raw and row["size"] == len(raw) and row["sha256"] == hashlib.sha256(raw).hexdigest()
assert row["pub"] == env["update_public_b64"](k1) and row["notes"] == cman["notes"] and row["runtime"] == cman["runtime"]
assert verify(env["_b64url_bytes"](row["pub"]), env["update_sign_message"](ver, row["sha256"]), env["_b64url_bytes"](row["sig"]))
assert "SECRET" not in json.dumps({k: v for k, v in row.items() if k != "data"})
assert env["cloud_admin_published_update"]()["version"] == ver
env["IS_ADMIN_BUILD"] = False
assert env["cloud_admin_publish_update"](client_jup, kd)[0] is False, "برنامج العميل لا ينشر"
env["IS_ADMIN_BUILD"] = True
sb.fail = 'relation "public.app_updates" does not exist'
assert env["cloud_admin_publish_update"](client_jup, kd) == (False, env["UPDATE_SQL_MISSING"]), "ملف السحابة لم يُشغَّل"
assert env["cloud_admin_published_update"]() == {"error": env["UPDATE_SQL_MISSING"]}
sb.fail = None
print("✔ النشر: حزمة العملاء وحدها، موقّعةً على جهاز المدير، مكان المنشورة قبلها (صفٌّ واحد)، ورسالةٌ واضحة إن لم يُشغَّل ملف السحابة")

# ═══ ٥) العميل: الفحص والتنزيل والتحقق ═══
meta = env["cloud_update_latest"]("cid-1")
assert meta["version"] == ver and meta["sha256"] == row["sha256"] and sb.calls[-1][2] == {"p_client_id": "cid-1",
                                                                                             "p_sync_token": "tok-1"}
got = env["cloud_update_download"]("cid-1", ver)
assert got == raw and sb.calls[-1][2]["p_version"] == ver
assert env["cloud_update_download"]("cid-1", "0.0.1") is None
env["CURRENT_SYNC_TOKEN"] = None
assert env["cloud_update_latest"]("cid-1") is None and env["cloud_update_download"]("cid-1", ver) is None, "بلا رمز: لا شيء"
env["CURRENT_SYNC_TOKEN"] = "tok-1"
# (2.13.1) الفحص كل دقيقة: بلا إنترنت يُسجَّل الخطأ مرةً لا مع كل فحص
n0 = len(LOGS)
sb.fail = "connection refused"
assert all(env["cloud_update_latest"]("cid-1") is None for _ in range(5))
assert len(LOGS) == n0 + 1, LOGS[n0:]
sb.fail = None
assert env["cloud_update_latest"]("cid-1")["version"] == ver, "عاد الإنترنت: يعمل"
vp = env["verify_published_update"]
ok_, why, p1 = vp(got, meta, None)
assert ok_ and p1 == row["pub"], "أول تحديث: يُقبل ويُعرف مفتاح الناشر"
assert vp(got, meta, row["pub"])[0], "والتالي بالمفتاح نفسه"
bad = bytearray(got); bad[100] ^= 1
assert not vp(bytes(bad), meta, None)[0] and "البصمة" in vp(bytes(bad), meta, None)[1], "حزمةٌ معدَّلة"
assert not vp(got[:-1], meta, None)[0], "ناقصة"
k2 = env["update_sign_key"](tempfile.mkdtemp())
forged = dict(meta, pub=env["update_public_b64"](k2))
assert not vp(got, forged, None)[0] and "توقيع" in vp(got, forged, None)[1], "توقيعٌ لا يطابق المفتاح المرسل"
forged["sig"] = env["b64url"](sign(k2, env["update_sign_message"](ver, meta["sha256"])))
assert vp(got, forged, None)[0], "(توقيعٌ صحيح بمفتاحٍ آخر يصحّ وحده…)"
ok_, why, _p = vp(got, forged, row["pub"])
assert not ok_ and "غير المعروف لهذا الجهاز" in why, "…لكنه يُرفض على جهازٍ ثبّت مفتاح المدير"
assert not vp(got, dict(meta, version="2.10"), None)[0] and not vp(None, meta, None)[0]
print("✔ العميل: يفحص ويُنزّل برمز حسابه وحده، ويرفض الحزمة المعدَّلة أو الناقصة أو بتوقيعٍ خاطئ أو بمفتاح ناشرٍ غير المثبَّت")

# ═══ ٦) الواجهة ═══
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")
lines = src.splitlines()


def member(name, klass=cls):
    node = next(m for m in klass.body if isinstance(m, ast.FunctionDef) and m.name == name)
    return "\n".join(lines[node.lineno - 1:node.end_lineno])


chk, apply_, inst, upd = (member("check_published_update"), member("apply_published_update_check"),
                          member("install_published_update"), member("open_app_update"))
assert "self.after(self.UPDATE_CHECK_MS if IS_ADMIN_BUILD else" in chk and "cloud_update_latest(self.client_id)" in chk
# (2.13.1) العميل يفحص كل دقيقة (كان كل نصف ساعة فلا يظهر المنشور إلا بعد إعادة فتح البرنامج)، والمدير كما كان
assert "UPDATE_CHECK_CLIENT_MS = 60 * 1000" in src and "UPDATE_CHECK_MS = 30 * 60 * 1000" in src
assert 'getattr(self, "UPDATE_CHECK_CLIENT_MS", 60_000)' in chk
assert 'if self.__dict__.get("_upd_checking") or getattr(self, "_published_busy", False):' in chk, "فحصٌ واحد، ولا أثناء التنزيل"
assert chk.index("self._upd_checking = False") < chk.index("self.apply_published_update_check(res)")
assert apply_.index("if not meta:\n            return") < apply_.index('version_tuple(meta.get("version")) <= version_tuple(APP_VERSION)'), \
    "انقطاعٌ لحظي لا يُخفي الشريط"
assert apply_.index('if getattr(self, "_published_busy", False):') < apply_.index('"⬆️ تثبيت الآن", self.install_published_update'), "التنزيل جارٍ: الزرّ كما هو"
assert 'if getattr(self, "view_only", False):' in chk, "مرآة المدير لا تفحص"
assert "version_tuple(meta.get(\"version\")) <= version_tuple(APP_VERSION)" in apply_ and "self.update_bar_hide()" in apply_
assert '"⬆️ تثبيت الآن", self.install_published_update' in apply_ and "embedded_runtime()" in apply_
assert "verify_published_update(raw, meta, load_ui_prefs().get(UPDATE_PIN_PREF))" in inst
assert 'info.get("build") != "client" or info.get("version") != meta["version"]' in inst
assert "save_ui_pref(UPDATE_PIN_PREF, pub)" in inst and "self.open_app_update(preset=path)" in inst
bar = member("update_bar_show")
assert "update_bar_btn" in bar and "close" not in bar.lower().replace("closing", ""), "بلا زرّ إغلاق: يبقى حتى يُثبَّت"
assert "load(preset, True)" in upd and 'if not IS_ADMIN_BUILD and not state["published"]:' in upd and \
    "save_ui_pref(UPDATE_PIN_PREF, None)" in upd, "ملفٌّ يختاره العميل بنفسه وحده يُعيد قبول مفتاحٍ جديد"
assert 'IS_ADMIN_BUILD and not getattr(self, "restricted", False)' in upd and "self.build_publish_card(win, btns)" in upd
card = member("build_publish_card")
assert "cloud_admin_publish_update(path)" in card and "embedded_client_package()" in card and "askyesno" in card
assert 'if not IS_ADMIN_BUILD:\n                self.after(8000, self.check_published_update)' in src
adm = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "AdminPanel")
adm_src = "\n".join(lines[adm.lineno - 1:adm.end_lineno])
assert "self.after(6000, self.check_published_update)" in adm_src and "build_publish_card = GoldSystemApp.build_publish_card" in adm_src
print("✔ الواجهة: شريط «⬆️ تحديث جديد» عند العميل يبقى حتى يُثبَّت (يظهر خلال دقيقة من النشر — 2.13.1)، والتثبيت بنافذة التحديث المعتادة؛ "
      "و«📢 نشر للعملاء» في برنامج المدير (لا للمدير المساعد)")
shutil.rmtree(out, ignore_errors=True)
print("\n✅ 2.10: نشر تحديث العملاء من برنامج المدير — موقّعٌ ومتحقَّقٌ منه، وصفٌّ واحد في السحابة")
