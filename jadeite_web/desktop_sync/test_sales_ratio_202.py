# -*- coding: utf-8 -*-
"""2.02:
  • نسبة خصم الأحجار ثابتة: لا تُكتب يدوياً — تُختار بالنقر من النسب (الأحدث أولاً) أو «➕ إضافة نسبة…»، ولا يغيّرها شيءٌ
    وحده (كانت تصير نسبة قالب رقم التشغيل، مثل 40.5%)؛ و«الأحجار بعد الخصم» = الأحجار × النسبة، خانةٌ لا تُكتب.
  • تعديل فاتورة مرحّلة: نسبة كل سطر كما سُجّلت وتُغيَّر بالنقر، و«كم التعديل» لكل سطر وللإجماليات قبل الحفظ.
  • الرابط في الخلفية: الطاقة تُراجع وتُعاد كل ١٥ دقيقة، ومهمة إيقاظٍ يتقدّم موعدها فتوقظ الجهاز إن نام (على الشاحن).
  • البحث عن طقم: القالب واسم المصنّع في شريط «التصنيع»، وهل خرج مبيعات (الفاتورة، ورقم الصف في الدفعة، والبيان)."""
import ast, datetime, io, os, sys, tempfile, textwrap, types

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


def module_src(name):
    node = next(n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets)))
    return "\n".join(lines[node.lineno - 1:node.end_lineno])


def flat(text):
    return " ".join(text.split())


SETTINGS = {}
ns = {"json": __import__("json"), "datetime": datetime, "SALE_READ_STATUSES": ("ACTIVE", "SETTLED_INOUT", "MEMO"),
      "SETTINGS": SETTINGS,
      "KHAYAS_MARK_POLISH": 7.0, "KHAYAS_MARK_ASSEMBLER": 5.0, "KHAYAS_MARK_NET": 9.0}
for fn in ("sale_standing_weight", "sale_bound_weight"):
    exec(module_src(fn), ns)
MEMBERS = ("ADD_PCT_LABEL", "RECENT_PCTS_SETTING", "pct_text", "recent_discount_pcts", "discount_pct_choices",
           "note_recent_pct", "discount_pct_menu", "sale_row_pct", "SALE_CHANGE_FIELDS", "SALE_EDIT_FIELDS", "sale_value_present", "sale_row_changes",
           "sale_change_text", "sale_invoice_changes", "sale_rows_totals", "SALE_TOTAL_LABELS", "sale_changes_brief",
           "sale_edit_summary", "SALE_ROW_NOTE_BLANK", "_SET_DIGITS", "normalize_set_number", "inv_period", "ASSEMBLER_KHAYAS_STATUSES",
           "SALE_TYPES", "set_worker_groups", "set_worker_index", "set_manufacturer_names", "set_sale_info", "set_sale_lines",
           "get_invoice_group_data", "SALE_NOTE_SEP", "sale_note_of", "SALE_ROW_NUM_KEYS", "sale_rows_from_form",
           "next_free_sale_row_number", "SALE_KIND_GOLD", "SALE_KIND_DIAMOND", "SALE_KIND_DERIVED",
           "sale_row_kind_apply")
