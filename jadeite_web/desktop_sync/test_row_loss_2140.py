# -*- coding: utf-8 -*-
"""(2.14.0) «لا يزال يتم حذف الصفوف في مراحل التصنيع… رجعت إلى فترة سابقة لقيت رقم صف محذوف»:
رقم الصف يتكرر كل شهر، و«حذف» في كشف العامل كان يختار حركات الصف برقمه بلا فترة ← يُحذف من كل الشهور.
  ١) البنية: لا حذف إلا من الدوال المعروفة، وكل دالة حذفٍ إما تعمل على فترتها أو اختار المستخدم فيها الحركة بعينها،
     ولا نتيجة حفظٍ أو حذفٍ تُهمل في أي مكان.
  ٢) السلوك (دوال البرنامج نفسها على SQLite): الحذف من شهرٍ لا يمسّ غيره، والحارس يمنع أي دالةٍ تنسى الفترة.
  ٣) الحفظ: فشل القاعدة يعيد الذاكرة ويُبلَّغ، ورقمٌ مستخدم لا يستبدل حركةً قائمة، والعملية كلها أو لا شيء.
  ٤) الاستعادة: ما حذفه الخلل القديم يُكتشف وحده (لا ما حُذف قصداً) ويعود كما كان، ولا يعود شيءٌ بلا ضغطة."""
import ast, contextlib, datetime, io, os, re, sqlite3, sys, tempfile, textwrap, time

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")
funcs = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


def member(name):
    x = next(x for x in cls.body if (isinstance(x, ast.FunctionDef) and x.name == name)
             or (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == name))
    deco = "".join("@" + ast.get_source_segment(src, d) + "\n" for d in getattr(x, "decorator_list", []))
    return textwrap.dedent(deco + ast.get_source_segment(src, x))


# ═══ ١) البنية: ما يمنع عودة الخلل من أي دالةٍ تُكتب لاحقاً ═══
EXACT = {"delete_selected_opening_row", "reopen_khayas_box_dialog", "search_op_number_window", "delete_selected_sale_invoice",
         "rewrite_sale_invoice", "live_delete_any", "sb_post", "delete_set_move", "perform_khayas_box_deletion",
         "delete_selected_inout_row", "open_edit_invoice_ui"}          # المستخدم اختار الحركة (أو الصندوق) بعينها
any_period, ignored, sql_delete = set(), [], set()
for name, fn in funcs.items():
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "delete_invoice_from_db" \
                and any(k.arg == "any_period" for k in n.keywords):
            any_period.add(name)
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) \
                and getattr(n.value.func, "attr", "") in ("save_invoice_to_db", "delete_invoice_from_db"):
            ignored.append((name, n.lineno))
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and "DELETE FROM invoices" in n.value:
            sql_delete.add(name)
assert any_period == EXACT, f"حذفٌ من أي فترة خارج القائمة المعروفة: {any_period ^ EXACT}"
assert not ignored, f"نتيجة حفظٍ أو حذفٍ مهملة: {ignored}"
# recover_unfinished_step (2.17.6): يُزيل ما أضافته عمليةٌ انقطعت في وسطها وحده، إلى «المحذوفات» — إثباته في test_audit_2175
assert sql_delete == {"delete_invoice_from_db", "delete_worker_from_db", "apply_undo_step", "wipe_system_data",
                      "recover_unfinished_step"}, sql_delete
for name, fn in funcs.items():          # من يختار حركاته برقم الصف ويحذفها: بالفترة دائماً
    body = ast.get_source_segment(src, fn)
    if "delete_invoice_from_db(" in body and re.search(r"row_number.{0,40}==", body):
        assert "inv_in_period(" in body or "inv_period(" in body or "period_invoices(" in body, name
assert "keep_transactions=False" not in "".join(ast.get_source_segment(src, f) for n, f in funcs.items()
                                                if n != "delete_worker_from_db"), "لا أحد يحذف كل حركات اسمٍ من كل الأقسام"
