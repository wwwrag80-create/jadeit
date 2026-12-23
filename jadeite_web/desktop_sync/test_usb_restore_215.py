# -*- coding: utf-8 -*-
"""2.15 النسخ إلى أكثر من فلاشة والاستعادة على أي جهاز، ذهاباً وإياباً (بلا واجهة — والبرنامج الحقيقي بشاشاته في
e2e/usb_roundtrip_e2e.py): جهازان بمحرّكٍ واحد، ونسبُ البيانات يعرف التكملة من الأقدم من المختلف، والتالف يُرفض، وجهازٌ لا يطمس
نسخة جهازٍ آخر. ثم: الشريط السفلي، والرابط بلا لوحة تحكم، والتحديث بلا «ما الجديد»."""
import ast, contextlib, datetime, gc, hashlib, io, json, os, re, shutil, sqlite3, sys, tempfile, time

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
CORE = src[src.index('USB_BACKUP_PREF = "usb_backup_v1"'):src.index("try:\n    _apply_theme_defaults()")]
CID = "c1"


def node(name):
    return next(x for x in tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name == name)


def fn(name):
    return ast.get_source_segment(src, node(name))


def member(name, of="GoldSystemApp"):
    return ast.get_source_segment(src, next(m for m in node(of).body if isinstance(m, ast.FunctionDef) and m.name == name))


def device(name):
    """جهازٌ مستقل: مجلده وتفضيلاته واسمه وبصمته — والمحرّك نفسه"""
    root, prefs = tempfile.mkdtemp(prefix="dev"), {}
    env = dict(os=os, sys=sys, sqlite3=sqlite3, shutil=shutil, json=json, time=time, datetime=datetime, contextlib=contextlib,
               hashlib=hashlib, re=re, gc=gc, APP_VERSION="2.15.0", APP_DATA_DIR=root, log_cloud_error=lambda *a: None,
               DIGEST_SKIP_TABLES=("sync_state", "sync_outbox"),
               _make_dir=lambda p: (os.makedirs(p, exist_ok=True), p)[1], load_ui_prefs=lambda: dict(prefs),
               save_ui_pref=lambda k, v: prefs.__setitem__(k, v),
               device_identity=lambda: (hashlib.sha256(name.encode()).hexdigest()[:32], name + " · Windows 11"))
    for f in ("_remove_db_files", "replace_db_file", "db_content_digest", "version_tuple"):
        exec(fn(f), env)
    exec(CORE, env)
    env.update(prefs=prefs, root=root, db=os.path.join(root, "Data", "client.db"))
    os.makedirs(os.path.dirname(env["db"]))
    return env


def run(db, *stmts):
    with contextlib.closing(sqlite3.connect(db)) as c:
        for sql, *args in stmts:
            c.execute(sql, args)
        c.commit()


def init(db):
    run(db, ("PRAGMA journal_mode=WAL",),
        ("CREATE TABLE invoices(invoice_id INTEGER PRIMARY KEY,date_time TEXT,name TEXT,op_type TEXT,weight REAL,"
         "settled_status TEXT,period TEXT)",), ("CREATE TABLE names(id INTEGER PRIMARY KEY,name TEXT)",),
        ("CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT)",),
        ("CREATE TABLE deleted_invoices(bin_id INTEGER PRIMARY KEY, x TEXT)",),
        ("CREATE TABLE change_log(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, action TEXT, invoice_id INTEGER)",))


clock = [0]


def add(d, inv, name, w):
    clock[0] += 1
    run(d["db"], ("INSERT OR REPLACE INTO invoices VALUES(?,?,?,?,?,?,?)", inv, "2026-12-20", name, "صرف", w, "ACTIVE", "2026-12"),
        ("INSERT INTO change_log(ts,action,invoice_id) VALUES(?,?,?)", f"2026-12-20 10:00:{clock[0]:02d}", "إضافة", inv))


def rows(d):
    with contextlib.closing(sqlite3.connect(d["db"])) as c:
        return c.execute("SELECT invoice_id,name,weight FROM invoices ORDER BY 1").fetchall()


