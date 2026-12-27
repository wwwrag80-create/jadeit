# -*- coding: utf-8 -*-
"""(2.17.3) «كل ما أرجع للفترة الماضية ألاقي صفاً محذوفاً»: الصف كان مسجّلاً في فترةٍ أخرى أو مخفياً مع اسم عامله.
  ١) الفترة التي دخلها المستخدم تبقى فترة ما يسجّله ولو بتاريخ اليوم؛ وتاريخٌ قبل المعروضة يُسأل عنه مرةً لكل زيارة.
  ٢) تعديل التاريخ إلى شهرٍ سابق يسأل، وغيره لا.
  ٣) اسمٌ حُذف وله حركات: يغيب عن القوائم الجديدة ويبقى في شهوره.
  ٤) «صفوف ناقصة»: ما تاريخه في الشهر وهو في فترةٍ بعده، وما لعاملٍ ليس اسمه في أي قسم — لا ما سجّله المستخدم في فترةٍ دخلها.
(والبرنامج الحقيقي بنوافذه: e2e/all_ops past وpastfix)"""
import ast, contextlib, datetime, io, json, sys, textwrap, types

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    x = next(x for x in cls.body if (isinstance(x, ast.FunctionDef) and x.name == name)
             or (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == name))
    deco = "".join("@" + ast.get_source_segment(src, d) + "\n" for d in getattr(x, "decorator_list", []))
    return textwrap.dedent(deco + ast.get_source_segment(src, x))


import sqlite3
ns = {"datetime": datetime, "json": json, "sqlite3": sqlite3, "contextlib": contextlib,
      "tk": types.SimpleNamespace(TclError=RuntimeError), "log_cloud_error": lambda *_a: None}
for n in tree.body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("MEMO_STATUS", "EXCLUDED_STATUS"):
        exec(ast.get_source_segment(src, n), ns)
NAMES = ("ENTRY_DATE_FIELDS", "entry_date_month", "entry_period", "run_in_period", "period_of_edited_date", "_DATE_DIGITS",
         "RETIRED_WORKERS_KEY", "retired_workers", "_store_retired", "worker_names", "retire_worker", "unretire_worker",
         "MISSING_HIDDEN_KEY", "missing_rows")
exec("class App:\n" + textwrap.indent("\n".join(member(n) for n in NAMES), "    "), ns)


class Box:
    def __init__(self, v):
        self.v = v

    def get(self):
        return self.v


