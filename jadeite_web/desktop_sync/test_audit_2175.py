# -*- coding: utf-8 -*-
"""(2.17.5) ما أظهره الفحص الشامل: تاريخ الجهاز الخاطئ، وزر «إضافة اسم» في صندوقٍ بلا أسماء، وقيدٌ يدوي على «حساب الخسائر»، وسرعة فحص السلامة،
ومهلة طلب الرابط، والسجل الذي لا يكبر بلا حد. (التجربة على البرنامج نفسه: e2e/all_ops/clock.py وfuzz.py وgarbage.py وlink_attack_e2e.py)"""
import datetime, importlib.util, io, os, socket, sys, tempfile, time
TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
HERE = os.path.dirname(os.path.abspath(__file__))
home = tempfile.mkdtemp()
for k in ("HOME", "LOCALAPPDATA", "APPDATA", "USERPROFILE"):
    os.environ[k] = home
sys.path.insert(0, HERE)
src = io.open(os.path.join(HERE, TARGET), encoding="utf-8").read()


def member(name):
    i = src.index(f"    def {name}(")
    j = min(x for x in (src.find("\n    def ", i + 5), src.find("\nclass ", i + 5), len(src)) if x > 0)
    return src[i:j]


spec = importlib.util.spec_from_file_location("app", os.path.join(HERE, TARGET))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
D = datetime.date
sane = mod.device_date_plausible
assert sane(D(2026, 12, 29), None) and sane(D(2026, 12, 29), D(2026, 12, 29)) and sane(D(2027, 1, 1), D(2026, 12, 31))
assert sane(D(2026, 12, 28), D(2026, 12, 29)) and sane(D(2027, 2, 20), D(2026, 12, 29)), "فرق توقيتٍ بيوم، وإجازةٌ طويلة: لا سؤال"
assert not sane(D(2020, 1, 1), D(2026, 12, 29)) and not sane(D(2026, 11, 30), D(2026, 12, 29)) and not sane(D(2031, 1, 1), D(2026, 12, 29))
chk = member("check_device_date")
assert "default=messagebox.NO" in chk and chk.index("remember_work_day(force=True)") > chk.index("return False"), "التاريخ الخطأ لا يُحفظ"
assert "self.after(1500, self.check_device_date)" in src and "curr != self.current_display_month and messagebox.askyesno" in member("watch_system_month")
print("✔ تاريخ الجهاز: رجوعه للخلف أو قفزه بعيداً يُسأل عنه عند الفتح، ويبقى البرنامج على شهر العمل، ولا يُحفظ الخطأ")

add = member("add_new_name_dialog")
assert add.index("not in self.categories") < add.index("CTkToplevel(self)")
assert "self.op_ledger_tree = self.op_ledger_name_tree = None" in src, "«👁️ عرض» قبل اختيار عامل"
print("✔ «إضافة اسم» في بوليش 2 والأقسام المضافة: رسالةٌ واضحة لا زرٌّ يفشل بصمت")

ic = member("run_integrity_checks")
assert ic.count('self.__dict__.pop("_account_ledger_rows_all", None)') == 1 and "journal_partner(leg) or {}" in ic
print("✔ فحص السلامة: القيد اليدوي على «حساب الخسائر» ليس مخالفة، وكشف الحساب يُقرأ مرةً واحدة")

srv = mod.LiveViewServer("k" * 24, __import__("collections").deque())
out = srv.http(303, b"", (("Location", "/x\r\nSet-Cookie: a=1"),)).split(b"\r\n\r\n")[0]
assert b"\r\nSet-Cookie" not in out and b"Location: /xSet-Cookie: a=1" in out
srv.READ_SECONDS = 1.0
port = srv.start(0)
s = socket.create_connection(("127.0.0.1", port), 5); s.settimeout(0.2); s.sendall(b"GET / HTTP/1.1\r\nX"); t = time.time(); closed = False
while time.time() - t < 8 and not closed:
    try:
        s.sendall(b"a"); closed = s.recv(10) == b""
    except socket.timeout:
        pass
    except OSError:
        closed = True
srv.stop()
assert closed and time.time() - t < 4, f"طلبٌ بطيء يُقطع بعد مهلته ({time.time() - t:.1f} ث)"
print("✔ الرابط: الطلب كله بمهلة (15 ثانية) لا كل جزءٍ منه، ولا سطر جديد يدخل رأس الرد")

io.open(mod.CLOUD_LOG_FILE, "w", encoding="utf-8").write("x" * 2_100_000)
mod.log_cloud_error("تجربة", "سطر")
assert os.path.getsize(mod.CLOUD_LOG_FILE) < 1000 and os.path.getsize(mod.CLOUD_LOG_FILE + ".1") > 2_000_000
print("✔ سجل الأخطاء لا يكبر بلا حد (2 ميجا ثم يبدأ من جديد والسابق محفوظ)")

