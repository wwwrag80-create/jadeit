# -*- coding: utf-8 -*-
"""2.03:
  • نقل عاملٍ (المصنعين/المركبين) من صناديق الخياس بكل حركاته إلى فترة أخرى: تبقى تواريخها وتتغيّر فترتها، وقيوده اليومية
    تنتقل بطرفيها، وصفٌّ رقمه مستخدمٌ له في الفترة الهدف يأخذ رقماً بعد صفوفه، ورصيده الافتتاحي يبقى — ويُمنع في فترة مقفلة
    أو قسمٍ أُقفل خياسه في إحدى الفترتين، وخطوة تراجعٍ واحدة، وإن تعذّر حفظ حركةٍ عادت كلها.
  • لكل سنةٍ فتراتها: «السنة» ثم «الفترة» أعلى الشاشة، وفي الرابط الفترات مجمّعةً بسنواتها."""
import ast, datetime, io, sys, textwrap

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


class FakeDT(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 1, 10, 0, 0)


fake_datetime = type(sys)("datetime")
fake_datetime.datetime = FakeDT
fake_datetime.timedelta = datetime.timedelta
LOG = []
ns = {"re": __import__("re"), "datetime": fake_datetime, "COUNTED_STATUSES": ("ACTIVE", "SETTLED_INOUT"),
      "MEMO_STATUS": "MEMO", "EXCLUDED_STATUS": "EXCLUDED", "log_cloud_error": lambda *a: LOG.append(a),
      "sqlite3": __import__("sqlite3")}
MEMBERS = ("WORKER_MOVE_CATS", "WORKER_MOVE_STATUSES", "_row_key", "worker_period_moves", "plan_worker_period_move",
           "move_worker_to_period", "worker_move_preview", "MOVABLE_EXCLUDED", "JOURNAL_TYPES", "inv_period",
           "period_years", "year_period_values")