NOW = datetime.datetime.now()
THIS = NOW.strftime("%Y-%m")
first = NOW.replace(day=1)
PAST = (first - datetime.timedelta(days=1)).strftime("%Y-%m")
OLD = ((first - datetime.timedelta(days=1)).replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")


class Prog(ns["App"]):
    WORKER_MOVE_CATS = ("المصنعين", "المركبين")
    SALE_TYPES, JOURNAL_TYPES = ("بيع",), ("قيد",)
    STAGE_WORKER_TYPES = ("صرف كسر", "قبض مصنع")

    def __init__(self):
        self.invoices, self.settings, self.asked, self.confirmed = {}, {}, [], []
        self.categories = {"المصنعين": ["ع1", "ع2"], "المركبين": ["ر1"]}
        self.current_display_month, self.answer, self.ok = THIS, None, True

    def get_setting(self, k, d=None):
        return self.settings.get(k, d)

    def set_setting(self, k, v):
        self.settings[k] = v

    def inv_period(self, inv):
        return inv["period"]

    def period_invoices(self, m):
        return [i for i in self.invoices.values() if i["period"] == m]

    def push_undo(self, _t):
        return {}

    def ask_period_choice(self, month, shown, parent=None):
        self.asked.append((month, shown))
        return self.answer

    def confirm_past_period_entry(self):
        self.confirmed.append(self.current_display_month)
        return self.ok

    def movement_section(self, inv, _m=None):
        return ("المصنعين", "المصنعين")
    get_display_label = staticmethod(lambda c: c)
    _stage_type_map = mark_backup_dirty = update_period_selector = recalculate_all = lambda self: {}
    bin_rows = lambda self: []
    toast = lambda self, *_a: None

    def put(self, name, kind, date, period, row="1", status="ACTIVE"):
        n = len(self.invoices) + 1
        self.invoices[n] = {"رقم الفاتورة": n, "الاسم": name, "النوع": kind, "التاريخ": date, "period": period,
                            "row_number": row, "set_number": "", "الوزن": 10.0, "settled_status": status, "البيان": ""}
        return n


# ═══ ١) الفترة التي دخلها المستخدم ═══
p = Prog()
p.op_date = Box(f"{THIS}-05")
p.current_display_month = PAST
assert p.entry_period("submit_unified_op") == PAST and p.asked == [], "رجع إلى 11 وسجّل بتاريخ 12 ← في 11 بلا سؤالٍ جديد"
assert p.confirmed == [PAST]
p.ok = False
assert p.entry_period("submit_unified_op") is None
p = Prog()
p.op_date = Box(f"{THIS}-05")
assert p.entry_period("submit_unified_op") == THIS and p.asked == []
for text in ("", "كلام", None):
    p.op_date = Box(text)
    assert p.entry_period("submit_unified_op") == THIS and p.asked == [], text
p.op_date = Box(f"{PAST.replace('-', '/')}/20".translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")))
assert p.entry_period("submit_unified_op") is None and p.asked == [(PAST, THIS)], "إلغاء السؤال يلغي التسجيل"
p.answer = PAST
assert p.entry_period("submit_unified_op") == PAST and len(p.asked) == 2
assert p.entry_period("submit_unified_op") == PAST and len(p.asked) == 2, "مرةً واحدة لكل زيارة"
stamped = []
p.run_in_period(PAST, lambda: stamped.append(p.current_display_month))
assert stamped == [PAST] and p.current_display_month == THIS
try:
    p.run_in_period(PAST, lambda: 1 / 0)
except ZeroDivisionError:
    pass
assert p.current_display_month == THIS, "خطأٌ أثناء التسجيل لا يترك البرنامج في فترةٍ أخرى"
p.dynamic_stage_widgets = {"قسم": {"date": Box(f"{OLD}-02")}}
p.answer = THIS
assert p.entry_period("submit_generic_stage_op", ("قسم",)) == THIS and p.asked[-1] == (OLD, THIS)
print("✔ التسجيل: الفترة التي دخلها المستخدم تبقى ولو بتاريخ اليوم؛ وتاريخٌ قبل المعروضة يُسأل عنه مرةً لكل زيارة")

# كل شاشةٍ تضيف حركاتٍ بتاريخ: خانة تاريخها موجودة في البرنامج فعلاً
fields = ns["App"].ENTRY_DATE_FIELDS
ns2 = {}
exec("class A:\n" + textwrap.indent(member("PERIOD_ADD_ACTIONS") + "\n" + member("PERIOD_GUARDED_ACTIONS"), "    "), ns2)
assert set(fields) <= set(ns2["A"].PERIOD_ADD_ACTIONS) <= set(ns2["A"].PERIOD_GUARDED_ACTIONS)
assert set(ns2["A"].PERIOD_ADD_ACTIONS) - set(fields) == {"submit_generic_stage_op", "set_opening_balance", "sb_post"}
for f in set(fields.values()):
    assert f"self.{f} = " in src or f"self.{f}, " in src, f

# ═══ ٢) تعديل التاريخ ═══
p = Prog()
p.answer = PAST
assert p.period_of_edited_date(f"{THIS}-03", f"{THIS}-09", THIS) == THIS and not p.asked
assert p.period_of_edited_date(f"{PAST}-03", f"{THIS}-09", PAST) == PAST and not p.asked, "إلى شهرٍ بعد فترته: يبقى فيها"
assert p.period_of_edited_date(f"{THIS}-03", f"{PAST}-09", THIS) == PAST and p.asked == [(PAST, THIS)]
p.answer = None
assert p.period_of_edited_date(f"{THIS}-03", f"{PAST}-09", THIS) is None
for name in ("open_row_full_edit_dialog", "open_stage_op_edit_dialog", "open_recovery_op_edit_dialog"):
    assert "self.period_of_edited_date(" in member(name), name
print("✔ تعديل التاريخ: إلى شهرٍ قبل فترة الصف يُسأل عنه، وغيره بلا سؤال")

# ═══ ٣) اسم العامل المحذوف ═══
p = Prog()
p.put("ع1", "صرف كسر", f"{PAST}-10", PAST)
p.retire_worker("ع1", "المصنعين")
assert p.worker_names("المصنعين") == ["ع2"] and p.worker_names("المصنعين", PAST) == ["ع1", "ع2"]
assert p.worker_names("المصنعين", OLD) == ["ع2"] and "ع1" in p.categories["المصنعين"], "الاسم باقٍ في القسم: خياسه في شهوره"
p.current_display_month = PAST
assert [g["kind"] for g in p.missing_rows()] == []
assert p.unretire_worker("ع1", "المصنعين") and not p.unretire_worker("ع1", "المصنعين")
assert p.worker_names("المصنعين", OLD) == ["ع1", "ع2"]
p.settings[p.RETIRED_WORKERS_KEY] = "تالف"
assert p.retired_workers() == {} and p.worker_names("المصنعين") == ["ع1", "ع2"]
assert "return self.retire_worker(worker_name, category)" in member("delete_worker_from_db")
print("✔ حذف الاسم: يغيب عن القوائم الجديدة، وصفوفه باقية في شهورها، وإضافته من جديد تعيده")

# ═══ ٤) «صفوف ناقصة» ═══
p = Prog()
p.current_display_month = PAST
p.put("ع1", "صرف كسر", f"{PAST}-10", PAST)                 # في مكانه
p.put("ع1", "قبض مصنع", f"{THIS}-02", PAST, "2")           # سجّله في 11 بتاريخ 12: في مكانه
a = p.put("ع1", "صرف كسر", f"{PAST}-25", THIS, "7")        # بتاريخ 11 وحُفظ في 12
b = p.put("ع1", "قبض مصنع", f"{PAST}-25", THIS, "7")
p.put("قديم", "صرف كسر", f"{PAST}-11", PAST, "3")          # عاملٌ ليس في أي قسم
got = {g["kind"]: g for g in p.missing_rows()}
assert set(got) == {"elsewhere", "name"} and got["elsewhere"]["ids"] == [a, b] and got["elsewhere"]["row"] == "7", got
assert got["name"]["name"] == "قديم"
assert p.missing_rows(THIS) == [], "الشهر الحالي بلا زر"
p.current_display_month = OLD
assert p.missing_rows() == []
p.current_display_month = PAST
p.settings[p.MISSING_HIDDEN_KEY] = json.dumps([got["name"]["sig"]])
assert [g["kind"] for g in p.missing_rows()] == ["elsewhere"], "ما أخفاه المستخدم لا يعود"
assert "self.update_missing_button()" in member("recalculate_all")
print("✔ «صفوف ناقصة»: ما حُفظ في فترةٍ بعد شهره، وما غاب باسم عامله — لا ما سجّله المستخدم في فترةٍ دخلها")

# ═══ ٥) لا استبدال لصفٍّ لا تعرفه الشاشة ═══
save = member("save_invoice_to_db")
assert "foreign = seen is not None and inv_id not in seen" in save and "or foreign) and existing_row" in save
assert "self._db_ids = set(self.invoices)" in member("load_data_from_db")
print("✔ الحفظ: رقمٌ في القاعدة لم تقرأه الذاكرة لا يُكتب فوقه من أي نافذة")

print("\n✅ الصف يبقى في فترته: يُسأل عن المختلف، ولا يُخفى مع اسم، وما غاب يُعرض ويعود")
