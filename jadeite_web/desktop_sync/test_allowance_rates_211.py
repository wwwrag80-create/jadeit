# -*- coding: utf-8 -*-
"""2.11 نسبة المسموح (الخياس) ٨ و٤ بالألف قابلةٌ للتغيير: تُطبَّق من الفترة المعروضة وما بعدها، والفترات السابقة تبقى
بنسبتها (لا يتغيّر رقمٌ قديم)، ولا تمسّ فترةً مقفلة، وتُحفظ في قاعدة المصنع حتى تُغيَّر، وتظهر في عناوين الأعمدة."""
import ast, io, json, re, sqlite3, sys, textwrap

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


ns = {"json": json, "re": re, "sqlite3": sqlite3, "ALLOWANCE_8": 0.008, "ALLOWANCE_4": 0.004, "RAJI_PURITY": 750.0,
      "datetime": __import__("datetime")}
for n in tree.body:
    if isinstance(n, ast.FunctionDef) and n.name == "raji_ayar":
        exec(ast.get_source_segment(src, n), ns)
LOG = []
ns["LOG"] = LOG
exec("class A:\n" + textwrap.indent("\n".join(member(m) for m in (
    "ALLOWANCE_RATES_SETTING", "ALLOWANCE_WORKER_SETTING", "ALLOWANCE_UNIT_SETTING", "ALLOWANCE_MAX",
    "allowance_rate_history", "allowance_worker_history", "allowance_worker_entry", "allowance_rates",
    "allowance_rates_sig", "allowance_unit", "set_allowance_unit", "per_mille_text", "rate_number", "rate_text",
    "allowance_label", "parse_per_mille", "parse_rate", "set_allowance_rates", "calculate_single_ledger", "worker_rows_raji",
    "inv_period", "inv_in_period", "invoices_by_name", "invoices_by_name_period")), "    ") + '''
    def __init__(self):
        self.settings, self.locked, self.view_only = {}, set(), False
        self.current_display_month, self.db_path = "2026-12", ":memory:"
        self.categories = {"المصنعين": ["أحمد"], "المركبين": ["سالم"]}
        self.invoices = {}
    def get_setting(self, k, d=None):
        return self.settings.get(k, d)
    def set_setting(self, k, v):
        self.settings[k] = v
    def locked_periods(self):
        return self.locked
    def _log_change(self, cursor, action, inv=None, period=None, detail=""):
        LOG.append((action, period, detail))
''', ns)
A = ns["A"]
pm = A.parse_per_mille

# ═══ ١) كتابة النسبة ═══
for text, want in (("8", 0.008), ("٨", 0.008), ("7.5", 0.0075), ("٧٫٥", 0.0075), (".008", 0.008), ("0.008", 0.008),
                   ("8‰", 0.008), (" 4 ", 0.004), ("0", 0.0), ("100", 0.1)):
    assert pm(text) == want, (text, pm(text), want)
assert pm("0.5") == 0.0005, "0.5 بالألف"
for text in ("-1", "abc", "", "150"):
    assert pm(text) is None, text
assert A.per_mille_text(0.008) == "8" and A.per_mille_text(0.0075) == "7.5" and A.per_mille_text(0.004) == "4"
print("✔ النسبة تُكتب بالألف (8 أو ٨ أو 7.5) أو كسراً (0.008)، وما فوق 100 بالألف أو السالب يُرفض")

# ═══ ٢) لكل فترةٍ نسبتها ═══
a = A()
assert a.allowance_rates("2026-12") == (0.008, 0.004) and a.allowance_label(8) == "مسموح 8‰", "الافتراضي"
ok, msg = a.set_allowance_rates("2026-11", 0.01, 0.005)
assert ok and a.allowance_rates("2026-10") == (0.008, 0.004), "ما قبلها بنسبتها"
assert a.allowance_rates("2026-11") == (0.01, 0.005) == a.allowance_rates("2027-03"), "منها وما بعدها"
assert a.allowance_label(8, "2026-12") == "مسموح 10‰" and a.allowance_label(4, "2026-12") == "مسموح 5‰"
assert LOG[-1][0] == "نسبة الخياس" and LOG[-1][1] == "2026-11" and "من 8‰ إلى 10‰" in LOG[-1][2], "في سجل التغييرات"
ok, _m = a.set_allowance_rates("2027-01", 0.009, 0.004)
assert ok and a.allowance_rates("2026-12") == (0.01, 0.005) and a.allowance_rates("2027-02") == (0.009, 0.004)
assert json.loads(a.settings["allowance_rates_v1"]) == [{"from": "2026-11", "r8": 0.01, "r4": 0.005},
                                                         {"from": "2027-01", "r8": 0.009, "r4": 0.004}], "محفوظة حتى تتغيّر"