req = io.open(os.path.join(HERE, "requirements-desktop.txt"), encoding="utf-8").read()
assert "Pillow>=13.0,<14" in req
print("✔ مكتبة الصور بالإصدار الذي أُغلقت فيه ثغراتها (Pillow 13)")
# (2.17.6) العملية كلها أو لا شيء: الصورة تُكتب مع الحركة نفسها، وتُمسح قبل أي رسالة، وتُستعاد عند الفتح قبل القراءة والنسخ
import json, sqlite3, types
db = os.path.join(home, "guard.db"); G = mod.GoldSystemApp; cols = G.INVOICE_COLUMNS
con = sqlite3.connect(db); con.execute("CREATE TABLE invoices (%s)" % cols.replace("invoice_id", "invoice_id INTEGER PRIMARY KEY")); con.commit()
said = []
w = types.SimpleNamespace(db_path=db, INVOICE_COLUMNS=cols, OPEN_STEP_SQL=G.OPEN_STEP_SQL, _undo_open={"rows": {}}, _bin_reason=lambda *_a: None, after=lambda _ms, fn: fn())
mod.messagebox = types.SimpleNamespace(showwarning=lambda t, m: said.append(m)); mod.IS_ADMIN_BUILD = False
n = len(cols.split(",")); old = tuple([1, "2026-12-01 10:00:00", "أحمد", "صرف ذهب", 5.0] + [""] * (n - 5)); put = f"INSERT OR REPLACE INTO invoices VALUES ({','.join('?' * n)})"
con.execute(put, old); con.commit(); cur = con.cursor()
G._guard_row(w, cur, 1, old); cur.execute(put, (1, old[1], "أحمد", "صرف ذهب", 9.0) + old[5:]); G._guard_row(w, cur, 2, None); cur.execute(put, (2,) + old[1:]); con.commit()
assert w._guard_on and G.recover_unfinished_step(w) == ["أحمد — صرف ذهب 9.00", "أحمد — صرف ذهب 5.00"] and "أُلغيت" in said[0]
assert con.execute("SELECT * FROM invoices").fetchall() == [old] and con.execute("SELECT COUNT(*) FROM open_step").fetchone()[0] == 0
G._guard_row(w, cur, 1, old); cur.execute(put, (1, old[1], "أحمد", "صرف ذهب", 9.0) + old[5:]); con.commit(); G._finish_guard(w)
assert not w._guard_on and G.recover_unfinished_step(w) == [] and con.execute("SELECT weight FROM invoices").fetchone()[0] == 9.0, "عمليةٌ اكتملت لا تُلغى أبداً"
for k in ("BIN_TABLE_SQL", "BIN_CONTEXT_SQL", "BIN_TRIGGER_SQL"): setattr(w, k, getattr(G, k))
w.ensure_recycle_bin = lambda c: G.ensure_recycle_bin(w, c); w._bin_reason = lambda c, r: G._bin_reason(w, c, r); G.ensure_recycle_bin(w, cur)
other = (7, "2026-08-01 10:00:00") + old[2:]; cur.execute(put, other); con.commit(); keep = con.execute("SELECT * FROM invoices ORDER BY 1").fetchall()
G._guard_row(w, cur, 8, None); cur.execute(put, (8, "2026-12-02 10:00:00", "سالم", "قبض ذهب", 4.0) + old[5:]); con.commit(); G.recover_unfinished_step(w)
assert con.execute("SELECT * FROM invoices ORDER BY 1").fetchall() == keep, "الحركات الأخرى وصفوف الشهور كما هي"
assert [r[:2] for r in con.execute("SELECT invoice_id, name, reason FROM deleted_invoices")] == [(8, "سالم")] and "لم تكتمل" in con.execute("SELECT reason FROM deleted_invoices").fetchone()[0]
w._live_txn_active = True; w._guard_on = False; G._guard_row(w, cur, 1, old); assert not w._guard_on, "عملية الرابط ذرّيةٌ أصلاً"
rec = member("recalculate_all"); assert rec.index("_finish_guard()") < rec.index("treasury_ledger(")
i = src.index("        self.recover_unfinished_step()\n"); assert src.rindex("self.init_database()", 0, i) > i - 60 and i < src.index("self.perform_backup()       # أخذ نسخة") < src.index("        self.load_data_from_db()\n        self.sync_working_period()")
assert all('"open_step"' in l for l in src.splitlines() if l.startswith(("DIGEST_SKIP_TABLES =", "BACKUP_SKIP_TABLES =")))
print("✔ العملية كلها أو لا شيء: انقطاعٌ في وسطها يعيد ما قبلها ويُقال لصاحبها، والمكتملة لا تُلغى")
print("\n✅ إصلاحات الفحص الشامل سليمة")
os._exit(0)
