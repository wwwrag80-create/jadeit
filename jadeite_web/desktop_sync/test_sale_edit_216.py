# -*- coding: utf-8 -*-
"""2.16: تعديل فاتورة مبيعات مرحّلة يُعتمد في كل خانة وكل مكان — بالبرنامج نفسه (صنفه الحقيقي) على قاعدةٍ مؤقتة بلا واجهة.

  • الفاتورة المعدّلة = فاتورةٌ أُصدرت من جديد بالقيم نفسها: الحركات، الخزينة وتفصيلها، المواد، الصافي والخياسات، جدول
    «المبيعات الصادرة»، القوالب، التذاكر، سند رقم التشغيل، كشف العميل.
  • خياس بوليش 2 المُرحَّل من «قالب رقم التشغيل» يُعدَّل في حركته (كان يُهمل بصمت)، وصافي القالب يتبع الذهب المبيع.
  • ما لم يُعتمد كاملاً لا يُقال له «تم»: الفاتورة تعود كما كانت.
  • سطر ذهبٍ وسطر ماسٍ في فاتورةٍ واحدة، والماس بلا «الفصوص» — وفاتورةٌ أقدم فيها فصوص تبقى كما سُجّلت.
  • الرابط: كل سطور الفاتورة وكل قيمها تبقى (ولو زادت على 60 سطراً)."""
import importlib.util, io, os, re, sqlite3, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
TMP = tempfile.mkdtemp()
for k in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA"):
    os.environ[k] = TMP
os.chdir(HERE)
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("app216", os.path.join(HERE, TARGET))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
said = []
for n in ("showinfo", "showwarning", "showerror"):
    setattr(mod.messagebox, n, lambda *a, **k: said.append(a))
mod.messagebox.askyesno = lambda *a, **k: True
mod.log_cloud_error = lambda *a, **k: said.append(a)
SUP, M = "زبون الاختبار", "2026-10"
G, D = "ذهب", "الماس"


class App(mod.GoldSystemApp):
    """البرنامج بلا نافذة: قاعدةٌ مؤقتة وكل حساباته ودوالّه الحقيقية"""
    def __init__(self, path):
        self.__dict__["tk"] = None
        self.db_path, self.invoices, self.invoice_counter = path, {}, 0
        self.categories = {"المصنعين": ["أحمد"], "المركبين": ["سالم"], "الموردين": [SUP]}
        self.current_display_month, self.view_only, self.client_can_edit = M, False, True
        self.init_database()

    def __getattr__(self, name):
        raise AttributeError(name)

    def after(self, *a, **k): return None
    after_idle = after_cancel = after

    def recalculate_all(self): self.current_treasury_balance = self.treasury_ledger(M)[2]
    def toast(self, *a, **k): pass
    def update_undo_buttons(self): pass
    def register_operation_period(self, *a, **k): pass
    def check_edit_permission(self, *a, **k): return True
    def check_delete_permission(self, *a, **k): return True
    def get_supplier_name_values_no_mustarja(self): return [SUP]

    def mv(self, typ, w, sn, name=None, row="", **k):
        self.invoice_counter += 1
        r = {"رقم الفاتورة": self.invoice_counter, "التاريخ": f"{M}-03 10:00:00", "الاسم": name or self.SB_NAME, "النوع": typ,
             "الوزن": w, "البيان": "-", "settled_status": "ACTIVE", "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0,
             "set_number": sn, "row_number": row, "period": M}
        r.update(k)
        self.invoices[self.invoice_counter] = r
        assert self.save_invoice_to_db(self.invoice_counter, r) is not False

    def db(self, sql, *a):
        with sqlite3.connect(self.db_path) as c:
            return c.execute(sql, a).fetchall()


count = [0]


def new_app():
    count[0] += 1
    a = App(os.path.join(TMP, f"t{count[0]}.db"))
    # 901: عند المركّب وفي تتبع البوليش؛ 902: طقمٌ مبنيٌّ في القالب وبوليشه 2 مُرحَّل منه (صافيه 18.1)
    a.mv("صرف ذهب", 40.0, "901", "سالم", "1"); a.mv("قبض ذهب", 39.0, "901", "سالم", "1")
    a.set_setting(a.POLISH_BEFORE_PREFIX + "901", "40.70")
    rec = a.sb_new_record("902")
    rec.update(gems=0.5, stones=2.0, stones_pct=30.0, status=a.SB_READY)
    a.sb_save(rec)
    a.mv(a.SB_P2_IN, 21.0, "902"); a.mv(a.SB_P2_OUT, 20.6, "902")
    a.recalculate_all()
    return a


