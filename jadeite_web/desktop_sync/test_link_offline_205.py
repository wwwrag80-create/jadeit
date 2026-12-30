# -*- coding: utf-8 -*-
"""2.05 رابط المدير يعمل والجهاز مطفأ:
  ١) البرنامج هو الخادم (كما هو)، و«عامل الخدمة» على الجوال: كل صفحة من الجهاز أولاً، وإن لم يرد خلال ثوانٍ (أو كان مطفأً)
     فآخر نسخةٍ محفوظة — وصفحةٌ لم تُحفظ ← «📒 الكشوف»؛
  ٢) «هل تغيّر شيء؟» كل دقيقة: بصمةٌ صغيرة تتغيّر مع كل حفظ — تغيّرت ← تتحدث الصفحة وحدها (لا وأنت تكتب)؛
  ٣) لا يُنزَّل إلا ما تغيّر: كل الصفحات ببصماتها (بصمة كل فترة بحركاتها وما قبلها)؛
  ٤) الجوال يحسب بنفسه: صفوف كشوف كل فترة (والعمال بـ«ذهب/باقي» الفترة)، والأسماء والأطقم للبحث؛
  ٥) التسجيل والجهاز مطفأ: تُحفظ العملية على الجوال بترتيبها ورقمها الفريد، وتُرسل وحدها حين يعود، والرقم يُحفظ في القاعدة
     مع نتيجتها فلا تُسجَّل مرتين أبداً."""
import ast, collections, datetime, hashlib, io, json, os, re, shutil, sqlite3, subprocess, sys, tempfile, textwrap, types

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


def module_src_205(name):
    return ast.get_source_segment(src, module_node(name))


def module_node(name):
    return next(n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets)))


SW = ast.literal_eval(module_node("LIVE_SW_JS").value.func.value.func.value)     # (2.07) .replace(@APP@، @LAYOUT@)
CLIENT = ast.literal_eval(module_node("LIVE_CLIENT_JS").value)
BOOK = ast.literal_eval(next(m for m in cls.body if isinstance(m, ast.Assign)
                             and getattr(m.targets[0], "id", "") == "LIVE_BOOK_JS").value)

# ═══ ٠) الصياغة (إن وُجد node) ═══
node = shutil.which("node")
if node:
    tmp = tempfile.mkdtemp()
    for name, js in (("sw", SW), ("client", CLIENT), ("book", BOOK)):
        path = os.path.join(tmp, name + ".js")
        io.open(path, "w", encoding="utf-8").write(js)
        r = subprocess.run([node, "--check", path], capture_output=True, text=True)
        assert r.returncode == 0, (name, r.stderr[-400:])
    print("✔ «عامل الخدمة» وبرنامج الصفحة و«📒 الكشوف» سليمة الصياغة (node --check)")
for js in (CLIENT, BOOK):                         # المضمَّنان في الصفحة («عامل الخدمة» ملفٌّ مستقل)
    assert "</script" not in js.lower(), "لا يُغلق وسم الصفحة"

# ═══ ١) «عامل الخدمة» والصفحة والكشوف (2.07 بنى عليها — وتفاصيلها في test_link_207) ═══
for need in ("pageFetch(req,e)", "late(p,25000)", "await others(c,u)", "if(sub==='/ver'||sub==='/offline/list'",
             "qAdd({url:req.url,body:body", "self.registration.sync.register('mw-out')", "body:it.body+'&_q=1'",
             "await qDel(it.seq)", "back.searchParams.set('qd','1')", "if(nav&&(hit||alt)&&isDown())ms=1500;"):
    assert need in SW, need
assert SW.index("return locked(hit)?lockedPage(u):fromCache(hit,t,key)}") < SW.index("late(p,25000)") < SW.index("return waitPage(u,why,code,await others(c,u))"), \
    "جهازٌ بطيء تُنتظر صفحته؛ و(2.15) ما لم يُحفظ يُسمّى ومعه روابط المحفوظ — لا تُعرض فترةٌ أو قسمٌ غيره مكانه"