exec("class App:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in MEMBERS) + '''

    def __init__(self):
        self.invoices, self.categories = {}, {"المصنعين": ["أحمد الصائغ", "سالم"]}

    def get_setting(self, key, default=None):
        return SETTINGS.get(key, default)

    def set_setting(self, key, value):
        SETTINGS[key] = value

    def get_discount_percentages(self):
        return ["30", "40", "25"]

    def get_last_discount_percentage(self):
        return "30"

    def sb_polish2_khayas(self, sn):
        return None

    SALE_ROW_P2, SALE_ROW_KIND = "_p2", "_kind"

    def sale_hidden_keys(self, kind=None):
        return ("الماس",) if kind == "ذهب" else ("أحجار بعد الخصم",)
''', ns)
App = ns["App"]
a = App()

# ═══ ١) النسبة: نصٌّ واحد، والأحدث أولاً، ولا نسبة غير محفوظة في القائمة ═══
P = a.pct_text
assert (P("40%"), P("40.50"), P(" ٤٠ "), P(40.0), P("abc"), P(120), P(None)) == ("40", "40.5", "40", "40", "", "", "")
assert a.discount_pct_choices() == ["30", "40", "25"], "بلا استخدام: ترتيب الحفظ"
a.note_recent_pct("25%")
a.note_recent_pct("40")
SETTINGS[a.RECENT_PCTS_SETTING] = SETTINGS[a.RECENT_PCTS_SETTING].replace('["40"', '["33", "40"')   # 33 غير محفوظة
assert a.discount_pct_choices() == ["40", "25", "30"], a.discount_pct_choices()
assert a.discount_pct_menu() == ["40%", "25%", "30%", "➕ إضافة نسبة…"], "النقر يعرض النسب الأخيرة ثم «إضافة نسبة»"
SETTINGS[a.RECENT_PCTS_SETTING] = "عبث"
assert a.discount_pct_choices() == ["30", "40", "25"], "إعدادٌ تالف لا يكسر القائمة"
print("✔ النسبة تُختار بالنقر من النسب المحفوظة (الأحدث أولاً) ثم «➕ إضافة نسبة…» — ولا تُكتب")

# ═══ ٢) نسبة كل سطر كما سُجّل ═══
assert a.sale_row_pct({"أحجار": 2.47, "أحجار بعد الخصم": 0.99}) == "40", "2.47 × 40% = 0.988 ≈ 0.99: النسبة 40 لا 40.08"
assert a.sale_row_pct({"أحجار": 3, "أحجار بعد الخصم": 0.9}) == "30"
assert a.sale_row_pct({"أحجار": 4, "أحجار بعد الخصم": 0.81}) == "20.25", "نسبةٌ ليست في القائمة تظهر كما هي"
assert a.sale_row_pct({"أحجار": 0, "أحجار بعد الخصم": 0}) == "" and a.sale_row_pct({}) == ""
print("✔ نسبة كل سطر كما سُجّلت (النسبة المحفوظة التي تعطي «بعد الخصم» نفسه بالتقريب، وإلا القسمة نفسها)")

# ═══ ٣) «كم التعديل» في فاتورة مرحّلة ═══
old = [{"row_number": "1", "set_number": "77001", "ذهب": 30.0, "أحجار": 10.0, "أحجار بعد الخصم": 4.0, "البيان": ""},
       {"row_number": "2", "set_number": "77002", "ذهب": 20.0, "أحجار": 0.0, "أحجار بعد الخصم": 0.0, "البيان": ""}]
new = [{"row_number": "1", "set_number": "77001", "ذهب": 30.5, "أحجار": 10.0, "أحجار بعد الخصم": 3.0, "البيان": ""},
       {"row_number": "3", "set_number": "77003", "ذهب": 5.0, "أحجار": 2.0, "أحجار بعد الخصم": 0.8, "البيان": "خاص"}]
ch = a.sale_invoice_changes(old, new)
assert [(w, r["set_number"]) for w, r, _c in ch] == [("changed", "77001"), ("added", "77003"), ("removed", "77002")]
assert ch[0][2] == [("الذهب", 30.0, 30.5), ("النسبة", "40", "30"), ("بعد الخصم", 4.0, 3.0)], ch[0][2]
texts = [a.sale_change_text(*c) for c in ch[0][2]]
assert texts == ["الذهب: كان 30 صار 30.5 (+0.50)", "النسبة: كانت 40% صارت 30%", "بعد الخصم: كان 4 صار 3 (-1.00)"], texts
assert a.sale_invoice_changes(old, [dict(r) for r in old]) == [], "لا تعديل ← لا شيء"
summary = a.sale_edit_summary(old, new, ("S-1", "2026-11-01", "زبون", "", "ذهب"), ("S-1", "2026-11-02", "زبون", "", "ذهب"))
assert summary[0] == "• التاريخ: كان «2026-11-01» صار «2026-11-02»", summary
assert "✏️ السطر 1 (77001): " + "، ".join(texts) in summary
assert "➕ أُضيف السطر 3 (77003): الذهب 5، الأحجار 2 بنسبة 40%" in summary and "🗑️ حُذف السطر 2 (77002)" in summary
assert "الإجماليات:" in summary and "   الذهب: كان 50.00 صار 35.50 (-14.50)" in summary
assert "   الوزن المقيد: كان 54.00 صار 39.30 (-14.70)" in summary, summary
brief = a.sale_changes_brief(old, new)
assert brief.startswith("✏️ التعديل حتى الآن — السطور: 1 معدّل، 1 مضاف، 1 محذوف") and "الوزن المقيد: كان 54.00" in brief
assert a.sale_changes_brief(old, old) == "لا تعديل بعد على سطور الفاتورة"
assert a.sale_edit_summary(old, old, ("S-1",) * 5, ("S-1",) * 5) == ["لا تغيير في الفاتورة"]
print("✔ تعديل الفاتورة المرحّلة: لكل سطرٍ ما تغيّر (كان/صار والفرق)، والنسبة كانت وصارت، والمضاف والمحذوف، "
      "والإجماليات — فوق الجدول وقبل الحفظ")

# ═══ ٤) سطور الرابط: «النسبة %» من النسب المحفوظة، و«بعد الخصم» محسوبة ═══
rows, err = a.sale_rows_from_form([{"set_number": "1", "ذهب": "10", "أحجار": "5", "pct": "40"},
                                   {"set_number": "2", "ذهب": "10", "أحجار": "5", "pct": ""}], "ذهب")
assert err is None and [r["أحجار بعد الخصم"] for r in rows] == [2.0, 1.5], (rows, err)
assert a.sale_rows_from_form([{"set_number": "1", "أحجار": "5", "pct": "33"}], "ذهب")[1] == \
    "السطر (1): النسبة (33) ليست من النسب المحفوظة"
rows, err = a.sale_rows_from_form([{"set_number": "1", "أحجار": "5", "pct": "33"}], "ذهب", allowed_pcts={"33"})
assert err is None and rows[0]["أحجار بعد الخصم"] == 1.65, "نسبة السطر كما سُجّلت تُقبل في صفحة تعديله"
rows, err = a.sale_rows_from_form([{"set_number": "1", "أحجار": "5", "الماس": "1"}], "الماس")
assert err is None and rows[0]["أحجار بعد الخصم"] == 5.0, "الماس: بلا نسبة (الأحجار كاملة)"
print("✔ الرابط: «النسبة %» من النسب المحفوظة وحدها (ونسبة السطر كما سُجّلت في تعديله)، وبعد الخصم محسوبة")

# ═══ ٥) البحث عن طقم: المصنّع، وهل خرج مبيعات ═══
n = [0]


def add(name, typ, w, sn, row="", dt="2026-11-01 10:00:00", status="ACTIVE", **extra):
    n[0] += 1
    a.invoices[n[0]] = dict({"رقم الفاتورة": n[0], "الاسم": name, "النوع": typ, "الوزن": w, "set_number": sn,
                             "row_number": row, "التاريخ": dt, "settled_status": status}, **extra)


add("أحمد الصائغ", "صرف ذهب", 50.0, "", row="5")
add("أحمد الصائغ", "قبض ذهب", 20.0, "77001", row="5")
add("أحمد الصائغ", "قبض ذهب", 25.0, "77002", row="5")          # الرقم الثاني في الصف نفسه
add("سالم", "قبض ذهب", 10.0, "77009", row="2")
assert a.set_manufacturer_names("77002") == "أحمد الصائغ", "الصف الذي في أيٍّ من حركاته الرقم (لا أول حركةٍ وحدها)"
assert a.set_manufacturer_names("77001") == "أحمد الصائغ" and a.set_manufacturer_names("77555") == ""
assert a.sale_note_of("مبيعات — دفعة رمضان") == "دفعة رمضان"
assert a.set_sale_info("77002") is None and a.set_sale_lines("77002") == [("المبيعات", "لم يخرج مبيعات بعد")]
add("زبون الماس", "مبيعات ذهب", 30.0, "77002", row="3", dt="2026-11-05 09:00:00", **{
    "رقم الفاتورة اليدوي": "D-5", "البيان": "مبيعات — دفعة رمضان", "sale_kind": "ذهب"})
add("زبون الماس", "مبيعات فصوص وأحجار", 4.0, "77002", row="3", dt="2026-11-05 09:00:00", trees_count=3.0,
    **{"قبل": 10.0, "رقم الفاتورة اليدوي": "D-5", "البيان": "مبيعات — دفعة رمضان"})
add("زبون آخر", "مبيعات ذهب", 9.0, "77002", row="1", dt="2026-10-01 09:00:00", status="DELETED",
    **{"رقم الفاتورة اليدوي": "OLD"})
info = a.set_sale_info("٧٧٠٠٢")
assert info == {"invoice": "D-5", "date": "2026-11-05", "name": "زبون الماس", "row": "3", "note": "دفعة رمضان",
                "kind": "ذهب", "bound": 34.0, "count": 1}, info
lines_ = a.set_sale_lines("77002")
assert lines_[0] == ("المبيعات", "🧾 خرج مبيعات") and ("رقم الصف في الدفعة", "3") in lines_
assert ("البيان (المرجع)", "دفعة رمضان") in lines_ and ("فاتورة المبيعات", "D-5") in lines_
assert ("الوزن المقيد المباع", "34.00") in lines_
print("✔ البحث عن طقم: المصنّع الذي اشتغل عليه، وهل خرج مبيعات — فاتورته وتاريخها وعميلها ورقم صفّه في الدفعة "
      "وبيانها (المرجع) والمقيد المباع (والمحذوف لا يُعدّ)")

summary_src = member("set_number_summary")
assert "rows += self.set_sale_lines(key)" in summary_src and 'rows.append(("المصنّع", mfg))' in summary_src
assert "self.sb_stage_sale_band(panel, key)" in member("sb_refresh_stages")
spec = member("sb_paper_spec")
assert '("p08", "p04", "mfg_khayas"), "mfg_name")' in spec and 'calc(name_key, lx0, top, half_x, top + r, 11.5, fill="green")' in spec
assert 'self.sb_put("mfg_name", self.set_manufacturer_names(key))' in src
assert 'out["mfg_name"] = (self.set_manufacturer_names(key), None)' in src, "والرابط"
assert 'sec.get("mfg_name", "")' in member("draw_set_voucher_page"), "والسند المطبوع"
gs = member("global_search")
assert "out = out[:self.SEARCH_LIMIT]" in gs and gs.index("out = out[:self.SEARCH_LIMIT]") < gs.index("def sold(sn):"), \
    "حال البيع للنتائج الظاهرة وحدها (مرورٌ واحد)"
print("✔ القالب: اسم المصنّع في شريط «التصنيع» (الشاشة والرابط والسند)، ولوحة المراحل وبيانات الرقم بالمبيعات")

# ═══ ٦) النسبة لا تُكتب ولا تتغيّر وحدها ═══
build = member("build_sales_tab")
assert "self.sale_discount_pct = self.make_discount_pct_picker(pct_row" in build
assert "self.lock_entry_typing(self.sale_stones_discount)" in build
assert "sale_discount_pct.bind(" not in build and "open_add_discount_pct_dialog" not in build, "لا كتابة ولا زرّ منفصل"
auto = member("autofill_sale_from_build")
assert "pct_box.set(" not in auto and "self._auto_compute_stones_discount()" in auto, "القالب لا يغيّر النسبة (كان 40.5%)"
stage = member("stage_sale_row")
assert "round(stones_v * self.sale_discount_ratio(), 2)" in stage and "remember_discount_pct" not in stage
picker = member("make_discount_pct_picker")
assert 'state="readonly"' in picker and 'box._entry.bind("<Button-1>", open_menu)' in picker and "self.ADD_PCT_LABEL" in picker
assert 'box._canvas.tag_bind(tag, "<Button-1>", open_menu)' in picker and "box.configure(values=self.discount_pct_menu())" in picker
lock = member("lock_entry_typing")
assert 'inner.bind("<Key>", block, add="+")' in lock and '"<<Paste>>"' in lock
edit_row = member("edit_pending_sale_row")
assert 'self.lock_entry_typing(entries["أحجار بعد الخصم"])' in edit_row and "make_discount_pct_picker" in edit_row
assert 'new_row["أحجار بعد الخصم"] = disc_value()' in edit_row
ed = member("open_sale_invoice_editor")
assert "self.sale_edit_summary(" in ed and '"تأكيد الحفظ — كم التعديل"' in ed and "self.sale_changes_brief(" in ed
assert '"النسبة", "الأحجار بعد الخصم"' in ed and '"البيان", "التعديل")' in ed
assert "make_discount_pct_picker(fields_row" in ed
assert "allowed = self.discount_pct_choices()" in member("live_sale_post")
assert '("النسبة %", "pct") if k == "أحجار بعد الخصم"' in member("live_sale_cols")


class Lockable:
    """خانة مزيّفة: ما يُربط بها"""
    def __init__(self):
        self.binds = {}

    def bind(self, seq, fn, add=None):
        self.binds.setdefault(seq, []).append(fn)

    def configure(self, **k):
        pass


lns = {"UI": {"surface_alt": "#eee"}}
exec("class L:\n" + textwrap.indent(member("_NAV_KEYSYMS") + "\n" + member("lock_entry_typing"), "    "), lns)
ent = Lockable()
lns["L"]().lock_entry_typing(ent)
key = ent.binds["<Key>"][0]
ev = lambda sym, state=0: types.SimpleNamespace(keysym=sym, state=state)
assert key(ev("5")) == "break" and key(ev("BackSpace")) == "break" and key(ev("Delete")) == "break"
assert key(ev("v", 0x4)) == "break", "لا لصق بـ Ctrl+V"
assert key(ev("Return")) is None and key(ev("Tab")) is None and key(ev("Left")) is None and key(ev("c", 0x4)) is None
assert ent.binds["<<Paste>>"][0](None) == "break" and getattr(ent, "typing_locked", False)
print("✔ خانة النسبة للقراءة فقط (النقر يفتح القائمة)، و«بعد الخصم» لا تُكتب ولا تُلصق في الشاشة ونافذتي التعديل، "
      "وقالب رقم التشغيل لا يغيّر النسبة")

# ═══ ٧) الرابط في الخلفية ═══
CALLS = []
wenv = {"sys": types.SimpleNamespace(platform="win32"), "datetime": datetime, "os": os,
        "live_run_capture": lambda cmd, timeout=30, env=None: (CALLS.append(cmd), (0, ""))[1]}
for fn in ("LIVE_WAKE_TASK", "LIVE_WAKE_AFTER_MIN", "live_wake_task_xml", "live_wake_arm", "live_wake_disarm",
           "_PWR_AC_EXTRAS", "live_power_extras_cmds"):
    exec(module_src(fn), wenv)
xml = wenv["live_wake_task_xml"](datetime.datetime(2026, 12, 1, 10, 5, 0))
for need in ("<StartBoundary>2026-12-01T10:05:00</StartBoundary>", "<WakeToRun>true</WakeToRun>",
             "<DisallowStartIfOnBatteries>true</DisallowStartIfOnBatteries>", "<Command>cmd.exe</Command>",
             "<Arguments>/c exit 0</Arguments>", "<LogonType>InteractiveToken</LogonType>"):
    assert need in xml, need
import xml.dom.minidom as _md
_md.parseString(xml.replace('encoding="UTF-16"', 'encoding="UTF-8"').encode("utf-8"))
tmp = tempfile.mkdtemp()
assert wenv["live_wake_arm"](now=datetime.datetime(2026, 12, 1, 10, 0, 0), folder=tmp) is True
path = os.path.join(tmp, "jadeite_link_wake.xml")
assert CALLS[-1] == ["schtasks", "/Create", "/TN", "JadeiteLinkWake", "/XML", path, "/F"]
body = io.open(path, encoding="utf-16").read()
assert "<StartBoundary>2026-12-01T10:10:00</StartBoundary>" in body and io.open(path, "rb").read()[:2] == b"\xff\xfe", \
    "بعد ١٠ دقائق، وبترميز UTF-16 كما تقبله جدولة المهام"
wenv["live_wake_disarm"]()
assert CALLS[-1] == ["schtasks", "/Delete", "/TN", "JadeiteLinkWake", "/F"]
linux = dict(wenv, sys=types.SimpleNamespace(platform="linux"))
exec(module_src("live_wake_arm"), linux)
assert linux["live_wake_arm"]() is False
extras = wenv["live_power_extras_cmds"]()
assert ["powercfg", "/setacvalueindex", "SCHEME_CURRENT", "SUB_SLEEP", "bd3b718a-0680-4d9d-8ab2-e1d2b4ac806d", "1"] \
    in extras and extras[-1] == ["powercfg", "/setactive", "SCHEME_CURRENT"], "مؤقتات الإيقاظ على الشاحن وحده"
assert not any("/setdcvalueindex" in c for c in extras), "ولا إيقاظ على البطارية"
assert "cmds += live_power_extras_cmds()" in module_src("live_power_fix")
assert "live_wake_disarm()" in member("on_app_closing")
tick = member("live_auto_tick")
assert "self.live_power_auto()" in tick and "live_wake_arm" not in tick, "(2.06) لا إيقاظ: الجهاز طبيعي"
assert '= "live_awake_notice_v' in member("LIVE_AWAKE_NOTICE_PREF"), "نافذة «السماح» مرةً أخرى بما أُضيف"
assert member("live_awake_notice").rstrip().endswith("return None"), "(2.07.3) النافذة أُلغيت"
print("✔ الرابط في الخلفية: الطاقة تُراجع كل ١٥ دقيقة بلا إذن، ومهمة إيقاظ يتقدّم موعدها (UTF-16، على الشاحن وحده) "
      "وتُحذف بإغلاق البرنامج")
print("\n✅ 2.02: النسبة الثابتة، وكم التعديل، والرابط في الخلفية، والبحث عن الطقم سليمة")
