# الكاستنج، والتلميع/البف، وبوليش 1، والأقسام المضافة، وإقفال الخياس والتراجع عنه، وحذف صندوق
def mv(name, typ=None, **k):
    return [i for i in app.invoices.values() if i["الاسم"] == name and (typ is None or i["النوع"] == typ) and all(i.get(a) == b for a, b in k.items())]


def cell(tree, *texts):
    """أول صف فيه هذه القيم كلها"""
    return next((i for i in tree.get_children("") if all(any(str(t) == str(v) for v in tree.item(i, "values")) for t in texts)), None)


def cast(note="", **f):
    def go():
        goto("مراحل التصنيع", "الكاستنج"); app.cast_op.set("فاقد"); app.cast_op._command("فاقد"); app.update()
        for k, v in f.items(): fill(getattr(app, "cast_" + k), v)
        fill(app.cast_note, note); app.submit_casting_op()
    return go


def analysis(opn, direction, w, carat):
    def go():
        goto("مراحل التصنيع", "الكاستنج"); app.cast_op.set(opn); app.cast_op._command(opn); app.update()
        app.cast_dir.set(direction); fill(app.cast_weight, w); fill(app.cast_carat, carat); app.submit_casting_op()
    return go


def edit_in(stage, tree_of, edit_fn, texts, vals):
    def go():
        goto("مراحل التصنيع", stage); t = tree_of(); select(t, cell(t, *texts))
        w = dialog(edit_fn); e = entries(w)
        for k, v in vals.items(): fill(e[k], v)
        click(w, "حفظ"); assert not w.winfo_exists(), f"لم تُغلق {shown[-1:]} {[k for k in e if isinstance(k, str)]}"
    return go


def delete_in(stage, tree_of, *texts):
    def go():
        goto("مراحل التصنيع", stage); t = tree_of(); select(t, cell(t, *texts))
        b = [x for x in walk(app.tabview._wrappers["مراحل التصنيع"]) if isinstance(x, ctk.CTkButton) and x.winfo_ismapped() and "🗑️ حذف" in str(x.cget("text"))]
        b[0].invoke(); app.update()
    return go


CT = lambda: app.cast_tree
op("الكاستنج: صرف وقبض ومسترجع أشجار", cast("ب", row_num="1", sarf="500.5", qabd="490.25", recover="6", trees="4"),
   lambda: len(mv(app.CAST_NAME)) == 2 and len(mv(app.TREE_RETURN_NAME)) == 1 or [(i["الاسم"], i["النوع"]) for i in app.invoices.values()])
op("الكاستنج: صفٌّ ثانٍ صرفٌ وحده", cast(row_num="2", sarf="100"), lambda: len(mv(app.CAST_NAME, row_number="2")) == 1)
op("الكاستنج: إكمال قبض الصف الثاني", cast(row_num="2", qabd="98.7"), lambda: len(mv(app.CAST_NAME, row_number="2")) == 2)
w = None
op("تعديل صف الكاستنج: كل الخانات", edit_in("الكاستنج", CT, app.edit_selected_casting_row, ("1", "500.50"),
   {"الصرف (مدين)": "501", "القبض (دائن)": "491", "مسترجع الأشجار": "5.5", "عدد الأشجار": "5"}), lambda: bool(mv(app.CAST_NAME, "صرف كاستنج", الوزن=501.0)) and bool(mv(app.CAST_NAME, "قبض كاستنج", الوزن=491.0))
   and bool(mv(app.TREE_RETURN_NAME, الوزن=5.5)) or [(i["النوع"], i["الوزن"], i["trees_count"]) for i in app.invoices.values()])