exec("class App:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS) + '''

    def __init__(self):
        self.invoices, self.locked, self.closed, self.fail_on = {}, set(), set(), None
        self.categories = {"المصنعين": ["أحمد", "سالم"], "المركبين": ["خالد"]}
        self.calls, self.undo = [], []

    def period_invoices(self, month):
        return [inv for inv in self.invoices.values() if self.inv_period(inv) == month]

    def is_period_locked(self, m):
        return m in self.locked

    def get_box_closing_entries(self, cat, month=None):
        return [{"ref": "JE-1"}] if (cat, month) in self.closed else []

    def get_display_label(self, cat):
        return cat

    def push_undo(self, label):
        self.undo.append({"label": label, "rows": {}})
        return self.undo[-1]

    def save_invoice_to_db(self, i, data):
        if self.fail_on == i:
            return False
        self.undo[-1]["rows"].setdefault(i, dict(self.invoices[i]))
        self.invoices[i] = data
        return True

    def apply_undo_step(self, step):
        for i, old in step["rows"].items():
            self.invoices[i] = old
        self.calls.append("undo")

    def recalculate_all(self):
        self.calls.append("recalc")

    def update_period_selector(self):
        self.calls.append("selector")
''', ns)
App = ns["App"]
a = App()
n = [0]


def add(name, typ, w, period, row="", date=None, status="ACTIVE", ref=""):
    n[0] += 1
    a.invoices[n[0]] = {"رقم الفاتورة": n[0], "الاسم": name, "النوع": typ, "الوزن": w, "period": period,
                        "التاريخ": date or f"{period}-10 09:00:00", "row_number": row, "settled_status": status,
                        "set_number": ref}
    return n[0]


S, T = "2026-11", "2026-12"
i1 = add("أحمد", "صرف ذهب", 50.0, S, "1", "2026-11-03 09:00:00")
i2 = add("أحمد", "قبض ذهب", 48.0, S, "1", "2026-11-05 09:00:00")
i3 = add("أحمد", "صرف ذهب", 20.0, S, "2")
i4 = add("أحمد", "قبض ذهب", 19.5, S, "3", status="SETTLED_INOUT")
i5 = add("أحمد", "قيد يومي مدين", 1.0, S, ref="JE-7")
i6 = add("حساب الخزينة", "قيد يومي دائن", 1.0, S, ref="JE-7")       # الطرف الآخر من قيده
i7 = add("أحمد", "رصيد افتتاحي", 3.0, S)
i8 = add("أحمد", "صرف ذهب", 9.0, S, "4", status="DELETED")          # في المحذوفات: لا ينتقل
i9 = add("سالم", "صرف ذهب", 30.0, S, "1")                           # عاملٌ آخر: لا ينتقل
i10 = add("أحمد", "صرف ذهب", 10.0, T, "2")                          # صفّه 2 مستخدم في الهدف
i11 = add("أحمد", "قبض ذهب", 9.0, "2026-10", "1")                    # فترة أخرى: لا ينتقل

# ═══ ١) الخطة ═══
plan = a.plan_worker_period_move("المصنعين", "أحمد", S, T)
assert plan["blocked"] == "", plan["blocked"]
assert [inv["رقم الفاتورة"] for inv in plan["moves"]] == [i1, i2, i3, i4, i5, i6], [x["رقم الفاتورة"] for x in plan["moves"]]
assert plan["journal"] == 2 and [inv["رقم الفاتورة"] for inv in plan["kept"]] == [i7]
assert plan["rows"] == {"2": "4"}, "الصف 2 مستخدمٌ له في الهدف ← بعد آخر صفوفه (1، 3 من المنقول، 2 في الهدف) = 4"
assert plan["totals"] == {"صرف ذهب": 70.0, "قبض ذهب": 67.5, "قيد يومي مدين": 1.0}
pv = a.worker_move_preview(plan)
assert pv[0] == "ينتقل (أحمد) من فترة 2026-11 إلى فترة 2026-12:"
assert "• 5 حركة في 3 صف (الصفوف: 1، 2، 3) — تواريخها كما هي" in pv, pv
assert "• وقيوده اليومية كاملةً بطرفيها (2 طرف)" in pv and "• الصف 2 مستخدمٌ له في 2026-12 ← يصير الصف 4" in pv
assert any(x.startswith("• يبقى في 2026-11: 1 حركة رصيدٍ افتتاحي") for x in pv)
print("✔ الخطة: حركات العامل في فترته (لا المحذوفة ولا غيره ولا فترةٌ أخرى)، وقيوده بطرفيها، وصفٌّ مستخدمٌ يأخذ رقماً "
      "بعد صفوفه، ورصيده الافتتاحي يبقى")

# ═══ ٢) المنع ═══
B = lambda *x: a.plan_worker_period_move(*x)["blocked"]
assert B("الآلة/المكائن", "أحمد", S, T) == "النقل إلى فترة أخرى للمصنعين والمركبين"
assert B("المصنعين", "غريب", S, T) == "اختر العامل من الجدول"
assert B("المصنعين", "أحمد", S, S).startswith("(أحمد) في فترة 2026-11 أصلاً")
assert B("المصنعين", "أحمد", S, "2026-13") == "اختر الشهر الذي يُنقل إليه" and B("المصنعين", "أحمد", S, "") != ""
assert B("المركبين", "خالد", S, T) == "لا حركات لـ(خالد) في فترة 2026-11"
a.locked = {T}
assert B("المصنعين", "أحمد", S, T).startswith("🔒 الفترة 2026-12 مقفلة")
a.locked = set()
a.closed = {("المصنعين", S)}
assert "مُقفَل في فترة 2026-11" in B("المصنعين", "أحمد", S, T) and "↩️ تراجع عن الإقفال" in B("المصنعين", "أحمد", S, T)
a.closed = set()
assert a.worker_move_preview(a.plan_worker_period_move("المركبين", "خالد", S, T))[0].startswith("⛔ ")
print("✔ يُمنع: غير المصنعين/المركبين، وعاملٌ غير محدَّد، والفترة نفسها، وشهرٌ غير صحيح، وبلا حركات، والفترة المقفلة، "
      "وقسمٌ أُقفل خياسه في إحدى الفترتين")

# ═══ ٣) النقل ═══
before = {i: dict(v) for i, v in a.invoices.items()}
ok, msg = a.move_worker_to_period("المصنعين", "أحمد", S, T)
assert ok and msg.startswith("✔ نُقل (أحمد) من فترة 2026-11 إلى 2026-12: 6 حركة بتواريخها كما هي") and "الصف 2 صار 4" in msg
for i in (i1, i2, i3, i4, i5, i6):
    assert a.invoices[i]["period"] == T and a.invoices[i]["التاريخ"] == before[i]["التاريخ"], i
assert a.invoices[i3]["row_number"] == "4" and a.invoices[i1]["row_number"] == "1" and a.invoices[i10]["row_number"] == "2"
assert a.invoices[i6]["row_number"] == "" and a.invoices[i4]["settled_status"] == "SETTLED_INOUT", "الحالة كما هي"
for i in (i7, i8, i9, i11):
    assert a.invoices[i] == before[i], i
assert a.undo[-1]["label"] == "نقل (أحمد) من فترة 2026-11 إلى 2026-12" and len(a.undo) == 1, "خطوة تراجع واحدة"
assert a.calls[-2:] == ["selector", "recalc"]
print("✔ النقل: ٦ حركات (ومعها طرف القيد الآخر) إلى 2026-12 بتواريخها وحالاتها، والصف 2 صار 4 — والباقي كما هو، "
      "وخطوة تراجع واحدة ثم إعادة الحساب")

# ═══ ٤) تعذّر حفظ حركة: لا شيء يُنقل ═══
b = App()
a2 = b
for inv in before.values():
    b.invoices[inv["رقم الفاتورة"]] = dict(inv)
b.fail_on = i4
ok, msg = b.move_worker_to_period("المصنعين", "أحمد", S, T)
assert not ok and "لم يُنقل شيء" in msg and b.calls == ["undo", "recalc"]
assert all(b.invoices[i]["period"] == S for i in (i1, i2, i3, i5, i6)), "ما نُقل عاد"
print("✔ إن تعذّر حفظ حركةٍ منها (تعديلٌ مقفول): ما نُقل يعود — لا عاملٌ نصفه في فترة ونصفه في أخرى")

# ═══ ٥) السنوات ═══
months = {"2026-08", "2026-09", "2026-11", "2026-12", "2027-02"}
assert a.period_years(months) == ["2027", "2026"]
assert a.year_period_values("2026", months) == ["2026-12", "2026-11", "2026-10", "2026-09", "2026-08"], \
    "أول سنة: من أول شهرٍ فيه بيانات حتى الشهر الحالي"
assert a.year_period_values("2027", months) == ["2027-02", "2027-01"], "سنةٌ قادمة: حتى آخر شهرٍ أُضيف فيها"
assert a.year_period_values("2025", months | {"2025-03"}) == [f"2025-{m:02d}" for m in range(12, 2, -1)], \
    "سنةٌ سابقة: من أول شهرٍ فيه بيانات حتى ديسمبر"
assert a.year_period_values("2025", {"2024-05", "2025-03"})[-1] == "2025-01" and \
    len(a.year_period_values("2025", {"2024-05", "2025-03"})) == 12, "سنةٌ سابقة ليست الأولى: شهورها كلها"
assert a.year_period_values("2026", {"2026-12"}) == ["2026-12"]
print("✔ لكل سنةٍ فتراتها: السابقة بشهورها، والحالية حتى الشهر الحالي، والقادمة بما أُضيف — وأول سنةٍ من أول بياناتها")

sel = member("update_period_selector")
assert "self.year_period_values(year, months)" in sel and "box.configure(values=self.period_years(months))" in sel
yc = member("on_year_changed")
assert "self.on_period_changed(month)" in yc and "m in recorded" in yc
assert "self.combo_active_year = ctk.CTkOptionMenu(period_frame" in src and "command=self.on_year_changed" in src
assert "if getattr(self, \"current_display_month\", None):" in member("known_periods"), "شهرٌ أُضيف يظهر بسنته"
assert '<select class="yr"' in src and "years.get(year, periods)" in src, "الرابط: السنة ثم فتراتها وحدها (2.15)"
dlg = member("open_move_worker_period_dialog")
assert "self.plan_worker_period_move(cat, name, source, month)" in dlg and "for i in range(12):" in dlg
assert 'state="disabled" if m == source' in dlg and "self.move_worker_to_period(cat, name, source, target)" in dlg
assert "text=\"📅 نقل لفترة\"" in src and "command=self.open_move_worker_period_dialog" in src
print("✔ «السنة» ثم «الفترة» أعلى الشاشة، والرابط بسنواته، و«📅 نقل لفترة» بنافذة السنة وشهورها الاثني عشر")
print("\n✅ 2.03: نقل العامل إلى فترة أخرى، والسنوات بفتراتها سليمة")