KEYS = ("ذهب", "فصوص", "أحجار", "أحجار بعد الخصم", "الماس", "خياس", "خياس البوليش", "خياس المركب")


def row(sn, no, *vals, kind=None, note=""):
    r = dict(zip(KEYS, [float(v) for v in vals] + [0.0] * (len(KEYS) - len(vals))), set_number=sn, row_number=no, البيان=note)
    if kind:
        r["_kind"] = kind
    return r


def issue(a, no, rows, kind=G):
    dt = f"{M}-10 09:00:00"
    a._undo_open = None
    assert a.post_sale_rows(rows, SUP, dt, no, "", kind=kind) is not None
    a.recalculate_all()
    return (no, dt, SUP, kind)


def rows_of(a, key):
    return {r["set_number"]: r for r in a.sale_rows_for_edit(a.get_sale_invoice_records(key), key[3])}


def nums(r):
    return tuple(round(float(r.get(k) or 0), 2) for k in KEYS)


def edit(a, key, change, kind=None):
    a._undo_open = None
    rows = a.sale_rows_for_edit(a.get_sale_invoice_records(key), key[3])
    rows = change(rows) or rows
    return a.rewrite_sale_invoice(key, rows, SUP, key[1][:10], key[0], "", kind=kind or key[3])


def state(a, key, sets):
    """كل ما يعرضه البرنامج من هذه الفاتورة وما يتأثر بها"""
    a.recalculate_all()
    data = [a.get_invoice_group_data(*g) for g in a.sale_invoice_groups(key)]
    for d in data:
        d.pop("invoice_no")
    return {
        "الحركات": sorted(a.db("SELECT set_number, op_type, weight, before_w, trees_count, settled_status, period, row_number, "
                               "name, note, sale_kind, manual_no FROM invoices")),
        "الخزينة": a.current_treasury_balance,
        "تفصيلها": {k: (d["in"], d["out"], d["balance"]) for k, d in a.treasury_kind_breakdown(M).items()},
        "المواد": (a.get_material_balance("فصوص وأحجار"), a.get_material_balance("الماس")),
        "الصافي": sorted(a.get_sets_net_rows(M)), "الخياسات": a.get_set_khayas_breakdown(M),
        "الصادرة": [{k: v for k, v in g.items() if k not in ("ids", "first_id", "types", "p2_own")}
                    for g in a.get_sale_invoice_groups(M)],
        "القوالب": {s: {k: v for k, v in a.sb_values(s).items() if k != "sale"} for s in sets if a.sb_load(s)},
        "الطباعة": data, "الفاتورة": a.sales_summary_rows(data), "السند": [a.set_voucher_sections(dict(d, invoice_no=1)) for d in data],
        "التذاكر": a.sale_ticket_data(a.sale_invoice_groups(key)), "كشف العميل": a.statement_balance(SUP),
        "التتبع": {s: a.set_track_sale_status(a.set_tracking_values(s), a.sale_polish_by_set().get(s)) for s in sets},
        "المباع": [s for s in sets if a.sb_is_sold(s)]}


# ═══ ١) كل خانةٍ تُعتمد، وتبقى عند الفتح مرة ثانية ═══
a = new_app()
start = [row("901", "1", 38, 1, 3, .9, 0, .4, .7, .31), row("902", "2", 18.1, .5, 2, .6), row("903", "3", 10, .2, 1, .3, 0, .1, .2, .08)]
key = issue(a, "G-1", start)
assert nums(rows_of(a, key)["902"]) == (18.1, .5, 2, .6, 0, .4, 0, 0), "خياس بوليش 2 من القالب ظاهر في خانته"
want = (37.0, 1.5, 4.0, 1.2, 0.0, .9, .55, .33)


def change(rows):
    rows[0].update(zip(KEYS, want), البيان="بيان")


ok, msg = edit(a, key, change)
assert ok, msg
assert nums(rows_of(a, key)["901"]) == want and rows_of(a, key)["901"]["البيان"] == "بيان"
ok, msg = edit(a, key, lambda rows: rows[2].update(ذهب=10.5))
assert ok and nums(rows_of(a, key)["901"]) == want, "تعديل سطرٍ آخر لا يعيد خياساً قديماً"
g = a.get_sale_invoice_groups(M)[0]
assert (g["خياس بوليش 2"], g["خياس البوليش"], g["خياس المركب"], g["خياس"]) == (1.4, .75, .41, 1.0), \
    "«المبيعات الصادرة»: الخياسات الثلاثة (وصندوق بوليش 2 يقرأ ما رُحِّل من المبيعات وحده)"