assert "nearest(" not in SW
assert SW.index("await qDel(it.seq)") > SW.index("j=await r.json()"), "يُحذف من الطابور بعد قبول الجهاز وحده"
print("✔ «عامل الخدمة»: الجهاز أولاً ثم المحفوظ، وصفحةٌ لم تُحفظ تُسمّى (والجهاز البطيء تُنتظر صفحته)، "
      "والعملية والجهاز مطفأ تُحفظ بعنوانها وترتيبها وتُرسل وحدها (ولا تُحذف من الجوال إلا بعد قبولها)")
for need in ("navigator.serviceWorker.register(PRE+'/sw.js',{scope:PRE+'/'})", "?w='+encodeURIComponent(last)", "n.value=uid()", "crypto.randomUUID()",
             "sw({t:'flush'})", "f.getAttribute('data-sent')", "sw({t:'sync',k:K,v:j.v})"):
    assert need in CLIENT, need
for need in ("B+'?v=data&p='", "J('_meta')", "رصيد سابق", "ذهب/باقي", "🧾 خرج مبيعات", "رقم الصف في الدفعة"):
    assert need in BOOK, need
print("✔ الصفحة: «عامل الخدمة»، والبصمة (الدفع المعلّق)، ورقمٌ فريد لكل إرسال؛ و«📒 الكشوف» بالرصيد السابق والأطقم")

# ═══ ٢) الخادم: «/sw.js» بلا مفتاح، والصفحات بالمفتاح ═══
env = {"ALLOWANCE_8": 0.008, "ALLOWANCE_4": 0.004, "re": re, "time": types.SimpleNamespace(sleep=lambda s: None, monotonic=lambda: 0.0), "threading": __import__("threading"),
       "sys": sys, "os": os, "hashlib": hashlib, "LIVE_SW_JS": SW, "json": json, "datetime": datetime, "APP_VERSION": "x",
       "LIVE_PATH_PREFIX": "/jadeite"}
for fn in ("live_escape", "live_same", "live_key_hash", "live_hmac", "live_sw_text", "LiveViewServer"):
    exec(compile(ast.Module(body=[module_node(fn)], type_ignores=[]), fn, "exec"), env)
srv = env["LiveViewServer"]("secret-key-123", collections.deque())
srv.WAIT_SECONDS = 0.2
st, body, _h, hdrs = srv.respond(b"GET /sw.js HTTP/1.1\r\nHost: x\r\n\r\n")
assert st == 200 and body.decode("utf-8") == env["live_sw_text"](SW, ("", ""), dict(srv.HEADERS)["Content-Security-Policy"]).decode("utf-8") and "@" + "CSP@" not in body.decode("utf-8") and dict(hdrs)["Content-Type"].startswith("application/javascript")
assert dict(hdrs)["Service-Worker-Allowed"] == "/"
st, _b, _h, _hd = srv.respond(b"GET /?v=sig HTTP/1.1\r\nHost: x\r\n\r\n")
assert st == 404, "البيانات بالمفتاح وحده"
st, _b, _h, _hd = srv.respond(b"GET /m/secret-key-123/?v=sig HTTP/1.1\r\nHost: x\r\n\r\n")
assert st == 503 and not srv.pending, "(2.07) بلا بصمةٍ بعد: «انتظار» من خيط الخادم"
srv.sig = "abc123"
st, b, _h, hd = srv.respond(b"GET /m/secret-key-123/?v=sig HTTP/1.1\r\nHost: x\r\n\r\n")
assert st == 200 and json.loads(b)["sig"] == "abc123" and not srv.pending and dict(hd)["Content-Type"].startswith(
    "application/json"), "«هل تغيّر شيء؟» فوراً من خيط الخادم"
st, _b, _h, _hd = srv.respond(b"GET /m/wrong-key/?v=sig HTTP/1.1\r\nHost: x\r\n\r\n")
assert st == 404 and not srv.pending
tick = member("_live_tick")
assert 'live["server"].sig = self.live_data_sig()' in tick and 'if posted or now - live.get("sig_at", 0) >= 1:' in tick
csp = dict(srv.HEADERS)["Content-Security-Policy"]
assert "worker-src 'self'" in csp and "connect-src 'self'" in csp
print("✔ الخادم: «/sw.js» بلا مفتاح (لا بيانات فيه) وبرأس «عامل الخدمة»، والبيانات بالمفتاح وحده، وCSP يسمح بالعامل؛ "
      "و«هل تغيّر شيء؟» يُجاب فوراً من خيط الخادم (البصمة يكتبها البرنامج كل ثانية وبعد كل حفظ) — جهازٌ مشغولٌ لا يبدو مطفأً")