def backup(d, *folders):
    d["bump_backup_lineage"](d["db"])
    snap, meta = d["make_backup_snapshot"](d["db"], CID, "مصنع #1 الأمل")
    out = [d["usb_deliver"](snap, meta, f) for f in folders]
    d["_remove_db_files"](snap)
    assert all(o[0] for o in out), out
    return [o[1] for o in out]


def restore(d, path, cid=CID):
    st = d["stage_backup"](path, os.path.join(d["root"], "Restore"))
    cmp = d["compare_with_backup"](d["db"], st["path"])
    text, risky = d["restore_question"](st, cmp, cid, "مصنع")
    done = d["restore_staged_backup"](st, d["db"], os.path.join(d["root"], "Backups"))
    return cmp["rel"], risky, done, text


A, B = device("جهاز المصنع"), device("DESKTOP-B")
usb, disk = tempfile.mkdtemp(prefix="usb"), tempfile.mkdtemp(prefix="disk")

# ═══ ١) النسخ إلى مكانين معاً ═══
A["prefs"]["usb_backup_v1"] = {"id": "old", "rel": "x", "path": "/none"}
assert [t["id"] for t in A["usb_load_targets"]()] == ["old"], "مكان 2.12–2.14 ينتقل إلى القائمة"
A["prefs"].clear()
init(A["db"])
for n in range(1, 6):
    add(A, n, "أحمد", n * 1.5)
json.dump({"sales": {"rows": [1]}}, io.open(A["db"] + ".drafts.json", "w"))
A["prefs"].update(theme="Dark", scale_port="COM3", live_login_pin="SECRETPIN", live_view_token="SECRETTOKEN")
f1, f2 = A["usb_add_target"](usb)[1], A["usb_add_target"](disk)[1]
assert A["usb_add_target"](usb)[0] and len(A["usb_load_targets"]()) == 2, "المكان نفسه مرتين: مرةً واحدة"
assert A["prefs"]["usb_backup_v1"]["path"] == f1, "الرجوع لإصدارٍ سابق يجد مكانه"
first = backup(A, f1, f2)
raw = b"".join(open(os.path.join(f1, n), "rb").read() for n in os.listdir(f1))
assert b"SECRET" not in raw, "لا رموز ولا مفاتيح الرابط على الفلاشة"
meta = json.load(io.open(first[0][:-3] + ".json", encoding="utf-8"))
assert meta["rows"] == 5 and meta["client_id"] == CID and meta["device"] == "جهاز المصنع" and len(meta["v"]) == 1
v0 = A["bump_backup_lineage"](A["db"])
run(A["db"], ("INSERT OR REPLACE INTO settings VALUES('client_working_period','2026-12')",))
assert A["bump_backup_lineage"](A["db"]) == v0, "فتح البرنامج وحده ليس عملاً جديداً"
print("✔ لقطةٌ واحدة إلى فلاشةٍ وقرصٍ معاً، بوصفها ومسوداتها وتفضيلات العرض — بلا أي رمزٍ أو مفتاح")

# ═══ ٢) جهازٌ جديد ═══
found = B["usb_scan_backups"](CID, roots=[usb])
best, split = B["best_backup"](found)
rel, risky, done, text = restore(B, best[0])
assert done[0] and rel == "fresh" and not risky and not split and "لا شيء يُفقد" in text
assert rows(B) == rows(A) and B["prefs"]["theme"] == "Dark" and B["prefs"]["scale_port"] == "COM3"
assert "live_login_pin" not in B["prefs"] and json.load(io.open(B["db"] + ".drafts.json")) == {"sales": {"rows": [1]}}
assert [t["path"] for t in B["usb_load_targets"]()] == [f1], "الفلاشة صارت مكان نسخ الجهاز الجديد"
with contextlib.closing(sqlite3.connect(B["db"])) as c:
    assert not c.execute("SELECT 1 FROM sqlite_master WHERE name='_backup_info'").fetchone(), "وصف النسخة لا يبقى في البيانات"
print("✔ جهازٌ جديد: كل الحركات والمسودات والتفضيلات، والفلاشة تصير مكان نسخه")