d = a.get_invoice_group_data("901", key[1], SUP)
sec = a.set_voucher_sections(d)
assert sec["polish"][2] == .55 and sec["net"] == 37 and sec["polish2"] == (43.4, 42.5, .9) and sec["bound"] == 39.7, sec
print("✔ كل خانةٍ تُعدَّل تُعتمد (ومنها الخياسات الثلاثة) وتبقى، وتظهر في الجدول والسند المطبوع")

# ═══ ٢) خياس بوليش 2 المُرحَّل من القالب، وصافي القالب يتبع الذهب المبيع ═══
before = a.current_treasury_balance
moves = lambda: [i["الوزن"] for f in ("p2_before", "p2_after") for i in a.sb_moves_index()["902"][f]]
ok, msg = edit(a, key, lambda rows: rows[1].update(خياس=.75))
assert ok and a.sb_polish2_khayas("902") == .75 and moves() == [21.35, 20.6], (msg, moves())
assert a.get_invoice_group_data("902", key[1], SUP)["khayas"] == .75 and nums(rows_of(a, key)["902"])[5] == .75
assert round(a.current_treasury_balance - before, 2) == -.35, "والخزينة بفرق الخياس"
ok, msg = edit(a, key, lambda rows: rows[1].update(ذهب=19.5, فصوص=.7))
v = a.sb_values("902")
assert ok and (v["net"], v["gems"], v["p2_after"], v["p2_khayas"]) == (19.5, .7, 22.2, .75), v
n = len(a.invoices)
ok, msg = edit(a, key, lambda rows: None)
assert ok and moves() == [22.95, 22.2] and len(a.invoices) == n, "حفظٌ بلا تعديل لا يغيّر شيئاً"
a.set_period_locked(M, True)
snap = a.db("SELECT * FROM invoices ORDER BY 1")
ok, msg = edit(a, key, lambda rows: rows[1].update(خياس=.9))
assert not ok and "مقفلة" in msg and a.db("SELECT * FROM invoices ORDER BY 1") == snap, "فترة مقفلة: يُرفض ولا يتغيّر شيء"
a.set_period_locked(M, False)
print("✔ خياس بوليش 2 من «قالب رقم التشغيل» يُعتمد في حركته والخزينة، وصافي القالب = الذهب المبيع، والمقفل يُرفض")

# ═══ ٣) الفاتورة المعدّلة = فاتورةٌ جديدة بالقيم نفسها، في كل مكان ═══
final = [row("901", "1", 37, 0, 4, 1.2, 0, .9, .55, .33, note="ب"), row("910", "2", 12, 0, 0, 0, 0, .2),
         row("905", "3", 4, 0, 1, 1, .3, kind=D)]
sets = ("901", "902", "903", "905", "910")
a, b = new_app(), new_app()
key = issue(a, "G-1", [start[0], start[2]])


def change(rows):
    rows[0].update(final[0])
    rows[1].update(final[1])                 # 903 ← 910: رقمٌ صُحّح
    return rows + [dict(final[2])]


ok, msg = edit(a, key, change)
assert ok, msg
issue(b, "G-1", [dict(r) for r in final])
A, B = state(a, key, sets), state(b, key, sets)
for k in A:
    assert A[k] == B[k], (k, A[k], B[k])
assert a.sb_load("903") is None, "لا يبقى طقمٌ «جاهز للبيع» برقمٍ كان خطأً"
print(f"✔ الفاتورة المعدّلة = الجديدة في {len(A)} موضعاً: {'، '.join(A)}")