# ═══ ٣) البصمة، وبصمات الفترات، وقائمة الصفحات ═══
ns = {"ALLOWANCE_8": 0.008, "ALLOWANCE_4": 0.004, "hashlib": hashlib, "json": json, "datetime": datetime, "re": re, "APP_VERSION": "2.05.0", "sqlite3": sqlite3,
      "SALE_READ_STATUSES": ("ACTIVE", "SETTLED_INOUT", "MEMO"), "log_cloud_error": lambda *a: None,
      "new_live_token": lambda: hashlib.sha1(os.urandom(8)).hexdigest(), "contextlib": __import__("contextlib"),
      "threading": __import__("threading"), "os": os}
exec(module_src_205("_LiveTxnConn"), ns)
MEMBERS = ("live_json", "live_data_sig", "live_period_fps", "allowance_rate_history", "allowance_worker_history", "allowance_worker_entry", "allowance_rates", "allowance_rates_sig", "live_detail_pages", "live_add_pages", "live_manifest",
           "LIVE_PREFETCH_DETAIL", "LIVE_OPS_SQL", "LIVE_OPS_KEEP_DAYS", "_LIVE_UID", "live_op_result", "live_op_save",
           "live_post", "live_ledger_cache", "live_data_bundle", "inv_period", "WEB_NONCES_SQL", "LIVE_USER",
           "live_txn", "_LIVE_BAD_NUM", "live_bad_numbers")
