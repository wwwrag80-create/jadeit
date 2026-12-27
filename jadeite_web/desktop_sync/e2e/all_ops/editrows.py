# (2.17.2) نافذة تعديل صف المصنّع والمركّب، وحركته من كشف الحساب = تسجيلها من البداية (_edits.py)
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))


# ═══ المصنعون والمركبون ═══
def worker(cat):
    def go(name="أحمد", day=5, note="", kind="عام", sarf_kind="ذهب", set="", row=None, **vals):
        goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name)); fill(app.op_date, DAY(day))
        app.selected_qabd_type = kind; app.selected_sarf_type = "ذهب"
        got = {"رقم التشغيل": set, **{k.replace("_", " "): v for k, v in vals.items() if v != ""}}
        if row and "رقم الصف" in app.current_win_entries: got["رقم الصف"] = row
        for k, v in got.items():
            if k in ("صرف لحام", "صرف واير", "صرف شجر"): continue
            fill(app.current_win_entries[k], v)
        fill(app.op_note, note); app.submit_unified_op()
        for k in ("صرف لحام", "صرف واير", "صرف شجر"):                    # كل نوع صرفٍ يُرحَّل وحده إلى الصف نفسه
            if got.get(k):
                app.selected_sarf_type = k.split()[1]; fill(app.current_win_entries["رقم التشغيل"], set)
                fill(app.current_win_entries["صرف ذهب"], got[k]); fill(app.op_note, note); app.submit_unified_op()
    return day_enter(go)


def ed_row(cat):
    def go(posted):
        goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(posted[0]["الاسم"])); app.refresh_op_ledger_table()
        t = app.op_ledger_tree
        select(t, next(i for i in t.get_children("") if str(app.op_ledger_group_map.get(i)) == str(posted[0]["row_number"])))
        app.op_ledger_edit_selected()
    return window(go)


m0 = dict(name="أحمد", day=DAY(5), note="أول", kind="عام", set="11", صرف_ذهب="100", قبض_ذهب="60")
sweep("مصنّع", worker("المصنعين"), m0, {
    "الاسم": ("name", "خالد"), "رقم التشغيل": ("set", "12"), "صرف": ("صرف_ذهب", "101.5"), "صرف/لحام": ("صرف_لحام", "2"),
    "صرف/واير": ("صرف_واير", "3"), "صرف/شجر": ("صرف_شجر", "4"), "قبض/كسر": ("قبض_ذهب", "59"), "نوع القبض": ("kind", "زركون"),
    "قبض/٨": ("المفنش_٨_بالالف", "10"), "قبض/٤": ("المفنش_٤_بالالف", "11"), "قبض/سلاسل": ("قبض_سلاسل", "5"), "بوليش": ("البوليش", "0.5"),
    "الليز": ("الليز", "0.4"), "سلك راجع": ("السلك_الراجع", "1.5"), "العيار بعد الفحص": ("العيار_بعد_الفحص", "740"),
    "التاريخ": ("day", DAY(9)), "البيان": ("note", "بيانٌ آخر")}, ed_row("المصنعين"))
for k in ("ايطالي", "احجار", "الماس", "عام"):
    same(f"مصنّع: نوع القبض زركون ← {k}", worker("المصنعين"), dict(m0, kind="زركون"), {"نوع القبض": ("kind", k)}, ed_row("المصنعين"))
same("مصنّع: قبضٌ نُسي يُضاف بنوعه", worker("المصنعين"), dict(m0, قبض_ذهب=""), {"قبض/كسر": ("قبض_ذهب", "7"), "نوع القبض": ("kind", "احجار")}, ed_row("المصنعين"))
same("مصنّع: صفٌّ بلا رقم تشغيل يأخذه", worker("المصنعين"), dict(m0, set=""), {"رقم التشغيل": ("set", "15")}, ed_row("المصنعين"))
worker("المصنعين")(**dict(m0, name="خالد", set="90"))                    # خالد له صفٌّ برقم 1: المنقول إليه يأخذ صفاً جديداً كالمُسجَّل له
same("مصنّع: الاسم ← عاملٌ صفُّه 1 مشغول", worker("المصنعين"), m0, {"الاسم": ("name", "خالد")}, ed_row("المصنعين"))
clean(set())
sweep("مركّب", worker("المركبين"), dict(m0, name="سالم"), {
    "الاسم": ("name", "ناصر"), "رقم الصف": ("row", "6"), "رقم التشغيل": ("set", "12"), "صرف": ("صرف_ذهب", "101.5"), "قبض": ("قبض_ذهب", "59"), "نوع القبض": ("kind", "ايطالي"),
    "الليز": ("الليز", "0.4"), "سلك راجع": ("السلك_الراجع", "1.5"), "العيار بعد الفحص": ("العيار_بعد_الفحص", "740"),
    "التاريخ": ("day", DAY(9)), "البيان": ("note", "بيانٌ آخر")}, ed_row("المركبين"))


# ═══ من كشف الحساب والبحث: نافذة الحركة الواحدة بخاناتها ═══
def ed_one(typ):
    return window(lambda p: app.open_edit_invoice_ui(next(i["رقم الفاتورة"] for i in p if i["النوع"] == typ)))


one = dict(name="أحمد", day=DAY(5), note="أول", kind="زركون", set="11", قبض_ذهب="60")
sweep("حركة مصنّع من الكشف", worker("المصنعين"), one, {"الاسم": ("name", "خالد"), "رقم التشغيل": ("set", "12"), "الوزن": ("قبض_ذهب", "59"),
      "نوع القبض": ("kind", "ايطالي"), "التاريخ": ("day", DAY(9)), "البيان": ("note", "بيانٌ آخر")}, ed_one("قبض ذهب"))
