# -*- coding: utf-8 -*-
"""
2.17.0 — شاشات تفتح جاهزة، وعيوبٌ وُجدت بتجربة كل عملية في كل شاشة (e2e/all_ops_e2e.py):
  ١) تعديل اسم حركةٍ أو تاريخها من نافذة تعديلها يعدّلها هي — كان يسجّل نسخةً ثانية بالوزن نفسه ويُبقي الأصلية (من 2.14.0)
  ٢) وما تكرّر قبلها يظهر في «فحص سلامة الحسابات»
  ٣) خانةٌ كُتب فيها ما ليس رقماً لا يُرحَّل معها شيء
  ٤) اسمٌ يُخفي الحركة لا يُقبل، وشهرٌ غير موجود لا يُضاف، وقوائم الأسماء كما هي مسجّلة الآن
  ٥) طبقة الشاشات: لا إخفاء ولا بناء أمام المستخدم، والستارة لا تعلق أبداً، و«تصفير البيانات» بعد «شهر جديد»
"""
import ast, datetime, importlib.util, io, os, re, sqlite3, sys, tempfile, textwrap, time, contextlib
TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
CLS = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}


def member(name, cls="GoldSystemApp"):
    n = next(x for x in CLS[cls].body if getattr(x, "name", None) == name
             or (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", None) == name))
    start = min([n.lineno] + [d.lineno for d in getattr(n, "decorator_list", [])])
    return textwrap.dedent("\n".join(src.split("\n")[start - 1:n.end_lineno]))


class Box:
    NO, YES = "no", "yes"

    def __init__(self): self.said, self.answer = [], True
    def _say(self, title, text="", **k): self.said.append((title, text))
    showinfo = showwarning = showerror = _say
    def askyesno(self, title, text, **k): self.said.append((title, text)); return self.answer


box, logged = Box(), []
ns = {"sys": sys, "re": re, "sqlite3": sqlite3, "datetime": datetime, "time": time, "contextlib": contextlib, "messagebox": box,
      "log_cloud_error": lambda *a: logged.append(a), "IS_ADMIN_BUILD": False}
MEMBERS = ["RETIRED_WORKERS_KEY", "retired_workers", "worker_names", "UNDO_LIMIT", "INVOICE_COLUMNS", "invoice_from_row", "push_undo", "_close_undo_step", "_undo_note_row", "save_invoice_to_db",
           "_save_failed", "guard_stale_write", "invalid_movement_numbers", "warn_invalid_number", "MOVEMENT_NUMBER_FIELDS",
           "MOVEMENT_NUMBER_LIMIT", "LOCKED_PERIODS_KEY", "locked_periods", "is_period_locked", "period_lock_blocked", "CHANGE_LOG_SQL",
           "CHANGE_LOG_FIELDS", "_log_change", "_change_detail", "edit_copies", "_read_weight", "reject_bad_weights",
           "confirm_movement_rename", "movement_name_mates", "register_movement_name", "_DATE_DIGITS", "add_new_period_ui", "SCREEN_NAME_LISTS", "sync_name_lists"]
ns["json"] = __import__("json")
exec("class Base:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS), ns)
CUR = "2026-12"


class App(ns["Base"]):
    SALE_TYPES = ("مبيعات ذهب",)
    JOURNAL_TYPES = ("قيد يومي مدين", "قيد يومي دائن")

    def __init__(self, path):
        self.db_path, self.invoices, self.invoice_counter, self.settings = path, {}, 0, {}
        self.current_display_month, self.revived, self.names = CUR, [], []
        self.categories = {"المصنعين": ["خالد", "أحمد"], "المركبين": ["سالم"], "الموردين": ["مورد"]}
        with sqlite3.connect(path) as c:
            c.execute("CREATE TABLE invoices (invoice_id INTEGER PRIMARY KEY, date_time TEXT, name TEXT, op_type TEXT, weight REAL, "
                      "before_w REAL, after_w REAL, note TEXT, settled_status TEXT, trees_count REAL, set_number TEXT, "
                      "row_number TEXT, manual_no TEXT, period TEXT, sale_kind TEXT)")
            c.execute(self.CHANGE_LOG_SQL)

    def get_setting(self, k, d=None): return self.settings.get(k, d)
    def set_setting(self, k, v): self.settings[k] = v
    def after_idle(self, fn): fn()
    def update_undo_buttons(self): pass
    def mark_backup_dirty(self): pass
    def check_edit_permission(self): return True
    def inv_period(self, inv): return inv.get("period") or str(inv.get("التاريخ", ""))[:7]
    def check_name_exists(self, n): return any(n in v for v in self.categories.values())
    def get_supplier_name_values(self): return ["المصنع", "مسترجع كاستنج"] + self.categories["الموردين"]
    get_supplier_name_values_no_mustarja = get_account_statement_options = get_journal_entry_account_options = get_supplier_name_values
    def save_name_to_db(self, n, c): self.names.append((n, c))
    def revive_deleted_accounts(self, names): self.revived += list(names)
    def deleted_account_names(self): return set()
    def rows(self):
        with sqlite3.connect(self.db_path) as c:
            return {r[0]: r for r in c.execute(f"SELECT {self.INVOICE_COLUMNS} FROM invoices ORDER BY 1")}

    def put(self, name="المصنع", t="وارد ذهب (عيار 18)", w=100.0, no="7", row="", period=None, at=None):
        self.invoice_counter += 1
        inv = {"رقم الفاتورة": self.invoice_counter, "التاريخ": at or f"{period or CUR}-05 10:00:{self.invoice_counter:02d}", "الاسم": name,
               "النوع": t, "الوزن": w, "قبل": w, "بعد": 18.0, "البيان": "", "settled_status": "ACTIVE", "trees_count": 0.0,
               "set_number": no, "row_number": row}
        if period: inv["period"] = period
        self.invoices[self.invoice_counter] = inv
        assert self.save_invoice_to_db(self.invoice_counter, inv) is True
        return self.invoice_counter


tmp = tempfile.mkdtemp()
app = App(os.path.join(tmp, "a.db"))

# ═══ ١) تعديل الاسم أو التاريخ لا يُنشئ نسخة ═══
i = app.put(period="2026-11")
for field, value in (("الاسم", "مورد"), ("التاريخ", "2026-11-09 10:00:01"), ("الوزن", 55.0)):
    copy = {k: v for k, v in app.invoices[i].items() if k != "period"}          # كما تفعل نافذة التعديل: نسخةٌ من القاعدة بلا فترة
    copy[field] = value
    assert app.save_invoice_to_db(i, copy) is True
    rows = app.rows()
    assert list(rows) == [i] and app.invoice_counter == i, f"{field}: صارت {len(rows)} حركات"
    assert app.invoice_from_row(rows[i])[field] == value and rows[i][13] == "2026-11", "القيمة الجديدة في فترتها الأصلية"
    assert app.invoices[i][field] == value
assert not logged
edit = member("open_edit_invoice_ui")
assert '"period": self.inv_period(mem) if mem else' in edit and "sale_kind, period FROM invoices" in edit
print("✔ تعديل الاسم أو التاريخ أو الوزن: الحركة نفسها برقمها وفترتها، ولا حركة ثانية")
# وحركةٌ جديدة أخذت رقم حركةٍ لا تعرفها الذاكرة: تأخذ رقماً آخر ولا تستبدلها (2.14.0) — كما كانت
del app.invoices[i]
new = {"رقم الفاتورة": i, "التاريخ": f"{CUR}-20 09:00:00", "الاسم": "المصنع", "النوع": "وارد ذهب (عيار 18)", "الوزن": 9.0, "البيان": "", "set_number": "8"}
app.invoices[i] = new
assert app.save_invoice_to_db(i, new) is True and len(app.rows()) == 2 and new["رقم الفاتورة"] == i + 1
print("✔ وحركةٌ جديدة برقمٍ مستخدم لا تعرفه الذاكرة تأخذ رقماً آخر — لا تستبدل القائمة")

# ═══ ٢) النسخ التي تركها العيب القديم ═══
app2 = App(os.path.join(tmp, "b.db"))
a = app2.put(no="31", at="2026-12-05 10:11:12"); b = app2.put("مورد", no="31", at="2026-12-05 10:11:12")          # تغيّر الاسم
c = app2.put(no="32", at="2026-12-06 08:00:00"); d = app2.put(no="32", at="2026-12-09 08:00:00", w=80.0)            # تغيّر التاريخ والوزن
app2.put(no="33", at="2026-12-07 09:00:01"); app2.put(no="33", at="2026-12-07 09:00:40")                          # فاتورةٌ بسطرين: عادي
app2.put("خالد", "صرف ذهب", no="5", row="1", at="2026-12-08 07:00:00"); app2.put("خالد", "صرف ذهب", no="5", row="1", at="2026-12-08 07:00:00")   # نوعان في ضغطة واحدة
got = [(x["رقم الفاتورة"], y["رقم الفاتورة"]) for x, y in app2.edit_copies(list(app2.invoices.values()))]
assert got == [(a, b), (c, d)], got
assert "for a, b in self.edit_copies(active):" in member("run_integrity_checks")
print("✔ «فحص سلامة الحسابات» يسمّي النسخ المتبقية من العيب القديم (ولا يعدّ الإدخال العادي نسخاً)")


# ═══ ٣) خانةٌ مكتوبة خطأ ═══
class Entry:
    def __init__(self, text): self.text, self.focused = text, False
    def get(self): return self.text
    def focus_set(self): self.focused = True
    def select_range(self, *a): pass


for text, want in (("12.5", 12.5), ("", 0.0), ("١٢٫٥", 12.5), ("12..5", None), ("1,250", None), ("كجم", None)):
    assert ns["Base"]._read_weight(Entry(text)) == want, text
good, bad = Entry("5"), Entry("8..5")
box.said.clear()
assert app.reject_bad_weights((("الصرف", good), ("القبض", bad))) is True and bad.focused and not good.focused
assert "القبض" in box.said[-1][1] and "8..5" in box.said[-1][1]
assert app.reject_bad_weights((("الصرف", good), ("القبض", Entry("")), ("مسترجع", None))) is False
for fn in ("submit_unified_op", "submit_casting_loss_op", "submit_generic_stage_op", "submit_polish_op", "stage_sale_row"):
    code = member(fn)
    first_save = min(x for x in (code.find("push_undo"), code.find("self.post_"), code.find("pending_sale_rows.append")) if x > 0)
    assert 0 < code.index("self.reject_bad_weights(") < first_save, fn
print("✔ وزنٌ مكتوب خطأ (12..5): لا يُرحَّل شيء ويقف المؤشر عليه — في المصنعين والمركبين والكاستنج والتلميع والأقسام المضافة والمبيعات")

# ═══ ٤) الأسماء والشهور ═══
inv = lambda t, n: {"النوع": t, "الاسم": n}
box.answer = True
assert app.confirm_movement_rename(inv("وارد ذهب (عيار 18)", "المصنع"), "") is False
assert app.confirm_movement_rename(inv("وارد ذهب (عيار 18)", "المصنع"), "مورد جديد") is True
assert app.confirm_movement_rename(inv("صرف ذهب", "خالد"), "أحمد") is True
assert app.confirm_movement_rename(inv("صرف ذهب", "خالد"), "سالم") is False and app.confirm_movement_rename(inv("صرف ذهب", "خالد"), "خالدد") is False
assert app.confirm_movement_rename(inv("قيد يومي مدين", "مورد"), "المصنع", {"الاسم": "المصنع"}) is False
app.register_movement_name(inv("وارد ذهب (عيار 18)", "المصنع"), "مورد جديد")
app.register_movement_name(inv("وارد ذهب (عيار 18)", "المصنع"), "مسترجع كاستنج")
assert app.names == [("مورد جديد", "الموردين")]
print("✔ تعديل اسم حركة: لا اسم فارغ، ولا مصنّع إلى مركّب، ولا طرفا قيدٍ باسمٍ واحد — والمورد الجديد يُسجَّل")


class Dialog:
    text = ""
    def __init__(self, **k): pass
    def get_input(self): return Dialog.text


ns["ctk"] = type("C", (), {"CTkInputDialog": Dialog})
app.opened = []
app.update_period_selector = lambda: None
app.on_period_changed = app.opened.append
app.combo_active_period = type("K", (), {"set": lambda s, v: None})()
for text, want in (("2027-01", "2027-01"), ("2027-1", "2027-01"), ("٢٠٢٧-٠٣", "2027-03"), ("2027-13", None), ("2027-00", None), ("abcd-ef", None)):
    app.opened.clear(); Dialog.text = text; before = app.current_display_month
    app.add_new_period_ui()
    assert app.opened == ([want] if want else []), (text, app.opened)
    if not want: assert app.current_display_month == before
print("✔ «شهر جديد»: 2027-13 وما ليس شهراً لا يُقبل")


class Combo:
    def __init__(self, values): self.values, self.sets, self.now = values, 0, ""
    def cget(self, _k): return self.values
    def configure(self, values): self.values, self.sets = values, self.sets + 1
    def get(self): return self.now
    def set(self, v): self.now = v


app.sale_name, app.opening_name = Combo(["المصنع"]), Combo(["المصنع"])
app.sync_name_lists("المبيعات")
assert app.sale_name.values == app.get_supplier_name_values() and app.opening_name.values == ["المصنع"]
app.sync_name_lists(); app.sync_name_lists()
assert app.opening_name.values == app.get_supplier_name_values() and app.sale_name.sets == app.opening_name.sets == 1
nav = member("navigate_to_screen")
assert nav.index("self.sync_name_lists(name)") < nav.index("self.tabview.show(name)")
assert "self.mark_all_screens_dirty()" in member("save_name_to_db") and "الاسم مسجل مسبقاً" in member("add_supplier_dialog")
for fn in ("submit_inbound", "set_opening_balance"):
    code = member(fn); assert code.index("self.push_undo(") < code.index("self.save_name_to_db("), fn
assert "self.refresh_workshop_totals()" in member("recalculate_all") and src.count("self.refresh_workshop_totals()") == 2
print("✔ قوائم الأسماء في كل شاشة = المسجّل الآن، وإجماليات صناديق الخياس صحيحة من أول فتح")

# ═══ ٥) الواجهة ═══
lay = src[src.index("btn_add_period = "):]
assert 'btn_clear_system.pack(side="right", padx=3, after=btn_add_period)' in lay and "CTkButton(period_frame, text=\"⚠️ تصفير البيانات\"" in lay
print("✔ «تصفير البيانات» بعد «شهر جديد» مباشرة")


class Root:
    """نافذةٌ وهمية بمؤقّتاتها"""
    def __init__(self): self.jobs, self.n = {}, 0
    def after(self, ms, fn, *a): self.n += 1; self.jobs[self.n] = (ms, fn, a); return self.n
    def after_cancel(self, j): self.jobs.pop(j, None)
    def update_idletasks(self): pass
    def winfo_id(self): return 1
    def winfo_rootx(self): return 0
    winfo_rooty = winfo_rootx
    def winfo_width(self): return 800
    winfo_height = winfo_width

    def run(self, only=None):
        for j, (ms, fn, a) in sorted(self.jobs.items(), key=lambda x: (x[1][0], x[0])):
            if j in self.jobs and (only is None or ms <= only):
                self.jobs.pop(j); fn(*a)


class Lib:
    """user32/gdi32 وهمية: النوافذ والمقابض المفتوحة"""
    def __init__(self): self.windows, self.handles, self.made, self.blit = set(), 0, 0, 1
    def GetAncestor(self, *a): return 1
    def GetDC(self, _h): self.handles += 1; return 11
    def GetDCEx(self, *a): self.handles += 1; return 15
    def DwmFlush(self): return 0
    def ReleaseDC(self, *a): self.handles -= 1
    def CreateCompatibleDC(self, _h): self.handles += 1; return 12
    def CreateCompatibleBitmap(self, *a): self.handles += 1; return 13
    def DeleteDC(self, _h): self.handles -= 1
    DeleteObject = DeleteDC
    def SelectObject(self, *a): return 14
    def BitBlt(self, *a): return self.blit
    def CreateWindowExW(self, *a): self.made += 1; self.windows.add(self.made); return self.made
    def UpdateLayeredWindow(self, *a): return 1
    def ShowWindow(self, *a): return 1
    def RedrawWindow(self, *a): return 1
    def GdiFlush(self): return 1
    def DestroyWindow(self, h): self.windows.discard(h); return 1


ns2 = {"sys": sys, "log_cloud_error": lambda *a: logged.append(a)}
exec(member("__init__", "ScreenCurtain") and "class ScreenCurtain:\n" + textwrap.indent("\n".join(
    member(m, "ScreenCurtain") for m in ("MAX_MS", "PASSES", "__init__", "_owner", "raise_", "paint_now", "lower", "_finish", "drop")), "    ")
     + "\n    def _load(self): return None", ns2)
import ctypes
wt = type("WT", (), {"POINT": lambda *a: ctypes.c_long(0), "SIZE": lambda *a: ctypes.c_long(0)})


def curtain():
    r, lib = Root(), Lib(); c = ns2["ScreenCurtain"](r); c.api = {"c": ctypes, "wt": wt, "u": lib, "g": lib, "d": lib}; return r, lib, c


r, lib, c = curtain()
c.raise_(); c.raise_()                                 # انتقالٌ داخل انتقال: ستارة واحدة
assert lib.windows == {1} and lib.handles == 0
c.lower(); assert lib.windows == {1}; c.lower(); r.run(0); r.run(0); r.run(0)
assert not lib.windows and c.hwnd is None and not r.jobs, "ارتفعت، ولا مؤقّت باقٍ"
c.raise_(); r.run()                                    # خطأٌ منع إنزالها: المهلة ترفعها
assert not lib.windows and lib.made == 2
c.depth = 0; lib.blit = 0; c.raise_(); c.lower(); r.run()
assert not lib.windows and lib.handles == 0, "تعذّر تصوير النافذة: لا ستارة ولا مقابض باقية"
r, lib, c = curtain(); c.api = None; c.raise_(); c.lower(); assert not r.jobs
# ما يُنهى قبل الرفع (ضبط أعمدة الجداول المؤجَّل): والستارة ما زالت فوق النافذة، وخطؤه لا يُبقيها
r, lib, c = curtain(); seen = []; c.settle = lambda: seen.append(len(lib.windows)); c.raise_(); c.lower(); r.run(0); r.run(0)
assert seen and set(seen) == {1} and not lib.windows
c.settle = lambda: 1 / 0; c.raise_(); c.lower(); r.run(0); r.run(0); assert not lib.windows and logged; logged.clear()
assert "ScreenCurtain(self, self.flush_table_fits)" in member("frozen_redraw") and "due[str(t)] = (t, refit)" in member("fit_columns_to_content")
frozen = member("frozen_redraw")
assert "finally:" in frozen and "curtain.lower()" in frozen and "winfo_viewable()" in frozen
print("✔ الستارة: واحدةٌ مهما تداخلت الانتقالات، تُرفع بعد الرسم، ولا تبقى أبداً (المهلة ترفعها)، ولا مقابض متروكة")

import tkinter as tk
try:
    probe = tk.Tk(); probe.destroy()
except tk.TclError:
    print("✔ (بلا شاشة عرض: اختبار الطبقات الحي يجري حيث توجد شاشة)")
else:
    spec = importlib.util.spec_from_file_location("app_mod", os.path.abspath(TARGET))
    os.environ.update({k: tmp for k in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA")})
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    root = mod.ctk.CTk(); root.geometry("900x600+0+0")
    router = mod.ScreenRouter(root); router.place(x=0, y=0, relwidth=1, relheight=1)
    marks = {}
    for n in ("أ", "ب", "ج"):
        marks[n] = tk.Label(router.add(n), text=n); marks[n].pack()
    root.update()
    unmaps = []
    for n in marks: marks[n].bind("<Unmap>", lambda e, n=n: unmaps.append(n))
    for n in ("أ", "ب", "ج", "أ", "ب"):
        router.show(n); root.update()
        for k, w in router._wrappers.items():
            on = w.winfo_x() == 0 and w.winfo_width() == router.winfo_width()
            off = w.winfo_manager() == "" or w.winfo_x() + w.winfo_width() <= 0
            assert on if k == n else off, (n, k, w.winfo_x())
    assert router.prerender("ج", router.area()) is True
    root.update(); assert router._wrappers["ج"].winfo_x() < -100 and marks["ج"].winfo_ismapped()
    assert unmaps == [], f"أدواتٌ أُخفيت: {unmaps}"
    root.destroy()
    print("✔ التنقل بين الشاشات: كل شاشة كاملة في مكانها أو خارج الحدود — ولا أداة تُخفى ثم تُبنى من جديد")
print("\n✅ 2.17.0 سليم")