# ═══ ٣) عملٌ هناك ثم الرجوع إلى الجهاز الأول ═══
add(B, 6, "خالد", 9)
add(B, 2, "أحمد", 77)
run(B["db"], ("DELETE FROM invoices WHERE invoice_id=1",), ("INSERT INTO names(name) VALUES('خالد')",))
os.remove(B["db"] + ".drafts.json")
backup(B, f1)
backup(A, f1)                                  # الأول ينسخ وحده لحظة وصل الفلاشة، قبل أن يستعيد
assert sum(n.endswith(".db") for n in os.listdir(f1)) == 2, "ملفٌّ لكل جهاز: نسخة الثاني لم تُطمس"
best, split = A["best_backup"](A["usb_scan_backups"](CID, roots=[usb]))
assert best[1]["device"] == "DESKTOP-B" and not split, "المقترحة ما أكمله الجهاز الآخر، ولو كانت نسخة هذا الجهاز أحدث وقتاً"
rel, risky, done, text = restore(A, best[0])
assert done[0] and rel == "newer" and not risky and "تكملةٌ لعمل هذا الجهاز" in text
assert rows(A) == rows(B) and (2, "أحمد", 77.0) in rows(A) and all(r[0] != 1 for r in rows(A))
assert not os.path.exists(A["db"] + ".drafts.json"), "مسودةٌ رُحّلت هناك لا تعود هنا"
with contextlib.closing(sqlite3.connect(done[2])) as c:
    assert c.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 5, "نسخة الأمان: وضع الجهاز قبل الاستعادة"
add(A, 7, "سعيد", 3)
backup(A, f1)
best, split = B["best_backup"](B["usb_scan_backups"](CID, roots=[usb]))
assert best[1]["device"] == "جهاز المصنع" and not split and restore(B, best[0])[0] == "newer" and rows(A) == rows(B)
print("✔ الرجوع: الإضافة والتعديل والحذف والأسماء كلها كما في الجهاز الآخر — ومرةً ثانية في الاتجاه المعاكس")

# ═══ ٤) الجهازان اشتغلا كلٌّ وحده، أو نسخةٌ أقدم: تحذيرٌ يسمّي ما يُفقد ═══
add(A, 8, "عمل أ وحده", 1)
add(B, 8, "عمل ب وحده", 2)
backup(A, f1)
backup(B, f1)
found = A["usb_scan_backups"](CID, roots=[usb])
assert A["best_backup"](found)[1], "لا يُدّعى أن إحداهما تكملةٌ للأخرى"
other = next(p for p, m in found if m["device"] == "DESKTOP-B")
rel, risky, done, text = restore(A, other)
assert rel == "diverged" and risky and "عمل أ وحده" in text and "لا يُدمج" in text and done[0]
old = next(p for p, m in A["usb_scan_backups"](CID, roots=[disk]))
rel, risky, done, text = restore(A, old)
assert rel == "older" and risky and len(rows(A)) == 5
add(A, 9, "بعد الرجوع", 4)
backup(A, f1)
assert A["best_backup"](A["usb_scan_backups"](CID, roots=[usb]))[1], "عملٌ فوق نسخةٍ قديمة لا يُحسب تكملةً لما تُرك"
st = A["stage_backup"](other, os.path.join(A["root"], "Restore"))
text, risky = A["restore_question"](st, A["compare_with_backup"](A["db"], st["path"]), "c2", "مصنع آخر")
assert risky and "لحسابٍ آخر" in text
print("✔ عملٌ مختلف على الجهازين، أو نسخةٌ أقدم، أو لحسابٍ آخر: تحذيرٌ يسمّي ما يُفقد، والجواب الافتراضي «لا»")

# ═══ ٥) نسخ 2.14 وما قبلها (بلا نسب): سجل التغييرات يحكم ═══
C, D = device("قديم"), device("آخر")
init(C["db"])
add(C, 1, "أ", 1)
legacy = os.path.join(tempfile.mkdtemp(), "قديمة #1.db")
shutil.copy(C["db"], legacy) if not os.path.exists(C["db"] + "-wal") else None
assert restore(D, legacy)[0] == "fresh"
add(D, 2, "ب", 2)
run(D["db"], ("PRAGMA wal_checkpoint(TRUNCATE)",))
shutil.copy(D["db"], legacy)
assert restore(C, legacy)[0] == "newer" and rows(C) == rows(D)
print("✔ نسخةٌ من إصدارٍ أقدم: تُستعاد، وتُعرف صلتها من سجل التغييرات")