# ═══ ٤) والتراجع يعيدها كما كانت، بقوالبها ═══
step = a.push_undo("تجربة")
a._undo_open = None
a, key = new_app(), None
key = issue(a, "G-1", [start[0], start[1], start[2]])
s0 = (sorted(a.db("SELECT invoice_id, set_number, op_type, weight FROM invoices")), dict(a.db("SELECT key, value FROM settings")))
a._undo_open, a._undo_stack = None, []
ok, msg = edit(a, key, lambda rows: rows[1].update(خياس=.9, ذهب=17.0) or rows[2].update(set_number="911") or None)
assert ok, msg
a.apply_undo_step(a._undo_stack[-1])
a._sb_all_cache = None
assert sorted(a.db("SELECT invoice_id, set_number, op_type, weight FROM invoices")) == s0[0]
now = dict(a.db("SELECT key, value FROM settings"))
assert {k: v for k, v in now.items() if k.startswith(a.SB_PREFIX)} == {k: v for k, v in s0[1].items() if k.startswith(a.SB_PREFIX)}
print("✔ التراجع يعيد الفاتورة وحركتي بوليش 2 والقوالب كما كانت")

# ═══ ٥) ما لم يُعتمد كاملاً: لا «تم»، والفاتورة كما كانت ═══
s0 = sorted(a.db("SELECT * FROM invoices"))
real = App.post_sale_rows
App.post_sale_rows = lambda self, rows, *x, **k: real(self, [dict(r, **{"خياس البوليش": 0.0}) for r in rows], *x, **k)
ok, msg = edit(a, key, lambda rows: rows[0].update({"خياس البوليش": .44}))
App.post_sale_rows = real
assert not ok and "خياس البوليش" in msg and sorted(a.db("SELECT * FROM invoices")) == s0, msg
print("✔ خانةٌ لم تُسجَّل كما طُلبت: يُلغى التعديل كله برسالةٍ تسمّيها — ولا تُعرض «تم»")

# ═══ ٦) الماس بلا فصوص، وسطر ذهبٍ في فاتورة ماس، وفاتورةٌ أقدم بفصوص ═══
assert a.sale_hidden_keys(D) == {"فصوص", "أحجار بعد الخصم"}
dkey = issue(a, "D-1", [row("921", "1", 9, 0, 1.5, 1.5, .4), row("922", "2", 7, .8, 1, 1, .2, 0, 0, -.05)], kind=D)
assert "فصوص" in a.sale_columns_for([row("921", "1", 9, 0, 1.5, 1.5, .4)], D), "الماس بلا عمود الفصوص"
assert "فصوص" not in a.sale_columns_for(list(rows_of(a, dkey).values()), D), "إلا وفي سطرٍ أقدم قيمةٌ لها"
ok, msg = edit(a, dkey, lambda rows: rows + [row("923", "3", 5, .3, 2, .6, kind=G)])
assert ok, msg
ok, msg = edit(a, dkey, lambda rows: rows[0].update(الماس=.7))
R = rows_of(a, dkey)
assert ok and nums(R["923"]) == (5, .3, 2, .6, 0, 0, 0, 0) and R["923"]["_kind"] == G, "سطر الذهب بخصمه وفصوصه في فاتورة ماس"
assert nums(R["921"]) == (9, 0, 1.5, 1.5, .7, 0, 0, 0) and nums(R["922"]) == (7, .8, 1, 1, .2, 0, 0, -.05)
assert len([g for g in a.get_sale_invoice_groups(M) if g["manual_no"] == "D-1"]) == 1, "والفاتورة واحدة"
assert "الفصوص" not in a.sales_summary_columns(D)[0] and "الفصوص" in a.sales_summary_columns(G)[0]
rows = a.sales_summary_rows([a.get_invoice_group_data(*g) for g in a.sale_invoice_groups(dkey)])[0]
assert {"الفصوص", "الأحجار بعد الخصم"} <= set(a.sales_summary_columns(D, rows)[0])
ok, msg = edit(a, dkey, lambda rows: rows[2].update({"أحجار بعد الخصم": 0.0}))
assert ok and nums(rows_of(a, dkey)["923"])[2:4] == (2, 0), "أحجارٌ بنسبة 0% لا تختفي من الفاتورة"
print("✔ الماس بلا الفصوص، ولكل سطرٍ نوعه في الفاتورة الواحدة، والفاتورة الأقدم تبقى كما سُجّلت")

# ═══ ٧) الرابط: كل السطور وكل القيم ═══
cols = a.live_sale_edit_cols(D, list(rows_of(a, dkey).values()))
assert ("الفصوص", "فصوص") in cols and ("النسبة %", "pct") in cols and ("الفصوص", "فصوص") not in a.live_sale_cols(D)


class Live(App):
    def live_run(self, method, *args, force=False, **kw):
        self._undo_open = None
        return getattr(self, method)(*args, **kw), [], []

    def live_url(self, *a, **k): return "/"
    def live_lines(self, lines): return []