op("نقل صف الكاستنج 2 ← 9", edit_in("الكاستنج", CT, app.edit_selected_casting_row, ("2", "100.00"), {"رقم الصف": "9"}), lambda: len(mv(app.CAST_NAME, row_number="9")) == 2)
op("تحليل أبيض: صرف 10 عيار 21", analysis("صب وتحليل / أبيض", "صرف", "10", "21"), lambda: bool(mv("صب وتحليل / أبيض", الوزن=11.67)))
op("تحليل أصفر: قبض 8 عيار 24", analysis("صب وتحليل / أصفر", "قبض", "8", "24"), lambda: bool(mv("صب وتحليل / أصفر", الوزن=10.67)))


def edit_analysis():
    goto("مراحل التصنيع", "الكاستنج"); app.cast_op.set("صب وتحليل / أبيض"); app.cast_op._command("صب وتحليل / أبيض"); app.update()
    t = app.cast_tree; select(t, next((i for i in t.get_children("") if any("11.67" in str(v) for v in t.item(i, "values"))), None))
    w = dialog(app.edit_selected_casting_row); e = entries(w); fill(e["الوزن"], "12"); fill(e["العيار"], "18"); click(w, "حفظ")


op("تعديل تحليل: 12 عيار 18", edit_analysis, lambda: bool(mv("صب وتحليل / أبيض", الوزن=12.0, قبل=12.0, بعد=18.0)))
op("حذف صف الكاستنج 9", lambda: [delete_in("الكاستنج", CT, "9")()], lambda: not mv(app.CAST_NAME, row_number="9"))
op("الكاستنج: وزنٌ مكتوب خطأ لا يُرحَّل معه شيء", cast(row_num="12", sarf="10", qabd="9..5"), lambda: not mv(app.CAST_NAME, row_number="12"), expect_warn=True)
for e in (app.cast_sarf, app.cast_qabd, app.cast_row_num): fill(e, "")


def polish(**f):
    def go():
        goto("مراحل التصنيع", "التلميع")
        for k, v in f.items(): fill(getattr(app, "polish_" + k), v)
        app.submit_polish_op()
    return go


def pbuff(kind="فاقد", **f):
    def go():
        goto("مراحل التصنيع", "التلميع/البف"); app.pbuff_op.set(kind); app.pbuff_op._command(kind); app.update()
        for k, v in f.items(): fill(getattr(app, "pbuff_" + k), v)
        app.submit_polish_buff_op()
    return go


op("التلميع/البف: صرف وقبض", polish(row_num="1", sarf="200", qabd="199.1", note="ت"), lambda: len(mv("التلميع")) == 2)
op("التلميع/البف: تعديل", edit_in("التلميع", lambda: app.polish_tree, app.edit_selected_polish_row, ("1", "200.00"), {"الصرف (مدين)": "205", "القبض (دائن)": "204"}),
   lambda: bool(mv("التلميع", "صرف تلميع", الوزن=205.0)) and bool(mv("التلميع", "قبض تلميع", الوزن=204.0)))
op("التلميع/البف: وزنٌ خطأ", polish(row_num="5", sarf="3", qabd="x"), lambda: not mv("التلميع", row_number="5"), expect_warn=True)
for e in (app.polish_sarf, app.polish_qabd, app.polish_row_num): fill(e, "")
op("بوليش 1: فاقد", pbuff(row_num="1", sarf="150", qabd="149.4"), lambda: len(mv("التلميع/البف")) == 2)
op("بوليش 1: ليزر", pbuff("ليزر", row_num="1", sarf="2.2"), lambda: len(mv(app.LASER_NAME)) == 1)
op("بوليش 1: تعديل", edit_in("التلميع/البف", lambda: app.pbuff_tree, app.edit_selected_polish_buff_row, ("1", "150.00"), {"الصرف (مدين)": "151", "القبض (دائن)": "150"}),
   lambda: bool(mv("التلميع/البف", "صرف تلميع بف", الوزن=151.0)))
op("بوليش 1: حذف الفاقد وحده", delete_in("التلميع/البف", lambda: app.pbuff_tree, "1", "151.00"), lambda: not mv("التلميع/البف") and len(mv(app.LASER_NAME)) == 1)