ok, _m = a.set_allowance_rates("2026-12", 0.007, 0.003)
assert ok and [h["from"] for h in a.allowance_rate_history()] == ["2026-11", "2026-12"], "التغيير من فترةٍ يحلّ محلّ ما بعدها"
assert a.allowance_rates("2027-05") == (0.007, 0.003) and a.allowance_rates("2026-11") == (0.01, 0.005)
b = A()
b.settings = dict(a.settings)
assert b.allowance_rates("2026-12") == (0.007, 0.003), "تُقرأ من القاعدة بعد إعادة التشغيل"
b.settings["allowance_rates_v1"] = "not json"
b._allow_hist = None
assert b.allowance_rates("2026-12") == (0.008, 0.004), "إعدادٌ تالف ← الافتراضي، لا عطل"
b.settings["allowance_rates_v1"] = json.dumps([{"from": "2026-01", "r8": 5, "r4": 0.004}, {"from": "bad", "r8": 0.01, "r4": 0.01}])
b._allow_hist = None
assert b.allowance_rates("2026-12") == (0.008, 0.004), "قيمٌ خارج الحدّ لا تُقرأ"
print("✔ لكل فترةٍ نسبتها: التغيير من الفترة المعروضة وما بعدها، وما قبلها كما كان، ومحفوظة في قاعدة المصنع وفي سجل التغييرات")

# ═══ ٣) المقفل والعرض والحدود ═══
a.locked = {"2027-02"}
ok, msg = a.set_allowance_rates("2027-01", 0.02, 0.01)
assert not ok and "2027-02" in msg and "مقفلة" in msg and a.allowance_rates("2027-01") == (0.007, 0.003), "فترةٌ مقفلة بعدها"
ok, _m = a.set_allowance_rates("2027-03", 0.02, 0.01)
assert ok and a.allowance_rates("2027-02") == (0.007, 0.003), "من بعد المقفلة: يجوز ولا يمسّها"
a.locked = set()
a.view_only = True
assert not a.set_allowance_rates("2027-04", 0.02, 0.01)[0], "مرآة المدير للعرض"
a.view_only = False
assert not a.set_allowance_rates("2027-04", 0.2, 0.01)[0] and not a.set_allowance_rates("2027-04", -0.1, 0.01)[0]
assert not a.set_allowance_rates("2027", 0.01, 0.01)[0]
print("✔ لا تُغيَّر نسبةٌ تمسّ فترةً مقفلة، ولا من مرآة المدير، ولا خارج 0–100 بالألف")

# ═══ ٤) الحساب نفسه بنسبة فترته ═══
c = A()


def inv(i, name, typ, w, period):
    c.invoices[i] = {"رقم الفاتورة": i, "التاريخ": f"{period}-05 09:00:00", "الاسم": name, "النوع": typ, "الوزن": w,
                     "settled_status": "ACTIVE", "row_number": "1", "البيان": "", "period": period}


