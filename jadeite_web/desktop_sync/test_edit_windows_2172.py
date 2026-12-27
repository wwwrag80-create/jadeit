# -*- coding: utf-8 -*-
"""2.17.2: كل نافذة تعديل فيها خانات شاشة إدخالها كلها، وما يُعدَّل = ما يُسجَّل به من البداية — على دوال البرنامج نفسها
(النوافذ والرابط على البرنامج الحقيقي: e2e/all_ops_e2e.py بالمجموعات editbooks editrows editstages editlink)."""
import ast, contextlib, datetime, io, os, re, sqlite3, sys, tempfile, textwrap, time

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
CLS = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")
lines = src.split("\n")


def member(name):
    n = next(x for x in CLS.body if getattr(x, "name", None) == name
             or (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", None) == name))
    start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
    return textwrap.dedent("\n".join(lines[start - 1:n.end_lineno]))


class Box:
    NO, YES = "no", "yes"
    def _say(self, *a, **k): pass
    showinfo = showwarning = showerror = _say
    def askyesno(self, *a, **k): return True


ns = {"sys": sys, "re": re, "sqlite3": sqlite3, "datetime": datetime, "time": time, "contextlib": contextlib, "messagebox": Box(),
      "log_cloud_error": lambda *a: None, "IS_ADMIN_BUILD": False}
MEMBERS = ["RETIRED_WORKERS_KEY", "retired_workers", "worker_names", "UNDO_LIMIT", "INVOICE_COLUMNS", "invoice_from_row", "push_undo", "_close_undo_step", "_undo_note_row", "save_invoice_to_db",
           "_save_failed", "guard_stale_write", "invalid_movement_numbers", "warn_invalid_number", "MOVEMENT_NUMBER_FIELDS",
           "MOVEMENT_NUMBER_LIMIT", "LOCKED_PERIODS_KEY", "locked_periods", "is_period_locked", "period_lock_blocked", "CHANGE_LOG_SQL",
           "CHANGE_LOG_FIELDS", "_log_change", "_change_detail", "abort_step", "apply_undo_step", "_DATE_DIGITS", "_SET_DIGITS",
           "normalize_set_number", "_parse_move_date", "JOURNAL_TYPES", "INBOUND_TYPES", "INBOUND_DEFAULT_ACCOUNT", "CAST_ANALYSIS_OPS",
           "CHAINS_HEAD", "TREE_HEAD", "RECEIPT_KINDS", "CAST_SARF_KINDS", "STAGE_SARF_KINDS", "ISSUE_HEADS", "NOTE_HEADS", "MFG_SARF_KINDS",
           "LIVE_QABD_TYPES", "note_head", "with_note_head", "move_kind_choices", "move_kind_field", "edited_move_note",
           "is_opening_move", "INBOUND_KINDS", "inbound_account_name", "inbound_account_split", "get_inbound_account_options",
           "machine_fields", "move_edit_specs", "movement_name_mates", "move_from_edit", "save_edited_move", "worker_row_invoices",
           "worker_row_number_taken", "moved_row_number", "next_row_number", "norm_row_no", "register_movement_name", "journal_partner", "_apply_move_edit",
           "update_inbound_move", "update_journal_entry", "update_machine_move", "update_set_move", "set_move_editable"]
ns["json"] = __import__("json")
exec("class Base:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS), ns)
CUR = "2026-12"
REC = "مسترجع كاستنج"


class App(ns["Base"]):
    SALE_TYPES = ("مبيعات ذهب",)

    def __init__(self, path):
        self.db_path, self.invoices, self.invoice_counter, self.settings, self.born = path, {}, 0, {}, []
        self.current_display_month = CUR
        self.categories = {"المصنعين": ["أحمد", "خالد"], "المركبين": ["سالم", "ناصر"], "الموردين": ["مورد"], "أقسام_خياس_إضافية": ["صب داخلي"],
                           "الآلة/المكائن": ["الكاستينج", "الحفر", "التلميع النهائي"]}
        with sqlite3.connect(path) as c:
            c.execute("CREATE TABLE invoices (invoice_id INTEGER PRIMARY KEY, date_time TEXT, name TEXT, op_type TEXT, weight REAL, "
                      "before_w REAL, after_w REAL, note TEXT, settled_status TEXT, trees_count REAL, set_number TEXT, "
                      "row_number TEXT, manual_no TEXT, period TEXT, sale_kind TEXT)")
            c.execute(self.CHANGE_LOG_SQL)

    def get_setting(self, k, d=None): return self.settings.get(k, d)
    def set_setting(self, k, v): self.settings[k] = v
    def after_idle(self, fn): pass
    def update_undo_buttons(self): pass
    def mark_backup_dirty(self): pass
    def update_period_selector(self): pass
    def recalculate_all(self): pass
    def check_edit_permission(self): return True
    def inv_period(self, inv): return inv.get("period") or str(inv.get("التاريخ", ""))[:7]
    def inv_in_period(self, inv, p): return self.inv_period(inv) == p
    def period_invoices(self, p): return [i for i in self.invoices.values() if self.inv_in_period(i, p)]
    def journal_partner_index(self):
        out = {}
        for i in self.invoices.values(): out.setdefault(i.get("set_number"), []).append(i)
        return out
    def check_name_exists(self, n): return any(n in v for v in self.categories.values())
    def get_supplier_name_values(self): return ["المصنع", REC] + self.categories["الموردين"]
    get_supplier_name_values_no_mustarja = get_account_statement_options = get_journal_entry_account_options = get_supplier_name_values
    def get_khayas_box_categories(self): return ["الكاستنج"]
    def get_all_stage_categories(self): return ["الكاستنج", "صب داخلي"]
    def get_box_account_name(self, c): return {"الكاستنج": "صندوق كاستنج"}.get(c)
    def get_box_recovery_name(self, c): return {"الكاستنج": REC}.get(c)
    def get_stage_config(self, c): return (f"صرف {c}", f"قبض {c}", f"مسترجع {c}")
    def save_name_to_db(self, n, c): pass
    def revive_deleted_accounts(self, names): pass
    def sb_ensure_born(self, sets, revive=False): self.born += list(sets)

    def put(self, name, t, w, **k):
        self.invoice_counter += 1
        inv = {"رقم الفاتورة": self.invoice_counter, "التاريخ": f"{CUR}-05 10:00:{self.invoice_counter % 60:02d}", "الاسم": name, "النوع": t, "الوزن": w,
               "قبل": 0.0, "بعد": 0.0, "البيان": "", "settled_status": "ACTIVE", "trees_count": 0.0, "set_number": "", "row_number": "", **k}
        self.invoices[self.invoice_counter] = inv
        assert self.save_invoice_to_db(self.invoice_counter, inv) is True
        return self.invoices[self.invoice_counter]


app = App(os.path.join(tempfile.mkdtemp(), "a.db"))
titles = lambda inv, p=None: [s[0] for _k, s in app.move_edit_specs(inv, p)]

# ═══ ١) الخانات ═══
gold = app.put("المصنع", "وارد ذهب (عيار 18)", 116.67, قبل=100.0, بعد=21.0, set_number="7", البيان="دفعة")
assert titles(gold) == ["التاريخ", "رقم الفاتورة", "الاسم", "إلى حساب", "النوع", "الوزن", "العيار", "البيان"], titles(gold)
a = app.put("المصنع", "قيد يومي مدين", 25.0, set_number="JE-1"); b = app.put("مورد", "قيد يومي دائن", 25.0, set_number="JE-1")
for x, y in ((a, b), (b, a)):
    assert titles(x, y) == ["التاريخ", "من حساب (مدين)", "إلى حساب (دائن)", "القيمة", "البيان"]
    v = {k: s[1] for k, s in app.move_edit_specs(x, y)}; assert (v["from"], v["to"]) == ("المصنع", "مورد"), "الحسابان بجهتيهما من أي طرفٍ فُتح القيد"
work = app.put("أحمد", "قبض ذهب", 60.0, البيان="زركون — أول", row_number="1", set_number="11")
assert titles(work) == ["التاريخ", "الاسم", "رقم الصف", "رقم التشغيل", "الوزن", "نوع القبض", "البيان"]
v = {k: s[1] for k, s in app.move_edit_specs(work)}; assert (v["kind"], v["note"]) == ("زركون", "أول"), "النوع في خانته والبيان وحده"
stage = app.put("صب داخلي", "صرف صب داخلي", 40.0, row_number="1"); assert "نوع الصرف" in titles(stage)
assert app.move_kind_choices("قبض صب داخلي", "صب داخلي") == ("عام", "سبيكة", "واير", "لحام")
assert app.move_kind_choices("صرف كاستنج", "الكاستنج") == ("عام", "كسر", "سبيكة") and app.move_kind_choices("صرف كاستنج", "صب وتحليل / أبيض") == ()
assert app.move_kind_choices("صرف تلميع", "التلميع") == () and app.move_kind_choices("البوليش", "أحمد") == ()
opening = app.put("المصنع", "وارد ذهب (عيار 18)", 1000.0, قبل=1000.0, بعد=18.0, البيان="قيد افتتاحي", trees_count=1.0)
assert titles(opening) == ["التاريخ", "الاسم", "النوع", "الوزن", "العيار"]
mach = {n: app.put(n, "خياس الاله/المكائن", 1.0, قبل=10.0, بعد=9.0) for n in app.categories["الآلة/المكائن"]}
assert "عدد الشجر" in titles(mach["الكاستينج"]) and "عدد الشجر" not in titles(mach["الحفر"]) and "الخياس الفعلي" in titles(mach["التلميع النهائي"])
print("✔ خانات التعديل = خانات الإدخال: الوارد والقيد بحسابيه والعامل بنوع قبضه والأقسام المضافة والافتتاحي والمكائن")

# ═══ ٢) «الاسم» و«إلى حساب» والبيان: ذهاباً وإياباً ═══
for sup, acc, note in (("المصنع", REC, "دفعة"), ("مورد", REC, ""), ("المصنع", app.INBOUND_DEFAULT_ACCOUNT, "بيان — من جهة"), (REC, REC, "x"),
                       ("مورد", app.INBOUND_DEFAULT_ACCOUNT, "من فلان")):
    name, text, _f = app.inbound_account_name(sup, acc, note)
    assert app.inbound_account_split(name, text) == (sup, acc, note), (sup, acc, note, name, text)
assert app.inbound_account_name("صندوق كاستنج", app.INBOUND_DEFAULT_ACCOUNT, "")[0] == REC, "اسم الصندوق ← مسترجعه كما كان"
print("✔ وارد المسترجع يُفتح باسم مصدره وحسابه وبيانه كما كُتبت، ويُحفظ مثلها حرفياً")

# ═══ ٣) الحفظ ═══
new, other, err = app.move_from_edit(gold, None, {"kind": "الماس", "weight": "٣٫٢٥"})
assert not err and (new["النوع"], new["الوزن"], new["قبل"], new["بعد"]) == ("وارد الماس", 3.25, 3.25, 0.0)
for typed, why in (({"weight": "-5"}, "أكبر من صفر"), ({"carat": ""}, "أكبر من صفر"), ({"voucher": ""}, "رقم الفاتورة"), ({"name": ""}, "الاسم"),
                   ({"weight": "12..5"}, "الأرقام"), ({"date": "2026-13-40"}, "YYYY-MM-DD")):
    n, _o, err = app.move_from_edit(gold, None, typed); assert n is None and why in err, (typed, err)
assert app.move_from_edit(a, b, {"to": "المصنع"})[2] and app.move_from_edit(a, b, {"from": ""})[2] and app.move_from_edit(a, b, {"weight": "0"})[2]
ok_, msg = app.update_journal_entry(b["رقم الفاتورة"], amount="31", from_name=REC, note="ت"); assert ok_, msg
la, lb = app.invoices[a["رقم الفاتورة"]], app.invoices[b["رقم الفاتورة"]]
assert (la["الاسم"], lb["الاسم"], la["الوزن"], lb["الوزن"], la["البيان"], lb["البيان"]) == (REC, "مورد", 31.0, 31.0, "ت", "ت")
assert app.update_journal_entry(b["رقم الفاتورة"], from_name="اسم غريب")[0] is False, "من الرابط: لا حساب غير مسجّل"
print("✔ القيد يتعدّل بحسابيه من أي طرف، والوارد يتغيّر نوعه بمعادلته، والناقص والخطأ يُرفضان بسببهما")

# ═══ ٤) النوع، والصف بعامله ═══
row2 = app.put("أحمد", "صرف ذهب", 100.0, row_number="1", set_number="11", البيان="لحام")
app.put("خالد", "صرف ذهب", 5.0, row_number="4")
assert app.update_set_move(work["رقم الفاتورة"], name="خالد", row="4")[0] is False, "صفٌّ مستخدم عند العامل الآخر"
ok_, msg = app.update_set_move(work["رقم الفاتورة"], name="خالد", kind="ايطالي", set_number="12"); assert ok_, msg
w1, w2 = app.invoices[work["رقم الفاتورة"]], app.invoices[row2["رقم الفاتورة"]]
assert (w1["الاسم"], w1["البيان"], w1["set_number"], w2["الاسم"], w2["البيان"]) == ("خالد", "ايطالي — أول", "12", "خالد", "لحام") and app.born == ["12"]
assert app.update_set_move(w1["رقم الفاتورة"], kind="عام")[0] and app.invoices[w1["رقم الفاتورة"]]["البيان"] == "أول"
assert app.update_set_move(w1["رقم الفاتورة"], name="سالم")[0] is False, "مصنّعٌ لا يصير مركّباً"
ns["messagebox"].askyesno = lambda *a, **k: False                      # «لا»: هذه الحركة وحدها
assert app.update_set_move(w1["رقم الفاتورة"], name="أحمد", row="9")[0]
assert app.invoices[w1["رقم الفاتورة"]]["الاسم"] == "أحمد" and app.invoices[w2["رقم الفاتورة"]]["الاسم"] == "خالد"
assert app.update_set_move(w1["رقم الفاتورة"], name="خالد")[0] and app.invoices[w1["رقم الفاتورة"]]["row_number"] == "9", "رقمه خالٍ عنده: يبقى"
assert app.update_set_move(w1["رقم الفاتورة"], name="أحمد", row="1")[0] and app.update_set_move(w1["رقم الفاتورة"], name="خالد")[0]
assert app.invoices[w1["رقم الفاتورة"]]["row_number"] == "5", "صفُّه 1 مشغولٌ عند خالد: صفٌّ جديد (4 + 1) لا يندمج"
del ns["messagebox"].askyesno
assert app.update_set_move(gold["رقم الفاتورة"], weight="5")[0] is False, "الوارد من نافذته"
with sqlite3.connect(app.db_path) as c:
    assert c.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == len(app.invoices), "لا نسخة ثانية"
E = app.edited_move_note
assert E({"البيان": "زركون — أ"}) == "زركون — أ" and E({"البيان": "زركون — أ"}, "ب") == "زركون — ب" and E({"البيان": "زركون — أ"}, None, "عام") == "أ"
assert E({"البيان": "أ"}, None, "كسر") == "كسر — أ" and E({}, "", "سبيكة") == "سبيكة" and E({"البيان": ""}, None, None) == ""
print("✔ نوع القبض/الصرف يُختار ويبقى مع بيانه، والصف كله ينتقل بعامله، ولا يندمج بصفٍّ آخر")

# ═══ ٥) المكائن ═══
m = mach["الكاستينج"]["رقم الفاتورة"]
assert app.update_machine_move(m, before="120", trees="6")[0]
assert [app.invoices[m][k] for k in ("قبل", "بعد", "الوزن", "trees_count")] == [120.0, 9.0, 111.0, 6.0]
print("✔ خياس المكائن = قبل − بعد دائماً، وعدد الشجر يُعدَّل")

# ═══ ٦) النوافذ والرابط من المصدر نفسه ═══
win, form = member("open_edit_invoice_ui"), member("live_move_html")
assert "self.move_edit_specs(inv, partner)" in win and "self.move_from_edit(inv, partner, typed)" in win and "self.save_edited_move(" in win
assert "self.move_edit_specs(inv, self.journal_partner(inv)" in form and '("dir", "صرف / قبض"' in form
row = member("open_row_full_edit_dialog"); assert '("نوع القبض", qabd_kind' in row and '("الاسم", worker_name' in row
assert '"فاقد": "التلميع/البف", "ليزر": self.LASER_NAME' in member("edit_selected_polish_buff_row")
rec = member("open_recovery_op_edit_dialog"); assert '("العملية:"' in rec and '("صرف / قبض:"' in rec
assert "command=self.edit_selected_journal_row" in member("build_journal_entries_tab" if "def build_journal_entries_tab" in src else "build_journal_tab")
assert src.count('"edit_selected_journal_row"') == 2, "زر تعديل القيد تحت حارسي «للعرض فقط» والفترة المقفلة"
assert '"update_recovery_move",\n                       "update_machine_move"' in src, "تعديلا الرابط يُنفَّذان بالنسخة الكاتبة"
assert "HelpLabel" not in win, "لا نص توضيحي في نافذة التعديل"
print("✔ النوافذ والرابط من مصدرٍ واحد للخانات والحفظ")
print("\n✅ 2.17.2: كل نافذة تعديل بخانات إدخالها كلها، والتعديل يُعتمد كما لو سُجّل من البداية")