a.__class__ = Live
big = issue(a, "G-9", [row(str(1000 + i), str(i), 1 + i / 10) for i in range(1, 71)])
for k, sn, field, value in ((big, "1003", "ذهب", "5.5"), (dkey, "922", "ذهب", "7.9"), (key, "902", "خياس", "0.65")):
    recs = a.get_sale_invoice_records(k)
    was = {s: nums(r) for s, r in rows_of(a, k).items()}
    html = a.live_view_sedit(None, {"id": str(recs[0]["رقم الفاتورة"])})["blocks"][0][1]
    form = dict(re.findall(r'name="([^"]+)"[^>]*? value="([^"]*)"', html))
    names = form["cols"].split(",")
    line = next(m.group(1) for m in (re.fullmatch(r"r(\d+)_%d" % names.index("set_number"), f) for f in form) if m
                and form[m.group(0)] == sn)
    form[f"r{line}_{names.index(field)}"] = value
    res = a.live_do_sale_edit(dict(form, name=SUP, invoice=k[0], date=k[1][:10], note=""))
    assert res["ok"], res
    got = {s: nums(r) for s, r in rows_of(a, k).items()}
    was[sn] = tuple(float(value) if f == field else v for f, v in zip(KEYS, was[sn]))
    assert got == was, (k[0], {s: (was[s], got.get(s)) for s in was if got.get(s) != was[s]})
assert a.sb_polish2_khayas("902") == .65
print("✔ التعديل من الرابط: فاتورةٌ بسبعين سطراً تبقى كاملة، والفصوص الأقدم وخياس القالب يبقيان ويُعدَّلان")

# ═══ ٨) النافذة: لا تستبدل ما سُجّل، ولا تُغلق على تعديلٍ لم يُحفظ، وEnter لا يقف على خانةٍ لا تُكتب ═══
src = io.open(TARGET, encoding="utf-8").read()
ed = src[src.index("    def open_sale_invoice_editor("):src.index("    SALE_ROW_NUM_KEYS =")]
load = ed[ed.index("def check_loaded_assembler(r):"):ed.index('entries["set_number"].bind("<FocusOut>"')]
assert "entries[" not in load and "put(" not in load, "تحميل السطر لا يغيّر خاناته: المصدر يُعرض ومعه زرّه"
assert 'win.protocol("WM_DELETE_WINDOW", close_editor)' in ed and "askyesnocancel" in ed
assert "if has_pending() and selected_idx[\"i\"] != idx and not save_row():" in ed, "حذف سطرٍ لا يمحو تعديل سطرٍ آخر"
nav = src[src.index("    def bind_enter_navigation("):src.index("    def bind_arrow_navigation(")]
assert 'getattr(widgets[j], "typing_locked", False)' in nav
assert "skip=lambda w: w in hidden_widgets" in ed and "row_kind_buttons" in ed
print("✔ النافذة: المسجّل لا يُستبدل، والإغلاق يسأل عمّا لم يُحفظ، وEnter يتخطى المقفل والمخفي، ولكل سطرٍ ذهبٌ أو ماس")