print(f"✔ البنية: {len(EXACT)} دالة وحدها تحذف من أي فترة (المستخدم اختار الحركة)، ولا نتيجة حفظٍ أو حذفٍ مهملة")

worker = ast.get_source_segment(src, funcs["open_worker_ledger_window"])
assert worker.count("self.inv_in_period(inv, win_period)") == 2 and worker.count("period=win_period") == 1
assert "self.open_row_full_edit_dialog(worker_name, worker_category, ref_row, month=win_period" in worker     # (2.17.2) نافذةٌ واحدة
row_win = ast.get_source_segment(src, funcs["open_row_full_edit_dialog"])
assert "except:" not in row_win and row_win.index("ليست رقماً صحيحاً") < row_win.index("self.push_undo("), "لا قيمة تُحسب صفراً بصمت"
for name in ("post_generic_stage", "post_casting_loss", "submit_polish_op", "submit_polish_buff_op", "submit_unified_op",
             "submit_journal_entry", "close_khayas_box", "close_split_khayas_box", "_post_closing_entry"):
    assert "self.abort_step(step)" in ast.get_source_segment(src, funcs[name]), f"{name}: كلها أو لا شيء"
print("✔ نافذة العامل: فترتها وحدها، وقيمةٌ غير مفهومة توقف الحفظ؛ وكل ترحيلٍ متعدد الحركات كلّه أو لا شيء")

# ═══ ٢) السلوك ═══
MEMBERS = ["UNDO_LIMIT", "INVOICE_COLUMNS", "invoice_from_row", "push_undo", "abort_step", "_close_undo_step", "_undo_note_row",
           "_undo_note_name", "undo_step_label", "apply_undo_step", "save_invoice_to_db", "_save_failed", "_refuse_other_period",
           "guard_stale_write", "invalid_movement_numbers", "warn_invalid_number", "MOVEMENT_NUMBER_FIELDS",
           "MOVEMENT_NUMBER_LIMIT", "LOCKED_PERIODS_KEY", "locked_periods", "is_period_locked", "period_lock_blocked",
           "CHANGE_LOG_SQL", "CHANGE_LOG_FIELDS", "BIN_TABLE_SQL", "BIN_CONTEXT_SQL", "BIN_TRIGGER_SQL", "DELETE_REASONS",
           "ensure_recycle_bin", "_bin_reason", "delete_reason_hint", "bin_rows", "bin_restore", "_log_change",
           "_change_detail", "delete_invoice_from_db", "op_ledger_delete_selected", "STAGE_WORKER_TYPES",
           "CROSS_LOSS_SEEN_KEY", "cross_period_losses", "restore_cross_losses", "offer_cross_loss_restore"]


class Box:
    def __init__(self): self.said, self.answer = [], True
    def _say(self, title, text="", **k): self.said.append((title, text))
    showinfo = showwarning = showerror = _say
    NO, YES = "no", "yes"

    def askyesno(self, title, text, **k):
        self.said.append((title, text, k.get("default")))
        return self.answer


box, logged = Box(), []
ns = {"sys": sys, "sqlite3": sqlite3, "datetime": datetime, "time": time, "contextlib": contextlib, "messagebox": box,
      "log_cloud_error": lambda *a: logged.append(a), "IS_ADMIN_BUILD": False}