same("حركة مصنّع من الكشف: الصف كله ينتقل إلى عاملٍ آخر", worker("المصنعين"), m0, {"الاسم": ("name", "خالد")}, ed_one("قبض ذهب"))


# ═══ نافذة الحركة الصغيرة (من القالب)، وكشف العامل من صناديق الخياس، واقتراحات الاسم ═══
def small(posted, change):
    w = app.open_move_edit_dialog(next(i["رقم الفاتورة"] for i in posted if i["النوع"] == "قبض ذهب")); pump(0.05)
    for k, v in change.items(): fill(w._ents[{"نوع القبض": "kind", "الاسم": "name", "الوزن": "weight", "البيان": "note"}[k]], v)
    w._save(); pump(0.8); assert not w.winfo_exists(), "لم تُغلق"


sweep("النافذة الصغيرة من القالب", worker("المصنعين"), one, {"نوع القبض": ("kind", "الماس"), "الاسم": ("name", "خالد"), "الوزن": ("قبض_ذهب", "61"), "البيان": ("note", "")}, small)


def full_screen(posted, change):
    """القالب ← «عرض كامل»: خانات كل عمليةٍ في سطرها، و💾 بجانبها"""
    i = next(x for x in posted if x["النوع"] == "قبض ذهب"); w = app.open_set_number_screen(i["set_number"]); pump(0.2)
    mine = next(x for x in walk(w) if isinstance(x, ctk.CTkLabel) and str(x.cget("text")).endswith(f"#{i['رقم الفاتورة']}")); g = tk.Grid.grid_info(mine)
    cells = {}
    for x in mine.master.winfo_children():
        q = tk.Grid.grid_info(x) if x.winfo_manager() == "grid" else {}
        if q.get("row") == g["row"]: cells[q["column"]] = x
    col = {"الاسم": 7, "الوزن": 6, "نوع القبض": 5, "البيان": 2}
    for k, v in change.items(): fill(cells[col[k]], v)
    cells[1].invoke(); pump(0.2); w.destroy()


same("شاشة رقم التشغيل كاملة: الاسم والوزن والنوع", worker("المصنعين"), one, {"نوع القبض": ("kind", "الماس"), "الاسم": ("name", "خالد"), "الوزن": ("قبض_ذهب", "61")}, full_screen)


def old_window(posted):
    """صناديق الخياس ← نقرتان على العامل ← كشفه ← «تعديل الحركة»: نافذة الصف نفسها"""
    goto("صناديق الخياس"); app.switch_category_view("المصنعين"); app.update(); t = app.tree
    select(t, next(i for i in t.get_children("") if posted[0]["الاسم"] in str(t.item(i, "values"))))
    w = dialog(app.open_worker_ledger_window, None); sub = next(x for x in walk(w) if isinstance(x, ttk.Treeview))
    select(sub, sub.get_children("")[0]); click(w, "تعديل الحركة")


same("كشف العامل من صناديق الخياس: كل الخانات", worker("المصنعين"), m0, {"صرف/لحام": ("صرف_لحام", "2"), "نوع القبض": ("kind", "زركون"), "التاريخ": ("day", DAY(9))}, window(old_window))
app.save_name_to_db("مورد ثانٍ", "الموردين") if "مورد ثانٍ" in app.categories["الموردين"] else (app.categories["الموردين"].append("مورد ثانٍ"), app.save_name_to_db("مورد ثانٍ", "الموردين"))
goto("الوارد"); app.in_supplier.set("المصنع"); fill(app.in_invoice_num, "1"); fill(app.in_weight, "5"); fill(app.in_carat, "18"); app.submit_inbound(); pump(0.8)      # التركيز يعود لخانة الوزن بعد الترحيل


def typing(combo, text):
    """كتابةٌ بلوحة المفاتيح في خانة اسم (بعد أن يصل التركيز إليها)"""
    for _ in range(20):
        combo.winfo_toplevel().focus_force(); combo._entry.focus_force(); pump(0.05)
        if app.focus_get() is combo._entry: break
    combo._entry.delete(0, "end"); combo._entry.insert(0, text); combo._entry.event_generate("<KeyRelease>", keysym="n"); pump(0.2)


w = dialog(app.open_edit_invoice_ui, max(app.invoices)); box = by_title(w, "الاسم"); typing(box, "ثان")
pop = getattr(app, "_ac_popup", None); lb = getattr(pop, "_lb", None)
ok(pop is not None and pop.winfo_viewable() and pop.master is w and "مورد ثانٍ" in lb.get(0, "end"), f"اقتراحات الاسم تظهر داخل نافذة التعديل (فيصل النقر إليها) — التركيز {app.focus_get()}")
if lb is not None: lb.event_generate("<ButtonRelease-1>", x=5, y=5); pump(0.1)
ok(box.get() == "مورد ثانٍ" and w.winfo_exists(), "والنقر على الاسم يكتبه في الخانة")
click(w, "حفظ"); ok(app.invoices[max(app.invoices)]["الاسم"] == "مورد ثانٍ" and not w.winfo_exists(), "ويُحفظ")
goto("الوارد"); typing(app.in_supplier, "ثان")
ok(app._ac_popup.winfo_viewable() and app._ac_popup.master is app, "وفي شاشات الإدخال كما كانت"); app._hide_name_popup()
