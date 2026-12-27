# الوارد، والقيود اليومية، والرصيد الافتتاحي، وكشف الحساب، والفترات
def rows(**k): return [i for i in app.invoices.values() if all(i.get(a) == b for a, b in k.items())]


def inbound(kind="ذهب", w="100", carat="21", sup="المصنع", no="1", note="", acc=None):
    def go():
        goto("الوارد"); pick(app.in_type, kind); fill(app.in_invoice_num, no); app.in_supplier.set(sup)
        fill(app.in_weight, w)
        if kind == "ذهب": fill(app.in_carat, carat)
        fill(app.in_note, note)
        if acc: pick(app.in_to_account, acc)
        app.submit_inbound()
    return go


def sel_in(no, typ=None):
    goto("الوارد"); t = app.tree_in
    iid = next((i for i in t.get_children("") if str(i).isdigit() and app.invoices[int(i)]["set_number"] == no and (typ is None or app.invoices[int(i)]["النوع"] == typ)), None)
    select(t, iid)


def edit_in_row(no, vals):
    def go():
        sel_in(no); w = dialog(app.edit_selected_inout_row); e = entries(w)
        for k, v in vals.items(): fill(e[k], v)
        click(w, "حفظ")
        if w.winfo_exists(): w.destroy(); assert not vals.get("ok", True), shown[-1:]
    return go


op("وارد ذهب 100 عيار 21", inbound(note="دفعة"), lambda: bool(rows(النوع="وارد ذهب (عيار 18)", الوزن=116.67, قبل=100.0, بعد=21.0)))
op("وارد ذهب من مورد جديد", inbound(w="50", carat="18", sup="مورد جديد", no="2"), lambda: "مورد جديد" in app.categories["الموردين"] and bool(rows(الاسم="مورد جديد")), undo=False)
op("وارد ألماس", inbound("الماس", "3.25", no="3"), lambda: bool(rows(النوع="وارد الماس", الوزن=3.25)))
op("وارد فصوص", inbound("فصوص وأحجار", "12", no="4"), lambda: bool(rows(النوع="وارد فصوص وأحجار")))
op("وارد إلى مسترجع الكاستنج", inbound(w="5", carat="18", no="5", acc="مسترجع كاستنج"), lambda: bool(rows(الاسم="مسترجع كاستنج", الوزن=5.0)))
op("وارد بلا رقم فاتورة: يُرفض", inbound(no=""), lambda: len(rows()) == 5, expect_warn=True)
op("وارد بوزن خطأ: يُرفض وما كُتب باقٍ", inbound(w="1..2", no="9"), lambda: app.in_weight.get() == "1..2" and len(rows()) == 5, expect_warn=True)
fill(app.in_weight, ""); fill(app.in_carat, ""); fill(app.in_invoice_num, ""); PRE = None
op("تعديل وارد: الوزن والعيار", edit_in_row("1", {2: "120", 3: "18"}), lambda: bool(rows(set_number="1", الوزن=120.0, قبل=120.0, بعد=18.0)))
op("تعديل وارد: وزنٌ بالسالب يُرفض", edit_in_row("1", {2: "-5", "ok": False} if False else {2: "-5"}) if False else
   (lambda: (sel_in("1"), setattr(app, "_dlg", dialog(app.edit_selected_inout_row)), fill(entries(app._dlg)[2], "-5"), click(app._dlg, "حفظ"), app._dlg.winfo_exists() and app._dlg.destroy())),
   lambda: bool(rows(set_number="1", الوزن=120.0)), expect_warn=True)
op("تعديل وارد: اسمٌ فارغ يُرفض",
   lambda: (sel_in("1"), setattr(app, "_dlg", dialog(app.edit_selected_inout_row)), fill(entries(app._dlg)[1], ""), click(app._dlg, "حفظ"), app._dlg.winfo_exists() and app._dlg.destroy()),
   lambda: bool(rows(set_number="1", الاسم="المصنع")), expect_warn=True)
op("تعديل وارد: اسم مورد آخر جديد", edit_in_row("4", {1: "مورد ثالث"}), lambda: bool(rows(الاسم="مورد ثالث")) and "مورد ثالث" in app.categories["الموردين"], undo=False)
op("حذف وارد", lambda: (sel_in("3"), app.delete_selected_inout_row()), lambda: not rows(set_number="3"))


# ═══ القيود اليومية ═══
def journal(a, b, v, note=""):
    def go():
        goto("القيود اليومية"); app.je_from_name.set(a); app.je_to_name.set(b); fill(app.je_amount, v); fill(app.je_note, note); app.submit_journal_entry()
    return go