# ═══ (2.17.1) البيان، ونسبة خصمٍ مُسحت أحجارها، ووزنٌ مقيس، واسم العميل والتاريخ ═══
a = new_app()
key = issue(a, "N-1", [row("903", "1", 10, .2, 1, .3, note="بيان السطر")])
back = a.sale_rows_for_edit(a.get_sale_invoice_records(key), G)
head = a.sale_invoice_note_split(back)
assert head == "بيان السطر" and a.sale_row_note_shown(back[0], head) == "بيان السطر", "البيان المسجّل يظهر في خانة السطر"
kept = a.sale_row_note_take(dict(back[0]), "بيان السطر", "بيان السطر", False)
assert kept["البيان"] == "" and a.SALE_ROW_NOTE_BLANK not in kept, "تُرك كما ظهر: يتبع بيان الفاتورة"
gone = a.sale_row_note_take(dict(back[0]), "", "بيان السطر", False)
a._undo_open = None
ok, msg = a.rewrite_sale_invoice(key, [gone], SUP, key[1][:10], "N-1", head, kind=G)
assert ok and not [n for (n,) in a.db("SELECT note FROM invoices WHERE manual_no = 'N-1'") if "بيان" in n], "مسح بيان السطر يُعتمد"
new = a.sale_row_note_take(a.sale_rows_for_edit(a.get_sale_invoice_records(key), G)[0], "غيره", "", False)
a._undo_open = None
assert a.rewrite_sale_invoice(key, [new], SUP, key[1][:10], "N-1", "", kind=G)[0] and rows_of(a, key)["903"]["البيان"] == "غيره"
# بين سطرين: يُمسح بيان أحدهما ويبقى بيان الآخر
key2 = issue(a, "N-2", [row("904", "1", 5, note="أ"), row("905", "2", 6, note="أ")])
two = a.sale_rows_for_edit(a.get_sale_invoice_records(key2), G); h2 = a.sale_invoice_note_split(two)
a.sale_row_note_take(two[0], "", "أ", False); a._undo_open = None
assert a.rewrite_sale_invoice(key2, two, SUP, key2[1][:10], "N-2", h2, kind=G)[0]
assert {k: r["البيان"] for k, r in rows_of(a, key2).items()} == {"904": "", "905": "أ"}
assert {a.sale_invoice_note_split([{"البيان": x} for x in names]) for names in (["ب", "أ"],) for _ in range(20)} == {"ب"}, "عند التساوي: بيان أول سطر دائماً"
assert "old_note = max(row_notes, key=row_notes.count)" in io.open(TARGET, encoding="utf-8").read()
print("✔ بيان السطر: يظهر في خانته كما سُجّل، ويُغيَّر ويُمسح ويبقى بيان غيره")
key = issue(a, "S-1", [row("906", "1", 10, 0, 2, .6)])
assert a.sb_load("906")["stones_pct"] == 30.0
assert edit(a, key, lambda rows: rows[0].update({"أحجار": 0.0, "أحجار بعد الخصم": 0.0}))[0]
assert a.sb_load("906")["stones"] is None and a.sb_load("906")["stones_pct"] is None
print("✔ أحجارٌ مُسحت: لا تبقى نسبة خصمها في القالب والسند")
a = new_app()
key = issue(a, "W-1", [row("902", "1", 18.1, .5, 2, .6)])
weigh = lambda: [i["الوزن"] for f in ("p2_before", "p2_after") for i in a.sb_moves_index()["902"][f]]
assert a.sb_values("902")["net"] == 18.1 and weigh() == [21.0, 20.6]
assert edit(a, key, lambda rows: rows[0].update({"أحجار": 3.0, "أحجار بعد الخصم": .9}))[0] and weigh() == [21.0, 20.6], "إضافة أحجار لا تغيّر وزناً مقيساً"
assert edit(a, key, lambda rows: rows[0].update({"أحجار": 2.0, "أحجار بعد الخصم": .6}))[0] and a.sb_values("902")["net"] == 18.1
assert edit(a, key, lambda rows: rows[0].update({"ذهب": 18.5}))[0] and a.sb_values("902")["net"] == 18.5, "وتعديل الذهب نفسه يتبعه الصافي"
print("✔ الوزن المقيس في القالب لا يتغيّر إلا مع تعديل الذهب نفسه")
a = new_app()
a.get_supplier_name_values_no_mustarja = lambda: [SUP, "عميلٌ آخر"]
key = issue(a, "C-1", [row("907", "1", 10, .2, 1, .3), row("902", "2", 18.1, .5, 2, .6)])
rec = a.sb_load("902"); rec["customer"] = "كُتب في القالب"; a.sb_save(rec)
a._undo_open = None
assert a.rewrite_sale_invoice(key, a.sale_rows_for_edit(a.get_sale_invoice_records(key), G), "عميلٌ آخر", f"{M}-12", "C-1", "", kind=G)[0]
data = a.get_invoice_group_data("907", f"{M}-12 09:00:00", "عميلٌ آخر")
assert a.set_voucher_sections(data)["name"] == a.sb_load("907")["customer"] == "عميلٌ آخر" and a.sb_load("902")["customer"] == "كُتب في القالب"
assert {str(m["at"])[:10] for m in a.sb_load("907")["kind_marks"].values()} == {f"{M}-12"} and a.sb_load("907")["date"] == f"{M}-12"
print("✔ تغيير اسم العميل أو التاريخ في الفاتورة يظهر في السند والقالب — وما كُتب في القالب بيد المستخدم يبقى")

print("\n✅ تعديل الفاتورة المرحّلة يُعتمد في كل خانة وكل مكان")
