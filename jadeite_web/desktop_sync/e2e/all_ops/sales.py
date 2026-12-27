# المبيعات: إضافة سطر، وتعديله وحذفه قبل الإصدار، والتعليق والاستكمال، والإصدار، والتعديل بعده، والحذف
def rows(**k): return [i for i in app.invoices.values() if all(i.get(a) == b for a, b in k.items())]


SUP = "زبون"
app.categories["الموردين"].append(SUP); app.save_name_to_db(SUP, "الموردين"); app.recalculate_all()
GOLD = lambda: [i for i in app.invoices.values() if i["النوع"] == "مبيعات ذهب"]


def start(no, kind="ذهب"):
    goto("المبيعات"); app.switch_sales_subtab("المبيعات"); app.request_sale_kind(kind); app.sale_name.set(SUP); fill(app.sale_invoice_num, no)


def line(sn, **kw):
    fill(app.sale_set_number, sn)
    for a, v in kw.items(): fill(getattr(app, "sale_" + a), v)
    app._auto_compute_stones_discount(); app.stage_sale_row()


def issue(no, kind, *lines):
    def go():
        start(no, kind)
        for sn, kw in lines: line(sn, **kw)
        app.commit_sale_invoice()
    return go


op("إصدار فاتورة ذهب بسطرين", issue("G1", "ذهب", ("10", dict(gold="50.5", gems="1", stones="3", khayas="0.4", khayas_polish="0.2", khayas_assembler="0.1")), ("11", dict(gold="20"))),
   lambda: sorted(i["الوزن"] for i in GOLD()) == [20.0, 50.5] or [(i["النوع"], i["الوزن"]) for i in rows()])
op("إصدار فاتورة ألماس", issue("D1", "الماس", ("20", dict(gold="9", stones="1.5", diamond="0.6"))), lambda: bool([i for i in rows() if i.get("sale_kind") == "الماس"]))
op("سطرٌ بوزنٍ مكتوب خطأ: لا يُضاف", lambda: (start("G9"), line("30", gold="5", gems="1..2")), lambda: not app.pending_sale_rows and app.sale_gold.get() == "5", expect_warn=True)
app.clear_sale_form(); app.refresh_pending_sales_table(); PRE = None


def key_of(no): return next(k for k in app.sales_ops_map.values() if k[0] == no)


def ops_tab(kind="ذهب"):
    goto("المبيعات"); app.switch_sales_subtab("العمليات"); app.switch_sales_ops_kind(kind); app.update()


ALL = ["رقم الصف", "رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "الماس", "الأحجار بعد الخصم", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"]


def edit(no, sn, kind="ذهب", remove=False, **vals):
    def go():
        ops_tab(kind); w = dialog(app.open_sale_invoice_editor, key_of(no)); ds = walk(w)
        lab = next(x for x in ds if isinstance(x, ctk.CTkLabel) and x.cget("text") == "رقم التشغيل"); kids = lab.master.winfo_children()
        e = {x.cget("text"): kids[i + 1] for i, x in enumerate(kids) if isinstance(x, ctk.CTkLabel) and x.cget("text") in ALL}
        t = next(x for x in ds if isinstance(x, ttk.Treeview)); it = next(i for i in t.get_children() if t.set(i, "رقم التشغيل") == sn); t.selection_set(it)
        if remove: click(w, "حذف السطر")
        else:
            click(w, "تحميل السطر")
            for k, v in vals.items(): fill(e[k.replace("_", " ")], v)
        click(w, "حفظ تعديلات")
        assert not w.winfo_exists(), shown[-1:]
    return go


op("تعديل فاتورة: كل خانات السطر", edit("G1", "10", الذهب="51", الفصوص="1.2", الأحجار="4", خياس_بوليش_2="0.5", خياس_البوليش="0.3", خياس_المركب="0.15"),
   lambda: sorted(i["الوزن"] for i in GOLD()) == [20.0, 51.0] or [(i["النوع"], i["الوزن"]) for i in rows()])
op("تعديل فاتورة: رقم تشغيل السطر", edit("G1", "11", رقم_التشغيل="12"), lambda: bool([i for i in GOLD() if i["set_number"] == "12"]) and not [i for i in GOLD() if i["set_number"] == "11"])
op("تعديل فاتورة: حذف سطر", edit("G1", "12", remove=True), lambda: [i["الوزن"] for i in GOLD()] == [51.0])
op("تعديل فاتورة الألماس", edit("D1", "20", "الماس", الذهب="9.5"), lambda: bool([i for i in rows() if i.get("sale_kind") == "الماس" and i["الوزن"] == 9.5]))


def suspend():
    start("G2"); line("40", gold="7"); app.suspend_sale_invoice()


op("تعليق فاتورة", suspend, lambda: not app.pending_sale_rows and len(db("SELECT 1 FROM suspended_sales")) == 1, undo=False)


def resume():
    goto("المبيعات"); app.switch_sales_subtab("المعلقات"); app.update()
    app.open_suspended_sale(db("SELECT id FROM suspended_sales")[0][0]); app.commit_sale_invoice()


op("استكمال المعلّقة وإصدارها", resume, lambda: bool([i for i in GOLD() if i["الوزن"] == 7.0]) and not db("SELECT 1 FROM suspended_sales"), undo=False)


def delete_inv(no, kind="ذهب"):
    def go():
        ops_tab(kind); t = app.sales_ops_tree; select(t, next(i for i in t.get_children() if t.set(i, "رقم الفاتورة") == no)); app.delete_selected_sale_invoice()
    return go


op("حذف فاتورة صادرة", delete_inv("G2"), lambda: not [i for i in GOLD() if i["الوزن"] == 7.0])
op("حذف فاتورة الألماس", delete_inv("D1", "الماس"), lambda: not [i for i in rows() if i.get("sale_kind") == "الماس"])
op("نسبة خصم الأحجار: إضافة 40%", lambda: app.add_discount_percentage(40), lambda: any("40" in str(x) for x in app.categories.get("نسب_خصم_احجار", [])), undo=False)
