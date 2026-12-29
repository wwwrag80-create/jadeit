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
print("\n✅ إصلاحات الفحص الشامل سليمة")
os._exit(0)