J = lambda: [i for i in app.invoices.values() if str(i["النوع"]).startswith("قيد يومي")]
op("قيد يومي على الخزينة", journal("حساب الخزينة", "مورد جديد", "25.5", "سداد"), lambda: len(J()) == 2 and {i["الوزن"] for i in J()} == {25.5})
op("قيد يومي بين موردين", journal("مورد جديد", "المصنع", "7"), lambda: len(J()) == 4)
op("قيد: الطرفان اسمٌ واحد يُرفض", journal("المصنع", "المصنع", "7"), lambda: len(J()) == 4, expect_warn=True)
app.je_from_name.set(""); app.je_to_name.set(""); fill(app.je_amount, ""); PRE = None


def edit_je(vals, ok_=True):
    def go():
        goto("القيود اليومية"); t = app.je_tree; iid = next(i for i in t.get_children("") if any("25.5" in str(v) for v in t.item(i, "values")))
        select(t, iid)
        first = next(i["رقم الفاتورة"] for i in J() if i["الوزن"] in (25.5, 30.0))
        w = dialog(app.open_edit_invoice_ui, first); e = entries(w)
        for k, v in vals.items(): fill(e[k], v)
        click(w, "حفظ")
        if w.winfo_exists(): w.destroy()
    return go


op("تعديل قيد: المبلغ على طرفيه", edit_je({2: "30", 3: "معدل"}), lambda: len([i for i in J() if i["الوزن"] == 30.0 and i["البيان"] == "معدل"]) == 2 or [(i["الاسم"], i["الوزن"]) for i in J()])


def del_je():
    first = next(i["رقم الفاتورة"] for i in J() if i["الوزن"] == 7.0)
    w = dialog(app.open_edit_invoice_ui, first); click(w, "حذف")
    if w.winfo_exists(): w.destroy()


op("حذف قيد بطرفيه", del_je, lambda: len(J()) == 2)


# ═══ الرصيد الافتتاحي ═══
def opening(v, carat, name="المصنع", kind="ذهب"):
    def go():
        goto("الرصيد الافتتاحي"); app.opening_name.set(name); pick(app.opening_type, kind); fill(app.entry_opening, v)
        if kind == "ذهب": fill(app.opening_carat, carat)
        app.set_opening_balance()
    return go


O = lambda: rows(البيان="قيد افتتاحي")
op("رصيد افتتاحي ذهب 1000 عيار 18", opening("1000", "18"), lambda: len(O()) == 1 and O()[0]["الوزن"] == 1000.0)
op("رصيد افتتاحي ألماس", opening("9", "", kind="الماس"), lambda: len(O()) == 2)


def sel_open(i=0):
    goto("الرصيد الافتتاحي"); t = app.opening_tree
    select(t, next(x for x in t.get_children("") if any("1000" in str(v) or "1100" in str(v) for v in t.item(x, "values"))))


def edit_open():
    sel_open(); w = dialog(app.edit_selected_opening_row); e = entries(w); print("   خانات تعديل الافتتاحي:", [(k, v.get()) for k, v in e.items() if isinstance(k, int)])
    k = next(k for k, v in e.items() if isinstance(k, int) and v.get().startswith("1000")); fill(e[k], "1100"); click(w, "حفظ")
    if w.winfo_exists(): w.destroy()


op("تعديل الافتتاحي 1000 ← 1100", edit_open, lambda: any(i["الوزن"] == 1100.0 for i in O()))
op("حذف الافتتاحي", lambda: (sel_open(), app.delete_selected_opening_row()), lambda: len(O()) == 1)


# ═══ الفترات ═══
def new_period(text):
    def go():
        real = ctk.CTkInputDialog
        ctk.CTkInputDialog = type("D", (), {"__init__": lambda s, **k: None, "get_input": lambda s: text})
        try: app.add_new_period_ui()
        finally: ctk.CTkInputDialog = real
    return go


NEXT = f"{int(CUR[:4]) + (CUR[5:] == '12')}-{int(CUR[5:]) % 12 + 1:02d}"
op("شهر جديد برمزٍ خطأ (2026-13): يُرفض", new_period(f"{CUR[:4]}-13"), lambda: app.current_display_month == CUR, undo=False, expect_warn=True)
app.current_display_month = CUR; app.update_period_selector(); app.on_period_changed(CUR); pump(0.2); PRE = None
op(f"شهر جديد {NEXT}", new_period(NEXT), lambda: app.current_display_month == NEXT, undo=False)
op("وارد في الشهر الجديد", inbound(w="10", carat="18", no="21"), lambda: rows(set_number="21")[0]["period"] == NEXT)
app.current_display_month = CUR; app.update_period_selector(); app.on_period_changed(CUR); pump(0.2); PRE = None


def lock(): app.toggle_period_lock()


op("إقفال الفترة", lock, lambda: CUR in app.locked_periods(), undo=False)
op("وارد في فترةٍ مقفلة: يُرفض", inbound(w="1", carat="18", no="30"), lambda: not rows(set_number="30"), expect_warn=True)
fill(app.in_weight, ""); fill(app.in_carat, ""); fill(app.in_invoice_num, ""); PRE = None
op("فتح الفترة", lock, lambda: CUR not in app.locked_periods(), undo=False)