exec("class App:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS) + '''
    LIVE_SCREENS = (("stages", "", ""), ("khayas", "", ""), ("sales", "", ""), ("inbound", "", ""), ("factory", "", ""),
                    ("losses", "", ""))
    SALE_KINDS = ("ذهب", "الماس")
    CAST_OPERATIONS = ("صب", "تحليل")
    TREASURY_KINDS = (("سدايا", ""), ("سلاسل", ""))

    def live_track_fp(self, period):            # (2.18.1) بصمة «تتبع رقم التشغيل» بكل فتراته: إثباتها في e2e/all_ops/linkfresh
        return "t"

    SET_TRACK_KEY = "تتبع"
    LIVE_KEEP_MSGS = 40
    SALE_TYPES = ("مبيعات ذهب",)
    JOURNAL_TYPES = ("قيد يومي مدين", "قيد يومي دائن")

    def __init__(self, db):
        self.db_path, self.invoices, self.invoice_counter = db, {}, 0
        self.categories = {"المصنعين": ["أحمد"], "المركبين": ["خالد"], "الموردين": ["زبون"]}
        self.current_display_month, self.locked = "2026-12", set()
        self.handled = []

    def locked_periods(self):
        return self.locked

    def live_periods(self):
        return sorted({self.inv_period(i) for i in self.invoices.values()} | {self.current_display_month}, reverse=True)

    LIVE_ALL_SCREENS, LOSSES_ALL = ("factory", "losses", "recent"), "الكل"

    def live_home_period(self):
        return self.current_display_month

    def live_forms(self):
        return [("mfg", "", ""), ("sale", "", "")]

    def live_form(self, key, params):
        return {"subs": ("kind", "ذهب", [("ذهب", ""), ("الماس", "")])} if key == "sale" else {"subs": None}

    def get_account_statement_options(self):
        return ["زبون"]

    def _account_ledger_rows_all(self, name):
        return [{"رقم الفاتورة": i["رقم الفاتورة"], "التاريخ": i["التاريخ"], "الاسم": name, "مدين": i["الوزن"], "دائن": 0.0,
                 "البيان": "x", "period": self.inv_period(i)} for i in self.invoices.values() if i["الاسم"] == name]

    def is_debit_nature_account(self, name):
        return False

    def invoices_by_name(self):
        out = {}
        for i in self.invoices.values():
            out.setdefault(i["الاسم"], []).append(i)
        return out

    def normalize_set_number(self, t):
        return str(t or "").strip()

    def brand_display_name(self):
        return "مصنع"

    def sale_note_of(self, b):
        return ""

    def live_do_add(self, params):
        self.handled.append(params.get("n"))
        return {"ok": True, "lines": ["✔ سُجّلت"], "ids": [len(self.handled)]}

    def live_device_notice(self, result):
        pass

    live_do_move = live_do_control = live_do_any_delete = live_do_inbound = live_do_journal = live_do_add
    live_do_recovery = live_do_machine = live_do_sale_edit = live_do_locks = live_do_add

    def load_data_from_db(self):
        pass

    def recalculate_all(self):
        pass

    def live_url(self, params, **ch):
        return "/?" + "&".join(f"{k}={v}" for k, v in dict(params, **ch).items() if v)
''', ns)
tmp = tempfile.mkdtemp()
a = ns["App"](os.path.join(tmp, "db.sqlite"))
n = [0]


def add(name, typ, w, period, status="ACTIVE"):
    n[0] += 1
    a.invoice_counter = n[0]
    a.invoices[n[0]] = {"رقم الفاتورة": n[0], "الاسم": name, "النوع": typ, "الوزن": w, "period": period,
                        "التاريخ": f"{period}-05 09:00:00", "settled_status": status, "set_number": "", "row_number": "1"}
    a._inv_version = a.__dict__.get("_inv_version", 0) + 1
    return n[0]


add("أحمد", "صرف ذهب", 50.0, "2026-11")
add("أحمد", "قبض ذهب", 48.0, "2026-11")
add("أحمد", "صرف ذهب", 10.0, "2026-12")
add("زبون", "مبيعات ذهب", 5.0, "2026-12")
s1 = a.live_data_sig()
f1 = a.live_period_fps()
assert set(f1) == {"2026-11", "2026-12"} and a.live_data_sig() == s1, "ثابتةٌ ما لم يتغيّر شيء"
a.invoices[3]["الوزن"] = 11.0
a._inv_version += 1
s2, f2 = a.live_data_sig(), a.live_period_fps()
assert s2 != s1 and f2["2026-12"] != f1["2026-12"] and f2["2026-11"] == f1["2026-11"], \
    "تعديلٌ في ديسمبر: بصمته وحدها (نوفمبر كما هو — لا يُنزَّل)"
a.invoices[1]["الوزن"] = 51.0
a._inv_version += 1
f3 = a.live_period_fps()
assert f3["2026-11"] != f2["2026-11"] and f3["2026-12"] != f2["2026-12"], "تعديلٌ في نوفمبر: ونوفمبر وما بعده (الرصيد المُرحَّل)"
a.categories["المصنعين"].append("سالم")
assert a.live_data_sig() != s2, "اسمٌ جديد يغيّر البصمة"
m = a.live_manifest()
qs = [p for p, _f in m["pages"]]
assert qs[0] == "p=2026-12" and "v=book" in qs and "v=recent" in qs
assert {"p=2026-11", "v=bal&p=2026-11", "v=bal&p=2026-11&c=tr", "v=recent&p=2026-11", "v=add&p=2026-12", "v=set"} <= set(qs), \
    "2.15: كل ما يُضغط في الصفحات محفوظٌ هو أيضاً"
assert "v=khayas&p=2026-11" in qs and "v=stages&p=2026-12&c=%D8%A7%D9%84%D9%85%D8%B5%D9%86%D8%B9%D9%8A%D9%86&w=%D8%B3%D8%A7%D9%84%D9%85" in qs
assert "v=add&f=sale&p=2026-12&kind=%D8%A7%D9%84%D9%85%D8%A7%D8%B3" in qs, "ونماذج الإضافة (وأنواعها) للتسجيل والجهاز مطفأ"
assert [d for d, _f in m["data"]][:2] == ["v=data&p=_meta", "v=data&p=2026-12"]
assert dict(m["pages"])["v=khayas&p=2026-11"] == a.live_period_fps()["2026-11"]
print("✔ البصمة تتغيّر مع كل حفظ (والأسماء)، وبصمة الفترة بحركاتها وما قبلها — تعديلٌ في ديسمبر لا يُنزّل نوفمبر — "
      "وقائمة الصفحات (الأحدث أولاً) بالأقسام والعمال والنماذج و«📒 الكشوف» وبيانات كل فترة")

# ═══ ٤) بيانات الجوال ═══
meta = a.live_data_bundle("_meta")
names = {x[0]: x for x in meta["names"]}
assert names["زبون"][2] == 0 and names["أحمد"][1:] == [1, 1], "العامل: «ذهب/باقي» فترته"
b11 = a.live_data_bundle("2026-11")
assert [r[2:4] for r in b11["a"]["أحمد"]] == [[51.0, 0.0], [0.0, 48.0]], "صرفٌ مدين وقبضٌ دائن"
assert a.live_data_bundle("2026-12")["a"]["زبون"][0][2] == 5.0
print("✔ بيانات الجوال: الأسماء بطبيعتها (والعمال بفترتهم)، وصفوف كل فترة — يحسب بها الرصيد في أي فترة والجهاز مطفأ")

# ═══ ٥) الرقم الفريد: لا تُسجَّل العملية مرتين أبداً ═══
a._live = {"msgs": {}, "nonces": collections.deque(maxlen=500)}
P = {"k": "x", "a": "add", "v": "add", "f": "mfg", "n": "uid-1234567890"}
r1 = a.live_post(dict(P))
assert r1["status"] == 303 and a.handled == ["uid-1234567890"]
a._live["nonces"].clear()                         # إعادة تشغيل البرنامج: الذاكرة فارغة والقاعدة باقية
r2 = a.live_post(dict(P, _q="1"))
j = json.loads(r2["body"])
assert j["dup"] and j["ok"] and a.handled == ["uid-1234567890"], "وصلت من قبل: لا تُكرَّر"
assert j["lines"][0].startswith("↩️ هذه العملية وصلت من قبل وسُجّلت مرةً واحدة")
r3 = json.loads(a.live_post(dict(P, n="uid-abcdefghij", _q="1"))["body"])
assert r3["ok"] and not r3["dup"] and a.handled == ["uid-1234567890", "uid-abcdefghij"] and r3["lines"] == ["✔ سُجّلت"]
with sqlite3.connect(a.db_path) as c:
    rows = c.execute("SELECT nonce, 1, result FROM web_nonces ORDER BY nonce").fetchall()     # (2.07) web_nonces
assert [x[0] for x in rows] == ["uid-1234567890", "uid-abcdefghij"] and json.loads(rows[0][2])["ids"] == [1]
bad = json.loads(a.live_post(dict(P, n="x' OR 1=1 --", _q="1"))["body"])
assert not bad["ok"] and len(a.handled) == 2, "رقمٌ غير صالح لا يُقبل"
print("✔ الرقم الفريد محفوظٌ في القاعدة مع نتيجة العملية وأرقام حركاتها: أُعيد إرسالها (ولو بعد إعادة تشغيل البرنامج) "
      "← «وصلت من قبل» ولا تُكرَّر، والإرسال من محفوظات الجوال يعود بالنتيجة نفسها")

html = member("live_html")
assert 'data-sig="{esc(self.live_data_sig())}"' in html and "<script>{LIVE_CLIENT_JS}</script></body></html>" in html
assert '("book", "الكشوف", "📒")' in member("LIVE_TOOLS") and "<script>{self.LIVE_BOOK_JS}</script>" in member("live_view_book")
resp = member("live_respond")
assert 'if view == "sig":' in resp and 'if view == "manifest":' in resp and 'if view == "data":' in resp
print("✔ كل صفحة ببصمتها ووقتها وبرنامجها، و«📒 الكشوف» في الشريط")
print("\n✅ 2.05: الرابط والجهاز مطفأ — الجوال يحفظ ويحسب ويسجّل ويرسل وحده، بلا تكرار")
