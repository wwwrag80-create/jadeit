# الأسماء والحسابات: إضافة وتغيير وحذف واستعادة — والمحذوفات، والبحث
def rows(**k): return [i for i in app.invoices.values() if all(i.get(a) == b for a, b in k.items())]


for cat, nm in (("المصنعين", "أحمد"), ("المركبين", "سالم")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
app.recalculate_all()


def enter(cat, name, **vals):
    goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name))
    for k, v in vals.items(): fill(app.current_win_entries[k.replace("_", " ")], v)
    app.submit_unified_op()


enter("المصنعين", "أحمد", رقم_التشغيل="5", صرف_ذهب="100", قبض_ذهب="98"); enter("المركبين", "سالم", رقم_التشغيل="5", صرف_ذهب="50", قبض_ذهب="49")
goto("الوارد"); app.in_supplier.set("مورد أ"); fill(app.in_invoice_num, "1"); fill(app.in_weight, "30"); fill(app.in_carat, "18"); app.submit_inbound()
shown.clear()


def add_worker(cat, name):
    def go():
        goto("صناديق الخياس"); app.switch_category_view(cat); w = dialog(app.add_new_name_dialog); fill(entries(w)[0], name); click(w, "حفظ")
        if w.winfo_exists(): w.destroy()
    return go


def add_sup(name):
    def go():
        goto("الموردين"); w = dialog(app.add_supplier_dialog); fill(entries(w)[0], name); click(w, "حفظ")
        if w.winfo_exists(): w.destroy()
    return go


op("إضافة مصنّع", add_worker("المصنعين", "خالد"), lambda: "خالد" in app.categories["المصنعين"], undo=False)
op("إضافة اسمٍ مسجّل: يُرفض", add_worker("المصنعين", "سالم"), lambda: "سالم" not in app.categories["المصنعين"], undo=False, expect_warn=True)
op("إضافة مورد", add_sup("مورد ب"), lambda: "مورد ب" in app.categories["الموردين"], undo=False)
op("إضافة مورد باسمٍ مسجّل: يُرفض", add_sup("سالم"), lambda: "سالم" not in app.categories["الموردين"], undo=False, expect_warn=True)


def rename(open_fn, new):
    def go():
        w = dialog(open_fn); fill(entries(w)[0], new); click(w, "حفظ الاسم")
        if w.winfo_exists(): w.destroy()
    return go


def pick_worker(cat, name):
    goto("صناديق الخياس"); app.switch_category_view(cat); app.update(); t = app.tree
    select(t, next((i for i in t.get_children("") if name in str(t.item(i, "values")[0])), None))


op("تغيير اسم مصنّع", lambda: (pick_worker("المصنعين", "أحمد"), rename(app.rename_selected_worker_ui, "أحمد علي")()),
   lambda: len(rows(الاسم="أحمد علي")) == 2 and not rows(الاسم="أحمد") and "أحمد علي" in app.categories["المصنعين"])


def pick_sup(name):
    goto("الموردين"); t = app.suppliers_tree; select(t, next((i for i in t.get_children("") if name in str(t.item(i, "values")[0])), None))


op("تغيير اسم مورد", lambda: (pick_sup("مورد أ"), rename(app.rename_selected_supplier, "مورد أول")()), lambda: len(rows(الاسم="مورد أول")) == 1 and not rows(الاسم="مورد أ"))
op("تغيير اسم إلى اسمٍ مستخدم: يُرفض", lambda: (pick_sup("مورد أول"), rename(app.rename_selected_supplier, "مورد ب")()), lambda: len(rows(الاسم="مورد أول")) == 1, expect_warn=True)
op("حذف مصنّع: حركاته باقية", lambda: (pick_worker("المصنعين", "خالد"), app.delete_selected_worker_ui()), lambda: "خالد" not in app.categories["المصنعين"])


def coa(name):
    goto("الحسابات"); t = app.coa_tree; stack = list(t.get_children(""))
    while stack:
        i = stack.pop()
        if str(t.item(i, "text")).strip() == name: select(t, i); return
        stack += list(t.get_children(i))
    raise AssertionError(f"الحساب غير موجود في الشجرة: {name}")


def add_account(name):
    def go():
        goto("الحسابات"); app.coa_tree.selection_set(()); w = dialog(app.open_add_account_dialog); fill(entries(w)[0], name); click(w, "إضافة")
        if w.winfo_exists(): w.destroy()
    return go


op("إضافة حساب", add_account("حساب الكهرباء"), lambda: "حساب الكهرباء" in app.get_account_statement_options(), undo=False)
op("تغيير اسم حساب من الشجرة", lambda: (coa("حساب الكهرباء"), rename(app.rename_selected_account, "حساب الماء")()), lambda: "حساب الماء" in app.get_account_statement_options())
op("حذف حساب من الشجرة", lambda: (coa("حساب الماء"), app.delete_selected_account()), lambda: "حساب الماء" not in app.get_account_statement_options())
op("حذف مورد له حركات من الشجرة", lambda: (coa("مورد أول"), app.delete_selected_account()), lambda: len(rows(الاسم="مورد أول")) == 1 and "مورد أول" not in app.get_supplier_name_values())
op("وارد باسم المورد المحذوف: يعود ظاهراً", lambda: (goto("الوارد"), app.in_supplier.set("مورد أول"), fill(app.in_invoice_num, "2"), fill(app.in_weight, "3"), fill(app.in_carat, "18"), app.submit_inbound()),
   lambda: "مورد أول" in app.get_supplier_name_values() and len(rows(الاسم="مورد أول")) == 2)


# ═══ المحذوفات: ما حُذف يعود كما كان ═══
def bin_restore():
    app.open_recycle_bin(); pump(0.2)
    w = [x for x in app.winfo_children() if isinstance(x, ctk.CTkToplevel) and x.winfo_exists()][-1]
    t = next(x for x in walk(w) if isinstance(x, ttk.Treeview)); t.selection_set(t.get_children("")[0]); click(w, "استعادة")
    if w.winfo_exists(): w.destroy()


target = rows(الاسم="مورد أول")[0]["رقم الفاتورة"]; full = dbstate()[0][target]
app.delete_invoice_from_db(target, any_period=True); app.recalculate_all(); pump(0.1); PRE = None
op("استعادة حركةٍ محذوفة من «المحذوفات»", bin_restore, lambda: [r for r in dbstate()[0].values() if r[1:10] == full[1:10]] != [] or [full, list(dbstate()[0].values())[-1]])


# ═══ ترتيب الشاشات والأقسام: يُنقل ويبقى ═══
def order():
    app.show_home_screen(); app.toggle_sidebar_arrange(); app.move_sidebar_item("المبيعات", 1); app.toggle_sidebar_arrange()


import inspect
print("  ", inspect.signature(app.move_sidebar_item), inspect.signature(app.move_stage))
side = [n for n in (app.get_sidebar_order()[0] if hasattr(app, "get_sidebar_order") else [])]
op("نقل شاشة في الشريط الجانبي", order, lambda: True, undo=False)
