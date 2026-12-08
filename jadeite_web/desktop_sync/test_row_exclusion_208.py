# -*- coding: utf-8 -*-
"""2.08: استبعاد صفٍّ في المصنعين/المركبين — يبقى ظاهراً مظلّلاً في مكانه بسببه، ولا يدخل أي حساب كأنه محذوف
(حالة EXCLUDED خارج كل فلاتر الحساب)، وإعادته تعيده ACTIVE كما كان؛ والبحث: مباع/غير مباع والمصنّع والمركّب."""
import ast, io, json, re, sys, textwrap, types

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    node = next(m for m in cls.body if (isinstance(m, ast.FunctionDef) and m.name == name)
                or (isinstance(m, ast.Assign) and getattr(m.targets[0], "id", "") == name))
    return textwrap.dedent("\n".join(lines[node.lineno - 1:node.end_lineno]))


# ═══ ١) الحالة خارج كل حساب ═══
ns = {}
for name in ("COUNTED_STATUSES", "MEMO_STATUS", "EXCLUDED_STATUS", "SALE_READ_STATUSES"):
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name)
    exec(ast.get_source_segment(src, node), ns)
EX = ns["EXCLUDED_STATUS"]
assert EX == "EXCLUDED" and EX not in ns["COUNTED_STATUSES"] and EX not in ns["SALE_READ_STATUSES"]
for name in ("TRACE_STATUSES", "ASSEMBLER_KHAYAS_STATUSES"):
    assert '"EXCLUDED"' not in member(name) and "EXCLUDED_STATUS" not in member(name), name
assert "EXCLUDED_STATUS" in member("WORKER_MOVE_STATUSES"), "يُنقل مع العامل إلى فترةٍ أخرى مستبعداً"
assert not re.search(r'settled_status"\)\s*(==|in)\s*\(?[^)\n]*EXCLUDED', src.split("def refresh_op_ledger_table")[0]), \
    "لا حساب قبل جدول العرض يقرأ المستبعد"
print("✔ الحالة EXCLUDED خارج الخزينة والصناديق والكشوف والتتبع والمبيعات (كالمحذوف)، وتنتقل مع العامل")

# ═══ ٢) الاستبعاد والإعادة: الحركات الفعّالة وحدها، وخطوة تراجعٍ واحدة، والفترة المقفلة ═══
SAVED, UNDO = [], []
env = {"EXCLUDED_STATUS": EX, "json": json, "datetime": __import__("datetime"), "sqlite3": __import__("sqlite3"),
       "log_cloud_error": lambda *a: None, "SAVED": SAVED, "UNDO": UNDO}
exec("class A:\n" + textwrap.indent("\n".join(member(m) for m in (
    "EXCLUDE_CATS", "EXCLUDED_ROWS_SETTING", "excluded_row_reasons", "worker_row_invoices", "set_worker_row_excluded")),
    "    ") + '''
    def __init__(self):
        self.settings, self.locked, self.fail_at = {}, set(), None
        self.invoices = {1: dict(n=1), 2: dict(n=2), 3: dict(n=3), 4: dict(n=4), 5: dict(n=5)}
        data = [(1, "أحمد", "1", "ACTIVE"), (2, "أحمد", "2", "ACTIVE"), (3, "أحمد", "2", "ACTIVE"),
                (4, "أحمد", "2", "MEMO"), (5, "سالم", "2", "ACTIVE")]
        for i, name, row, st in data:
            self.invoices[i] = {"رقم الفاتورة": i, "الاسم": name, "row_number": row, "settled_status": st, "period": "P"}
    def inv_in_period(self, inv, p):
        return inv["period"] == p
    def is_period_locked(self, p):
        return p in self.locked
    def get_setting(self, k, d=None):
        return self.settings.get(k, d)
    def set_setting(self, k, v):
        self.settings[k] = v
    def push_undo(self, label):
        UNDO.append(label)
        self.step = {"rows": {}}
        return self.step
    def apply_undo_step(self, step):
        UNDO.append("applied")
    def save_invoice_to_db(self, i, upd):
        if self.fail_at == i:
            return False
        SAVED.append((i, upd["settled_status"]))
        self.step["rows"][i] = 1                       # كمسار الحفظ الحقيقي: صورة الحركة في خطوة التراجع
        self.invoices[i] = upd
        return True
    def recalculate_all(self):
        pass
''', env)
a = env["A"]()
ok_, msg = a.set_worker_row_excluded("المصنعين", "أحمد", "2", "P", True, "خطأ في الوزن")
assert ok_ and SAVED == [(2, EX), (3, EX)] and a.invoices[4]["settled_status"] == "MEMO", "الفعّالة وحدها (لا المعلوماتية)"
assert a.invoices[5]["settled_status"] == "ACTIVE" and a.invoices[1]["settled_status"] == "ACTIVE", "صفّه وعامله وحده"
assert UNDO == ["استبعاد الصف 2 — أحمد"] and a.excluded_row_reasons()["2"]["reason"] == "خطأ في الوزن"
SAVED.clear()
ok_, _m = a.set_worker_row_excluded("المصنعين", "أحمد", "2", "P", False)
assert ok_ and SAVED == [(2, "ACTIVE"), (3, "ACTIVE")] and a.excluded_row_reasons() == {}, "الإعادة كما كان"
a.locked.add("P")
ok_, msg = a.set_worker_row_excluded("المصنعين", "أحمد", "2", "P", True)
assert not ok_ and "مقفلة" in msg
a.locked.clear()
assert not a.set_worker_row_excluded("الكاستنج", "أحمد", "2", "P", True)[0]
assert not a.set_worker_row_excluded("المصنعين", "أحمد", "", "P", True)[0]
a.fail_at, SAVED[:] = 3, []
ok_, msg = a.set_worker_row_excluded("المصنعين", "أحمد", "2", "P", True)
assert not ok_ and UNDO[-1] == "applied" and "لم يتغيّر شيء" in msg, "تعذّرت إحداها: يعود الصف كله"
print("✔ الاستبعاد: حركات الصف الفعّالة وحدها بخطوة تراجعٍ واحدة وسببه، والإعادة كما كان، والفترة المقفلة تمنع، "
      "وتعذّر إحداها يعيد الصف كله")