# ═══ قسمٌ مضاف جديد: يُضاف ويُستعمل ويُحذف ═══
def add_box():
    goto("الحسابات"); t = app.coa_tree; app.refresh_chart_of_accounts()
    stack = list(t.get_children(""))
    node = None
    while stack:
        i = stack.pop()
        if "صناديق الخياس" in str(t.item(i, "text")): node = i; break
        stack += list(t.get_children(i))
    select(t, node); w = dialog(app.open_add_account_dialog); fill(entries(w)[0], "قسم التعبئة"); click(w, "إضافة")


op("إضافة صندوق خياس «قسم التعبئة»", add_box, lambda: "قسم التعبئة" in app.get_all_stage_categories(), undo=False)


def generic(stage, sarf, qabd, row):
    def go():
        goto("مراحل التصنيع", stage); w = app.dynamic_stage_widgets[stage]
        fill(w["row_num"], row); fill(w["sarf"], sarf); fill(w["qabd"], qabd); app.submit_generic_stage_op(stage)
    return go


GEN = lambda s: (lambda: app.dynamic_stage_widgets[s]["tree"])
op("القسم المضاف: صرف وقبض", generic("قسم التعبئة", "77", "76.2", "1"), lambda: len(mv("قسم التعبئة")) == 2)
op("القسم المضاف: تعديل", edit_in("قسم التعبئة", GEN("قسم التعبئة"), lambda: app.edit_selected_generic_stage_row("قسم التعبئة"), ("1", "77.00"), {"الصرف (مدين)": "78", "القبض (دائن)": "77.5"}),
   lambda: bool(mv("قسم التعبئة", الوزن=78.0)) and bool(mv("قسم التعبئة", الوزن=77.5)))
op("القسم المضاف: وزنٌ خطأ", generic("قسم التعبئة", "5", "4..", "3"), lambda: not mv("قسم التعبئة", row_number="3"), expect_warn=True)
for k in ("sarf", "qabd", "row_num"): fill(app.dynamic_stage_widgets["قسم التعبئة"][k], "")
op("صب داخلي: صرف وقبض", generic("صب داخلي", "40", "39", "1"), lambda: len(mv("صب داخلي")) == 2)
op("صب داخلي: حذف", delete_in("صب داخلي", GEN("صب داخلي"), "1", "40.00"), lambda: not mv("صب داخلي"))

# ═══ إقفال الخياس والتراجع عنه ═══
JE = lambda: [i for i in app.invoices.values() if str(i["النوع"]).startswith("قيد يومي")]
for box in ("الكاستنج", "التلميع", "قسم التعبئة"):
    op(f"إقفال خياس {box}", lambda b=box: app.close_khayas_box(b), lambda b=box: abs(app.get_current_unclosed_khayas(b)) < 0.005)
n0 = len(JE())


def reopen(box):
    def go():
        goto("صناديق الخياس"); app.switch_category_view(box); app.update()
        w = dialog(app.reopen_khayas_box_dialog); t = next(x for x in walk(w) if isinstance(x, ttk.Treeview)); select(t, t.get_children("")[0])
        click(w, "تراجع")
        if w.winfo_exists(): w.destroy()
    return go


op("التراجع عن إقفال الكاستنج من نافذته", reopen("الكاستنج"), lambda: len(JE()) == n0 - 2 and abs(app.get_current_unclosed_khayas("الكاستنج")) > 0.01)


def drop_box():
    goto("الحسابات"); w = dialog(app.delete_khayas_box_dialog)
    c = next(x for x in walk(w) if isinstance(x, ctk.CTkComboBox)); pick(c, "قسم التعبئة"); click(w, "حذف نهائياً")
    if w.winfo_exists(): w.destroy()


op("حذف الصندوق المضاف بحركاته", drop_box, lambda: "قسم التعبئة" not in app.get_all_stage_categories() and not mv("قسم التعبئة"), undo=False)