# ═══ ٦) التالف وغير الصالح يُرفض ولا يتغيّر شيء ═══
bad = tempfile.mkdtemp()
data = bytearray(open(other, "rb").read())
cases = {"تالفة": bytes(data[:5000]) + os.urandom(4000) + bytes(data[9000:]), "نص": b"hello" * 1000, "فارغة": b"", "مقطوعة": bytes(data[:len(data) // 2])}
before = rows(A)
for name, blob in cases.items():
    p = os.path.join(bad, name + ".db")
    open(p, "wb").write(blob)
    try:
        restore(A, p)
        raise SystemExit("✘ قُبلت " + name)
    except ValueError as e:
        assert "النسخة" in str(e) or "نسخة" in str(e), e
k = data.find("عمل ب وحده".encode())
data[k] ^= 1                                   # حرفٌ واحد انقلب على الفلاشة: القاعدة «سليمة» لكن بصمة الملف تكشفه
twin = os.path.join(bad, "حرف.db")
open(twin, "wb").write(data)
shutil.copy(other[:-3] + ".json", twin[:-3] + ".json")
try:
    restore(A, twin)
    raise SystemExit("✘ قُبل ملفٌ تغيّر على الفلاشة")
except ValueError as e:
    assert "تلفٌ في الفلاشة" in str(e)
assert rows(A) == before
solo = tempfile.mkdtemp()
shutil.copy(other, os.path.join(solo, "نسخة 1.db"))
found = A["usb_scan_backups"](None, roots=[], extra=[solo])
assert found and found[0][1]["device"] == "DESKTOP-B", "ملف النسخة وحده يكفي: وصفه بداخله"
print("✔ التالفة والمقطوعة وغير النسخة والمتغيّرة بحرفٍ واحد: تُرفض ولا يتغيّر شيء؛ وملف النسخة وحده يكفي")

# ═══ ٧) فشلٌ في منتصف الاستعادة ← الوضع السابق يعود؛ والقاعدة التالفة تُستعاد فوقها؛ والقرص الممتلئ ═══
st = A["stage_backup"](other, os.path.join(A["root"], "Restore"))
real = A["_copy_database"]
calls = []


def broken(a, b):
    calls.append(b)
    real(a, b)
    if b == A["db"] and len([x for x in calls if x == b]) == 1:
        run(b, ("DELETE FROM invoices WHERE invoice_id=2",))        # كُتبت ناقصة


A["_copy_database"] = broken
ok_, msg, _s = A["restore_staged_backup"](st, A["db"], os.path.join(A["root"], "Backups"))
A["_copy_database"] = real
assert not ok_ and "بقيت بياناتك الحالية" in msg and rows(A) == before, "ما كُتب لا يطابق النسخة: يعود الوضع السابق"
with open(A["db"], "r+b") as f:
    f.write(b"garbage" * 400)
assert restore(A, other)[2][0] and rows(A) == rows(B)
usage = shutil.disk_usage
shutil.disk_usage = lambda p: type("U", (), {"free": 10})()
snap, meta = B["make_backup_snapshot"](B["db"], CID, "x")
ok_, msg = B["usb_deliver"](snap, meta, f1)
shutil.disk_usage = usage
B["_remove_db_files"](snap)
assert not ok_ and "ممتلئ" in msg
label = "مصنع_#1_الأمل"
tag = A["backup_device_tag"]()
for i in range(1, 36):
    for ext in (".db", ".json"):
        open(os.path.join(f1, f"{label}_2026-{1 + i // 29:02d}-{1 + i % 28:02d}_{tag}{ext}"), "w").close()
theirs = {n for n in os.listdir(f1) if B["backup_device_tag"]() in n}
backup(A, f1)
mine = [n for n in os.listdir(f1) if n.endswith(f"_{tag}.db")]
assert len(mine) == 30 and theirs <= set(os.listdir(f1)), "آخر 30 يوماً لهذا الجهاز، ونسخ غيره لا تُمسّ"
left = [n for d in (os.path.dirname(A["db"]), os.path.dirname(B["db"]), f1, os.path.join(A["root"], "Restore")) for n in os.listdir(d)
        if ".usb-" in n or n.endswith((".partial", ".tmp"))]
assert not left, left
print("✔ فشلٌ في المنتصف يعيد الوضع السابق؛ وقاعدةٌ تالفة تُستعاد فوقها؛ والقرص الممتلئ يُقال؛ وآخر 30 يوماً لكل جهاز")

# ═══ ٨) البرنامج والواجهة ═══
tick, rnd = member("usb_tick"), member("usb_sync_round")
assert "threading.Thread(target=work" in tick and "self.after(self.USB_TICK_MS, self.usb_tick)" in tick
assert rnd.index("bump_backup_lineage") < rnd.index("make_backup_snapshot") and "self.usb_newer_backup(" in rnd
fin = member("finish_restore")
assert fin.index("self._restoring = True") < fin.index("self.stop_live_view(user=False)") < fin.index("restore_staged_backup(")
for name in ("drafts_enabled", "set_setting", "start_live_view", "usb_backup_now_blocking"):
    assert '"_restoring"' in member(name), f"{name}: لا يكتب من الذاكرة فوق النسخة المستعادة"
assert "restore_question(" in member("start_restore") and "messagebox.NO if risky" in member("start_restore")
login = member("try_login", "LoginWindow")
assert login.index("denial = ") < login.index("self._apply_pending_restore(") < login.index("self._begin_outro("), "بعد كلمة المرور وقبل الفتح"
assert '("restore", 40)' in member("_build_login_form", "LoginWindow") and "if not IS_ADMIN_BUILD" in member("_build_login_form", "LoginWindow")
pend = member("_apply_pending_restore", "LoginWindow")
assert pend.index("acquire_db_lock(") < pend.index("restore_staged_backup(")
bar = member("build_gold_price_bar")
for part in ("brand_display_name", "lbl_bar_date", "lbl_bar_link", "self.lbl_access = ", "self.flow_wrap(self.gold_bar, self._bar_blocks"):
    assert part in bar, part
assert "self.bar_changed()" in member("_on_gold_price") and "self.bar_changed()" in member("set_bar_pill"), "نصٌّ تغيّر ← يُعاد الرصف"
print("✔ البرنامج: من شاشة الدخول ومن داخله بالخطوات نفسها، ولا كتابة فوق المستعاد، والشريط السفلي خاناتٌ تُرصف عند كل تغيير")

# ═══ ٩) الرابط بلا لوحة تحكم، والتحديث بلا «ما الجديد» ═══
for gone in ("لوحة التحكم", "live_view_control", "live_do_control", "live_locks_html", "live_do_locks", "def live_backup", "remote_flag",
             "ما الجديد", "jup_notes_since"):
    # النصوص وحدها: التعليقات تذكر أنها حُذفت
    text = "\n".join(str(n.value) for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                     and not n.value.startswith("هل التعديل مقفول")) if gone == "لوحة التحكم" else src
    assert gone not in text, gone
assert "live_clear_pins" in member("open_live_view_dialog"), "رمزٌ ضُبط من قبل يُلغى من الجهاز"
pack = io.open("make_update_package.py", encoding="utf-8").read()
assert '"notes": {},' in pack
print("✔ الرابط بلا «لوحة التحكم» (ولا قفلٌ قديمٌ منها يبقى)، والتحديث بلا «ما الجديد»")
for d in (A, B, C, D):
    shutil.rmtree(d["root"], ignore_errors=True)
for d in (usb, disk, bad, solo):
    shutil.rmtree(d, ignore_errors=True)
print("\n✅ 2.15: النسخ إلى أكثر من مكان، والاستعادة على أي جهازٍ ذهاباً وإياباً، سليمان")