# ═══ ٣) العرض: في مكانه مظلّلاً بسببه وخارج الإجماليات ═══
led = member("refresh_op_ledger_table")
assert 'inv.get("settled_status") == EXCLUDED_STATUS' in led and 'gkey = ("excluded", gkey)' in led
assert "saved_tot, gkey = dict(tot), gkey[1]" in led and "tot, raji_rows = saved_tot, raji_save" in led, \
    "قيم المستبعد للعرض والإجماليات كما كانت"
assert 'note = "🚫 مستبعد" + (f": {why}" if why else "")' in led and 'tags=("excluded_tag",)' in led
assert '"excluded_tag", background="#E9ECF1"' in led
assert "self.op_ledger_toggle_exclusion" in src and 'text="🚫 استبعاد"' in src
print("✔ العرض: الصف المستبعد في مكانه مظلّلاً بسببه، وقيمه بالمعادلات نفسها للعرض وحده، والإجماليات بدونه")

# ═══ ٤) البحث: مباع/غير مباع والمصنّع والمركّب ═══
benv = {"SALE_READ_STATUSES": ns["SALE_READ_STATUSES"]}
exec("class B:\n" + textwrap.indent(member("search_set_columns"), "    ") + '''
    SALE_TYPES, JOURNAL_TYPES, TRACE_STATUSES = ("مبيعات ذهب",), ("قيد يومي مدين",), ("ACTIVE", "SETTLED", "SETTLED_INOUT")
    categories = {"المصنعين": ["أحمد"], "المركبين": ["خالد"]}
    def normalize_set_number(self, s):
        return str(s or "").strip()
''', benv)
b = benv["B"]()
b.invoices = {1: {"set_number": "11", "الاسم": "أحمد", "النوع": "صرف ذهب", "settled_status": "ACTIVE"},
              2: {"set_number": "11", "الاسم": "خالد", "النوع": "صرف ذهب", "settled_status": "ACTIVE"},
              3: {"set_number": "11", "الاسم": "زبون", "النوع": "مبيعات ذهب", "settled_status": "ACTIVE"},
              4: {"set_number": "22", "الاسم": "أحمد", "النوع": "صرف ذهب", "settled_status": "ACTIVE"},
              5: {"set_number": "22", "الاسم": "خالد", "النوع": "صرف ذهب", "settled_status": EX}}
info = b.search_set_columns({"11", "22"})
assert info["11"] == ("✅ مباع", "أحمد", "خالد") and info["22"] == ("غير مباع", "أحمد", "-"), info
srch = member("open_global_search")
assert '("النوع", "القيمة", "الحالة", "المصنّع", "المركّب", "التفاصيل")' in srch and "self.search_set_columns(" in srch
assert "lambda x=sn: self.open_set_number_template(x)" in member("global_search"), "Enter يفتح القالب"
print("✔ البحث: رقم التشغيل «✅ مباع» (بفاتورة مبيعات) أو «غير مباع»، والمصنّع والمركّب (والمستبعد خارجهما)، "
      "وEnter يفتح القالب")
# ═══ ٥) القالب: «المصنّع» وصفّه مكان NAME، وصفّ المركّب؛ واللوحات: «المتبقي» ═══
assert '("المصنّع:", "maker")' in src and '(calc if key == "maker" else cell)' in src, "خانة عرضٍ لا تُكتب"
assert 'calc("asm_row_view"' in src and 'self.sb_put("maker", self.sb_maker_text(key))' in src
assert '"label"' not in member("SB_FLOW"), "لا خانة NAME في ترتيب الإدخال"
assert '("المصنّع:", sec.get("maker", ""))' in src, "والسند المطبوع"
mk = member("sb_maker_text")
assert 'f" — ص{g[\'row\']}"' in mk and 'self.set_worker_groups("المصنعين", key)' in mk
rem = member("worker_row_remaining")
assert 'd["صرف"] - d["قبض"] - d["بوليش"] + d["ليز"] - d["مفنش 8"] - d["سلاسل"] - d["مفنش 4"] - raji' in rem
assert 'd["صرف"] - d["قبض"] + d["ليز"] - raji' in rem
assert 'fields.append(("المتبقي", self.worker_row_remaining(' in member("set_stage_history")
print("✔ القالب: «المصنّع» باسمه وصفّه مكان NAME، وصفّ المركّب بجانبه (يُعرضان وحدهما)؛ واللوحات: «المتبقي» بمعادلة "
      "«الفاقد اللحظي» في كشف القسم")
print("\n✅ 2.08: استبعاد الصف والبحث بالحالة والمصنّع والمركّب سليمة")