exec("class Base:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS), ns)
PREV, CUR = "2026-11", "2026-12"


class Tree:
    def __init__(self, sel): self.sel = sel
    def selection(self): return self.sel


class Var:
    def __init__(self, v): self.v = v
    def get(self): return self.v


class App(ns["Base"]):
    def __init__(self, path):
        self.db_path, self.invoices, self.invoice_counter = path, {}, 0
        self.categories = {"المصنعين": ["خالد"], "المركبين": ["سالم"]}
        self.current_display_month, self.current_op_cat, self.settings, self.idle, self.opened = CUR, "المصنعين", {}, [], 0
        self.op_ledger_tree, self.combo_op_name = Tree(["i"]), Var("خالد")
        self.op_ledger_group_map = {"i": "2"}
        with sqlite3.connect(path) as c:
            c.execute("CREATE TABLE invoices (invoice_id INTEGER PRIMARY KEY, date_time TEXT, name TEXT, op_type TEXT, weight REAL, "
                      "before_w REAL, after_w REAL, note TEXT, settled_status TEXT, trees_count REAL, set_number TEXT, "
                      "row_number TEXT, manual_no TEXT, period TEXT, sale_kind TEXT)")
            c.execute("CREATE TABLE names (name TEXT, category TEXT)")
            c.execute(self.CHANGE_LOG_SQL)
            self.ensure_recycle_bin(c.cursor())

    def get_setting(self, k, d=None): return self.settings.get(k, d)
    def set_setting(self, k, v): self.settings[k] = v
    def after_idle(self, fn): self.idle.append(fn)

    def end_click(self):
        while self.idle:
            self.idle.pop(0)()
        for a in ("_save_failed_at", "_other_period_warned_at", "_period_lock_warned_at"):
            self.__dict__.pop(a, None)

    def update_undo_buttons(self): pass
    def recalculate_all(self): pass
    def update_period_selector(self): pass
    def mark_backup_dirty(self): pass
    def check_delete_permission(self): return True
    def check_edit_permission(self): return True
    def clean_name(self, n): return n
    def movement_slot(self, inv): return inv["النوع"]
    def movement_label(self, inv): return "—"
    def sb_num(self, v): return float(v) if str(v).isdigit() else None
    def inv_period(self, inv): return inv.get("period") or str(inv.get("التاريخ", ""))[:7]
    def inv_in_period(self, inv, month): return self.inv_period(inv) == month
    def open_cross_loss_window(self): self.opened += 1; return "نافذة"

    def put(self, name, t, w, row, period):
        self.invoice_counter += 1
        i = self.invoice_counter
        d = {"رقم الفاتورة": i, "التاريخ": f"{period}-05 10:00:00", "الاسم": name, "النوع": t, "الوزن": w, "البيان": "بيان",
             "settled_status": "ACTIVE", "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0, "set_number": "77", "row_number": row,
             "period": period}
        self.invoices[i] = d
        assert self.save_invoice_to_db(i, d)
        self.end_click()
        return i

    def rows(self, period):
        with sqlite3.connect(self.db_path) as c:
            in_db = [tuple(r) for r in c.execute("SELECT invoice_id, name, row_number, op_type, weight, note, set_number, date_time "
                                                 "FROM invoices WHERE period = ? ORDER BY invoice_id", (period,))]
        assert [r[0] for r in in_db] == sorted(i for i, v in self.invoices.items() if self.inv_period(v) == period), "الذاكرة كالقاعدة"
        return in_db


tmp = tempfile.mkdtemp(prefix="rowloss_")


def fresh(n):
    app = App(os.path.join(tmp, f"{n}.db"))
    for period in (PREV, CUR):
        for row in ("1", "2", "3"):
            app.put("خالد", "صرف ذهب", 100.0 + int(row), row, period)
            app.put("خالد", "قبض ذهب", 90.0 + int(row), row, period)
    box.said.clear()
    return app


a = fresh("del")
prev = a.rows(PREV)
a.op_ledger_delete_selected(); a.end_click()
assert a.rows(PREV) == prev, "الشهر السابق كما هو حرفياً"
assert {r[2] for r in a.rows(CUR)} == {"1", "3"}, "الصف 2 حُذف من الشهر المعروض"
ask = box.said[0]
assert ask[2] == "no" and CUR in ask[1] and "صرف ذهب: 102" in ask[1] and "قبض ذهب: 92" in ask[1], ask
a.apply_undo_step(a._undo_stack[-1])
assert len(a.rows(CUR)) == 6, "والتراجع يعيده"
print("✔ حذف الصف 2 من شهرٍ لا يمسّ الصف 2 في غيره — والتأكيد يسمّي الفترة والحركات، والافتراضي «لا»")

box.said.clear()
old_id = next(i for i, v in a.invoices.items() if v["period"] == PREV)
assert a.delete_invoice_from_db(old_id) is False and a.rows(PREV) == prev and "فترةٌ أخرى" in box.said[0][0]
with sqlite3.connect(a.db_path) as c:
    assert c.execute("SELECT COUNT(*) FROM delete_context").fetchone()[0] == 0, "سبب الحذف الممنوع لا يعلق"
assert a.delete_invoice_from_db(old_id, period=PREV) and a.delete_invoice_from_db(old_id + 1, any_period=True)
print("✔ الحارس في دالة الحذف نفسها: من ينسى الفترة يُمنع، ومن يحددها (أو اختار المستخدم حركته بعينها) يُنفَّذ")

# ═══ ٣) الحفظ ═══
a = fresh("save")
before, n_rows = dict(a.invoices), len(a.rows(CUR))
real, state = sqlite3.connect, {"left": 1}


class Cur(sqlite3.Cursor):
    def execute(self, sql, *args):
        if "INSERT OR REPLACE INTO invoices" in sql:
            state["left"] -= 1
            if state["left"] < 0:
                raise sqlite3.OperationalError("database is locked")
        return super().execute(sql, *args)


class Con(sqlite3.Connection):
    def cursor(self, *args): return super().cursor(Cur)


def new(w):
    a.invoice_counter += 1
    d = {"رقم الفاتورة": a.invoice_counter, "التاريخ": f"{CUR}-09 11:00:00", "الاسم": "خالد", "النوع": "صرف ذهب", "الوزن": w,
         "البيان": "", "settled_status": "ACTIVE", "row_number": "9", "set_number": ""}
    a.invoices[a.invoice_counter] = d
    return a.invoice_counter, d


ns["sqlite3"] = type("S", (), {"connect": staticmethod(lambda *x, **k: real(*x, **dict(k, factory=Con))), "Error": sqlite3.Error,
                               "OperationalError": sqlite3.OperationalError})
box.said.clear()
step = a.push_undo("", auto=True)
assert a.save_invoice_to_db(*new(5.0)) is True and a.save_invoice_to_db(*new(6.0)) is False
ns["sqlite3"] = sqlite3
assert "لم تُحفظ" in box.said[0][0] and "الصف 9" in box.said[0][1]
a.abort_step(step); a.end_click()
assert a.invoices == before and len(a.rows(CUR)) == n_rows and step not in a._undo_stack, "لا حركة وهمية ولا نصف عملية"
print("✔ فشل القاعدة وسط الترحيل: رسالةٌ صريحة، ولا حركةٌ وهمية في الشاشة، وما حُفظ من العملية يُلغى")

ghost = max(a.invoices)
kept = a.invoices.pop(ghost)                       # الذاكرة لا تعرفها والقاعدة فيها
a.invoice_counter = ghost - 1
i, d = new(7.0)
assert i == ghost and a.save_invoice_to_db(i, d) is True and d["رقم الفاتورة"] == ghost + 1
with sqlite3.connect(a.db_path) as c:
    assert c.execute("SELECT name, op_type, weight FROM invoices WHERE invoice_id = ?", (ghost,)).fetchone() == \
        (kept["الاسم"], kept["النوع"], kept["الوزن"]), "القائمة لم تُستبدل"
assert a.invoices[ghost]["الوزن"] == kept["الوزن"] and a.invoices[ghost + 1] is d and a.invoice_counter == ghost + 1
print("✔ حركةٌ جديدة أخذت رقم حركةٍ قائمة: تأخذ رقماً آخر ولا تمحو القائمة")

# ═══ ٤) استعادة ما حذفه الخلل القديم ═══
a = fresh("restore")
prev = a.rows(PREV)


def legacy(app, row):                              # كما كان قبل 2.14: برقم الصف بلا فترة
    ns["legacy_ids"] = [i for i, v in app.invoices.items() if v["الاسم"] == "خالد" and v["row_number"] == row]
    for i in ns["legacy_ids"]:
        assert app.delete_invoice_from_db(i, reason=app.DELETE_REASONS["op_ledger_delete_selected"], any_period=True)
    app.end_click()


assert a.cross_period_losses() == [] and a.offer_cross_loss_restore() is None and a.opened == 0, "لا شيء: لا نافذة"
legacy(a, "2")
key = lambda gs: [(g["period"], g["name"], g["row"], g["state"], len(g["items"])) for g in gs]
assert key(a.cross_period_losses()) == [(PREV, "خالد", "2", "ready", 2)], a.cross_period_losses()
assert a.offer_cross_loss_restore() == "نافذة" and a.offer_cross_loss_restore() is None and a.opened == 1, "مرةً واحدة"
assert a.rows(PREV) != prev, "لا يعود شيءٌ وحده"
assert a.restore_cross_losses(a.cross_period_losses())[:2] == (1, 2)
a.end_click()
assert a.rows(PREV) == prev, "عاد بأرقامه وتواريخه وبياناته كما كان"
assert {r[2] for r in a.rows(CUR)} == {"1", "3"}, "وما حُذف قصداً بقي محذوفاً"
assert a.cross_period_losses() == []
print("✔ ما حذفه الخلل القديم: يُكتشف وحده، وتُعرض نافذته مرة، ويعود كما كان — وما حُذف قصداً لا يعود")

legacy(a, "3")
a.settings[a.LOCKED_PERIODS_KEY], a._locked_periods_cache = PREV, None
assert key(a.cross_period_losses()) == [(PREV, "خالد", "3", "locked", 2)]
assert a.restore_cross_losses(a.cross_period_losses())[0] == 0
a.settings.pop(a.LOCKED_PERIODS_KEY)
a._locked_periods_cache = None
a.put("خالد", "صرف ذهب", 5.0, "3", PREV)
assert key(a.cross_period_losses()) == [(PREV, "خالد", "3", "busy", 2)], "كُتب الصف من جديد: يُراجع ولا يدخل «الكل»"
a.apply_undo_step(next(s for s in reversed(a._undo_stack) if s["deleted"]))
assert a.cross_period_losses() == [], "تُراجع عن الحذف: لا يُعرض"
with sqlite3.connect(a.db_path) as c:              # قبل «المحذوفات» (1.96): السجل وحده
    c.execute("INSERT INTO change_log (ts, action, invoice_id, period, view_period, name, op_type, weight, row_number, set_number, "
              "detail) VALUES ('2026-01-05 10:00:00', 'حذف', 9999, '2025-12', '2026-01', 'سالم', 'صرف ذهب', 33.0, '4', '51', '')")
g = a.cross_period_losses()
assert key(g) == [("2025-12", "سالم", "4", "log", 0)] and g[0]["moves"] == [("صرف ذهب", 33.0, "51")]
assert a.restore_cross_losses(g) == (0, 0, []) and a.offer_cross_loss_restore() is None
print("✔ الفترة المقفلة والصف المكتوب من جديد وما تُراجع عنه وما قبل «المحذوفات»: كلٌّ بحاله، ولا تكرار")

# ═══ ٥) الشاشة ═══
render = ast.get_source_segment(src, funcs["unified_form_fields"])
assert 'f[0] == "رقم التشغيل") + 1, row_f)' in render and "self.unified_form_fields(cat)" in src, "المركبون: «رقم الصف» بعد «رقم التشغيل»"
unified = ast.get_source_segment(src, funcs["unified_op_fields"])
assert unified.index('"رقم الصف"') < unified.index('"صرف ذهب"'), "ترتيب خانات الرابط f0… لم يتغيّر"
layout = ast.get_source_segment(src, funcs["create_layout"])
assert "if mirror:\n            status_box.pack(" in layout and "status_box if mirror else None]" in layout
assert "تحديث الصلاحية" not in layout and "🗄️ النسخ الاحتياطي" in layout and "💾 نسخ واستعادة" in layout
print("✔ المركبون: الصف بعد رقم التشغيل؛ ولوحة السحابة/التعديل مخفية، وزرّا النسخ والفلاشة باقيان")

print("\n✅ 2.14.0: لا صفّ يُحذف من شهرٍ آخر، ولا حفظٌ يفشل بصمت، وما حُذف سابقاً يُستعاد")