inv(1, "أحمد", "صرف ذهب", 2100.0, "2026-11"); inv(2, "أحمد", "المفنش ٨ بالالف", 1000.0, "2026-11")
inv(3, "أحمد", "المفنش ٤ بالالف", 1000.0, "2026-11"); inv(4, "أحمد", "صرف ذهب", 2100.0, "2026-12")
inv(5, "أحمد", "المفنش ٨ بالالف", 1000.0, "2026-12"); inv(6, "أحمد", "المفنش ٤ بالالف", 1000.0, "2026-12")
inv(7, "سالم", "صرف ذهب", 600.0, "2026-12"); inv(8, "سالم", "قبض ذهب", 500.0, "2026-12")
c.inv_period = lambda x: x["period"]
nov0, dec0 = c.calculate_single_ledger("أحمد", "المصنعين", "2026-11"), c.calculate_single_ledger("أحمد", "المصنعين", "2026-12")
assert (nov0["مسموح 8"], nov0["مسموح 4"]) == (8.0, 4.0) == (dec0["مسموح 8"], dec0["مسموح 4"])
ok, _m = c.set_allowance_rates("2026-12", 0.0075, 0.005)
nov, dec = c.calculate_single_ledger("أحمد", "المصنعين", "2026-11"), c.calculate_single_ledger("أحمد", "المصنعين", "2026-12")
assert nov == nov0, "نوفمبر لم يتغيّر رقمٌ فيه"
assert (dec["مسموح 8"], dec["مسموح 4"]) == (7.5, 5.0) and dec["ذهب/صافي"] == round(dec["ذهب/باقي"] - 12.5, 2)
assert dec["الخياس"] == round(dec0["الخياس"] - (dec0["مسموح 8"] + dec0["مسموح 4"]) + 12.5, 2), "والخياس بالنسبة الجديدة"
sal = c.calculate_single_ledger("سالم", "المركبين", "2026-12")
assert sal["مسموح 8"] == round(500 * 0.0075, 2), "قبض المركبين بنسبة ٨ الجديدة"
print("✔ الحساب: نوفمبر كما كان حرفياً، وديسمبر بالنسبة الجديدة (المسموح وذهب/صافي والخياس، والمركبين على القبض)")

# ═══ ٥) كل مواضع الحساب والواجهة ═══
assert not re.search(r"\* ALLOWANCE_[48]\b", src), "لا نسبة ثابتة في أي حساب"
led = member("refresh_op_ledger_table")
assert "r8, r4 = self.allowance_rates(self.current_display_month, worker_name)" in led and "* r8, 2)" in led and "* r4, 2)" in led
assert 'heading("مسموح/٨", text=self.allowance_label(8, worker=worker_name))' in led
inq = member("refresh_inquiry_table") if any(getattr(m, "name", "") == "refresh_inquiry_table" for m in cls.body) else src
assert 'self.tree.heading(col, text=self.allowance_label(which, cat=self.current_view_cat))' in src
assert '"allow8": round(g["قبض"] * self.allowance_rates(period, name)[0], 2)' in member("assembler_khayas_index"), "خياس المركب في المبيعات"
assert "r8, r4 = self.allowance_rates(m_check, name)" in member("calculate_single_ledger")
assert src.count("command=self.open_allowance_rates,") == 1 and src.count("command=lambda: self.open_allowance_rates(") == 1, \
    "زرٌّ في صناديق الخياس (العامة) وآخر في كشف العامل (يُفتح على العامل)"
assert '"open_allowance_rates",' in member("VIEW_ONLY_ACTIONS")
dlg = member("open_allowance_rates")
assert "self.check_edit_permission()" in dlg and "askyesno" in dlg and "self.set_allowance_rates(period, n8, n4, worker=w, reset=reset)" in dlg
assert "self.recalculate_all()" in dlg and "refresh_op_ledger_table" in dlg and "refresh_inquiry_table" in dlg
assert 'self._allow_hist = None' in member("load_data_from_db"), "قاعدةٌ جديدة (مرآة المدير) تُقرأ نسبها"
fps = member("live_period_fps")
assert "rates = self.allowance_rates_sig(period)" in fps and "if rates:" in fps, \
    "الرابط: صفحات الفترات التي تغيّرت نسبتها تتحدث على الجوال"
assert 'self.__dict__.get("_allow_ver", 0)' in member("live_data_sig")
print("✔ كل مواضع الحساب بنسبة الفترة (الكشف والصناديق وخياس المركب في المبيعات)، والعناوين تحملها، وزرّان، والرابط يتحدث")

