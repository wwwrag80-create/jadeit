# (2.17.2) نوافذ تعديل الوارد والقيد اليومي والرصيد الافتتاحي = تسجيلها من البداية (_edits.py)
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))


# ═══ الوارد ═══
def inbound(no="1", sup="المصنع", acc=None, kind="ذهب", w="100", carat="21", note="دفعة", day=5):
    goto("الوارد"); pick(app.in_type, kind); fill(app.in_date, DAY(day)); fill(app.in_invoice_num, no); app.in_supplier.set(sup)
    fill(app.in_weight, w)
    if kind == "ذهب": fill(app.in_carat, carat)
    fill(app.in_note, note); pick(app.in_to_account, acc or app.INBOUND_DEFAULT_ACCOUNT); app.submit_inbound()


def ed_in(posted):
    goto("الوارد"); select(app.tree_in, str(posted[0]["رقم الفاتورة"])); app.edit_selected_inout_row()


IN = day_enter(inbound)
base = dict(no="1", sup="المصنع", kind="ذهب", w="100", carat="21", note="دفعة", day=DAY(5))
rec = app.get_box_recovery_name("الكاستنج")
sweep("وارد ذهب", IN, base, {"التاريخ": ("day", DAY(7)), "رقم الفاتورة": ("no", "77"), "الاسم": ("sup", "مورد جديد"), "الوزن": ("w", "55.5"),
                             "العيار": ("carat", "18"), "البيان": ("note", "بيانٌ آخر"), "إلى حساب": ("acc", rec)}, window(ed_in))
for kind in ("الماس", "فصوص وأحجار"):
    same(f"وارد ذهب ← {kind}", IN, base, {"النوع": ("kind", kind), "الوزن": ("w", "3.25")}, window(ed_in))
    sweep(f"وارد {kind}", IN, dict(base, kind=kind, w="9"), {"التاريخ": ("day", DAY(8)), "رقم الفاتورة": ("no", "78"), "الاسم": ("sup", "مورد أ"),
          "الوزن": ("w", "8.75"), "البيان": ("note", "")}, window(ed_in))
same("وارد ألماس ← ذهب بعياره", IN, dict(base, kind="الماس", w="9"), {"النوع": ("kind", "ذهب"), "العيار": ("carat", "24")}, window(ed_in))
sweep("وارد مسترجع", IN, dict(base, acc=rec), {"الاسم": ("sup", "مورد أ"), "البيان": ("note", "ملاحظة"), "الوزن": ("w", "4"),
                                                "إلى حساب": ("acc", app.INBOUND_DEFAULT_ACCOUNT)}, window(ed_in))


# ═══ القيد اليومي ═══
def journal(a="حساب الخزينة", b="مورد أ", v="25.5", note="سداد", day=5):
    goto("القيود اليومية"); fill(app.je_date, DAY(day)); app.je_from_name.set(a); app.je_to_name.set(b); fill(app.je_amount, v)
    fill(app.je_note, note); app.submit_journal_entry()


for leg in (0, 1):                               # من طرفه المدين، ومن طرفه الدائن
    sweep(f"قيد يومي (من طرفه {'المدين' if not leg else 'الدائن'})", day_enter(journal), dict(a="حساب الخزينة", b="مورد أ", v="25.5", note="سداد", day=DAY(5)),
          {"التاريخ": ("day", DAY(9)), "من حساب (مدين)": ("a", "المصنع"), "إلى حساب (دائن)": ("b", "مورد جديد"), "القيمة": ("v", "31"),
           "البيان": ("note", "تصحيح")}, window(lambda p, leg=leg: app.open_edit_invoice_ui(p[leg]["رقم الفاتورة"])))


# ═══ الرصيد الافتتاحي ═══
def opening(name="المصنع", kind="ذهب", w="1000", carat="18"):
    goto("الرصيد الافتتاحي"); app.opening_name.set(name); pick(app.opening_type, kind)
    fill(app.entry_opening, w)
    if kind == "ذهب": fill(app.opening_carat, carat)
    app.set_opening_balance()


def ed_open(posted):
    goto("الرصيد الافتتاحي"); select(app.opening_tree, str(posted[0]["رقم الفاتورة"])); app.edit_selected_opening_row()


sweep("رصيد افتتاحي", opening, dict(name="المصنع", kind="ذهب", w="1000", carat="18"), {"الاسم": ("name", "مورد أ"), "الوزن": ("w", "900"),
      "العيار": ("carat", "21")}, window(ed_open))
def ed_je(posted):
    goto("القيود اليومية"); select(app.je_tree, str(posted[0]["رقم الفاتورة"])); app.edit_selected_journal_row()


same("قيد يومي من زر شاشته", day_enter(journal), dict(a="حساب الخزينة", b="مورد أ", v="25.5", note="سداد", day=DAY(5)),
     {"القيمة": ("v", "40"), "إلى حساب (دائن)": ("b", "المصنع")}, window(ed_je))
same("رصيد افتتاحي: ذهب ← ألماس", opening, dict(name="المصنع", kind="ذهب", w="1000", carat="18"), {"النوع": ("kind", "الماس")}, window(ed_open))