# ═══ ٦) (2.13) الوحدة: بالألف أو بالمئة — رقمٌ نسبي بالوحدة المختارة، ويُخزَّن كسراً ═══
pr = A.parse_rate
for text, unit, want in (("8", "permille", 0.008), ("٨", "permille", 0.008), ("7.5‰", "permille", 0.0075),
                         ("0.8", "percent", 0.008), ("٠٫٨", "percent", 0.008), ("1", "percent", 0.01),
                         ("0.75%", "percent", 0.0075), ("10", "percent", 0.1), ("0", "percent", 0.0)):
    assert pr(text, unit) == want, (text, unit, pr(text, unit), want)
for text, unit in (("11", "percent"), ("101", "permille"), ("-1", "percent"), ("x", "permille"), ("", "percent")):
    assert pr(text, unit) is None, (text, unit)
u = A()
assert u.allowance_unit() == "permille" and u.rate_text(0.008) == "8‰" and u.allowance_label(8) == "مسموح 8‰"
u.set_allowance_unit("percent")
assert u.settings["allowance_unit_v1"] == "percent" and u.rate_text(0.008) == "0.8%" and u.allowance_label(4) == "مسموح 0.4%"
assert u.rate_text(0.008, "permille") == "8‰" and A.rate_number(0.0075, "percent") == "0.75"
v = A()
v.settings = dict(u.settings)
assert v.allowance_unit() == "percent", "الوحدة محفوظة في قاعدة المصنع"
v.settings["allowance_unit_v1"] = "bogus"
v._allow_unit = None
assert v.allowance_unit() == "permille"
print("✔ (2.13) الوحدة بالألف ‰ أو بالمئة %: «8» بالألف = «0.8» بالمئة = 0.008 — والعناوين بالوحدة المختارة")

# ═══ ٧) (2.13) لكل عاملٍ نسبتُه — من فترةٍ وما بعدها، والسابق كما هو، ومصدرٌ واحد لكل الشاشات ═══
w = A()
w.categories = {"المصنعين": ["أحمد", "خالد"], "المركبين": ["سالم"]}
LOG.clear()
ok, _m = w.set_allowance_rates("2026-11", 0.01, 0.005, worker="أحمد")
assert ok and w.allowance_rates("2026-11", "أحمد") == (0.01, 0.005) == w.allowance_rates("2027-06", "أحمد")
assert w.allowance_rates("2026-10", "أحمد") == (0.008, 0.004), "ما قبلها بنسبتها"
assert w.allowance_rates("2026-11", "خالد") == (0.008, 0.004) == w.allowance_rates("2026-11"), "غيره على العامة"
assert "allowance_rates_v1" not in w.settings, "العامة لم تُمسّ (ونسخة 2.11 لا تقرأ مفتاح العمال فلا تخلطه بالعامة)"
assert "العامل أحمد" in LOG[-1][2] and "من 8‰ إلى 10‰" in LOG[-1][2]
ok, _m = w.set_allowance_rates("2027-01", 0.007, 0.003)                 # العامة تتغيّر
assert ok and w.allowance_rates("2027-01", "خالد") == (0.007, 0.003), "من على العامة يتبعها"
assert w.allowance_rates("2027-01", "أحمد") == (0.01, 0.005), "صاحب النسبة الخاصة يبقى بها"
ok, _m = w.set_allowance_rates("2027-02", 0.012, 0.006, worker="أحمد")   # الشهر التالي: نسبةٌ أخرى له
assert ok and w.allowance_rates("2027-01", "أحمد") == (0.01, 0.005) and w.allowance_rates("2027-02", "أحمد") == (0.012, 0.006)
ok, _m = w.set_allowance_rates("2027-03", 0, 0, worker="أحمد", reset=True)  # يعود للعامة
assert ok and w.allowance_rates("2027-03", "أحمد") == (0.007, 0.003) and w.allowance_rates("2027-02", "أحمد") == (0.012, 0.006)
assert w.allowance_worker_entry("أحمد", "2027-04") is None and w.allowance_worker_entry("أحمد", "2027-02")["r8"] == 0.012
ok, _m = w.set_allowance_rates("2027-01", 0.02, 0.01, worker="أحمد")     # تغييرٌ من فترةٍ أقدم يحلّ محلّ ما بعدها له
assert ok and [e["from"] for e in w.allowance_worker_history()["أحمد"]] == ["2026-11", "2027-01"]
assert w.allowance_rates("2027-09", "أحمد") == (0.02, 0.01) and w.allowance_rates("2026-12", "أحمد") == (0.01, 0.005)
w.locked = {"2027-05"}
assert not w.set_allowance_rates("2027-04", 0.01, 0.01, worker="خالد")[0], "المقفل يحمي نسب العمال أيضاً"
w.locked = set()
x = A()
x.settings = dict(w.settings)
assert x.allowance_rates("2027-09", "أحمد") == (0.02, 0.01) and x.allowance_rates("2027-09", "خالد") == (0.007, 0.003)
x.settings["allowance_rates_workers_v1"] = json.dumps([{"from": "2026-01", "worker": "خالد", "r8": 9, "r4": 0.004},
                                                       {"from": "2026-01", "worker": "", "r8": 0.01, "r4": 0.01}, "bad"])
x._allow_whist = None
assert x.allowance_rates("2027-09", "خالد") == (0.007, 0.003) and x.allowance_worker_history() == {}, "تالفٌ لا يُقرأ"
# العنوان: الكشف بنسبة العامل، والصناديق بالعامة و«*» إن كان لبعض عمّال القسم نسبةٌ خاصة
assert w.allowance_label(8, "2027-09", worker="أحمد") == "مسموح 20‰"
assert w.allowance_label(8, "2027-09", cat="المصنعين") == "مسموح 7‰*" and w.allowance_label(8, "2027-09", cat="المركبين") == "مسموح 7‰"
assert w.allowance_rates_sig("2026-10") == () and w.allowance_rates_sig("2026-11"), "بصمة الرابط تتغيّر بنسب العمال"
print("✔ (2.13) لكل عاملٍ نسبتُه من فترةٍ وما بعدها، ويغيّرها في الشهر التالي، ويعود للعامة — والسابق لا يتغيّر")

# الحساب نفسه: نسبة العامل في كشفه وفي صناديق الخياس (calculate_single_ledger واحدة) وفي خياس المركب
d = A()
d.categories = {"المصنعين": ["أحمد", "خالد"], "المركبين": ["سالم"]}
d.inv_period = lambda x: x["period"]
for i, (name, typ, wt) in enumerate((("أحمد", "صرف ذهب", 2100.0), ("أحمد", "المفنش ٨ بالالف", 1000.0),
                                     ("أحمد", "المفنش ٤ بالالف", 1000.0), ("خالد", "صرف ذهب", 2100.0),
                                     ("خالد", "المفنش ٨ بالالف", 1000.0), ("خالد", "المفنش ٤ بالالف", 1000.0),
                                     ("سالم", "صرف ذهب", 600.0), ("سالم", "قبض ذهب", 500.0)), start=1):
    d.invoices[i] = {"رقم الفاتورة": i, "التاريخ": "2026-12-05 09:00:00", "الاسم": name, "النوع": typ, "الوزن": wt,
                     "settled_status": "ACTIVE", "row_number": "1", "البيان": "", "period": "2026-12"}
k0 = d.calculate_single_ledger("خالد", "المصنعين", "2026-12")
d.set_allowance_rates("2026-12", 0.01, 0.002, worker="أحمد")
d.set_allowance_rates("2026-12", 0.009, 0.0, worker="سالم")
ah, kh = d.calculate_single_ledger("أحمد", "المصنعين", "2026-12"), d.calculate_single_ledger("خالد", "المصنعين", "2026-12")
assert (ah["مسموح 8"], ah["مسموح 4"]) == (10.0, 2.0) and kh == k0, "أحمد بنسبته وخالد كما كان"
assert d.calculate_single_ledger("سالم", "المركبين", "2026-12")["مسموح 8"] == 4.5
print("✔ (2.13) الحساب: أحمد بنسبته الخاصة، وخالد بالعامة لم يتغيّر رقمٌ له، والمركّب بنسبته على القبض")

print("\n✅ 2.11/2.13: نسبة الخياس تتغيّر بأمان — لكل فترةٍ ولكل عاملٍ نسبتُه، بالألف أو بالمئة")
