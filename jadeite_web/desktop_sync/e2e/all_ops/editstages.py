# (2.17.2) نوافذ تعديل الكاستنج وصب وتحليل والتلميع وبوليش 1 والأقسام المضافة = تسجيلها من البداية (_edits.py)
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))


# ═══ الكاستنج ═══
def cast(row="1", sarf="", kind="عام", qabd="", rec="", trees="", note="", day=5):
    goto("مراحل التصنيع", "الكاستنج"); app.cast_op.set("فاقد"); app.cast_op._command("فاقد"); app.update()
    for k, v in (("date", DAY(day)), ("row_num", row), ("sarf", sarf), ("qabd", qabd), ("recover", rec), ("trees", trees), ("note", note)):
        fill(getattr(app, "cast_" + k), v)
    app.cast_sarf_kind.set(kind); app.submit_casting_op()


def ed_tree(stage, tree, fn, mode=None):
    def go(posted):
        goto("مراحل التصنيع", stage)
        if mode: getattr(app, mode[0]).set(mode[1](posted)); getattr(app, mode[0])._command(mode[1](posted)); app.update()
        t, m = tree(); mine = {i["رقم الفاتورة"] for i in posted}
        select(t, next(i for i in t.get_children("") if set(m.get(i, ())) & mine)); fn()
    return window(go)


c0 = dict(row="1", sarf="500", kind="عام", qabd="490", rec="6", trees="4", note="ب", day=DAY(5))
ED_CAST = ed_tree("الكاستنج", lambda: (app.cast_tree, app.cast_table_rows_map), app.edit_selected_casting_row, ("cast_op", lambda p: "فاقد"))
sweep("كاستنج", day_enter(cast), c0, {"رقم الصف": ("row", "4"), "الصرف (مدين)": ("sarf", "501"), "نوع الصرف": ("kind", "سبيكة"),
      "القبض (دائن)": ("qabd", "489"), app.stage_row_extra("قبض كاستنج", app.get_stage_config("الكاستنج")[2])[1]: ("rec", "5.5"), "عدد الأشجار": ("trees", "5"),
      "التاريخ": ("day", DAY(9)), "البيان": ("note", "آخر")}, ED_CAST)
same("كاستنج: كسر ← عام", day_enter(cast), dict(c0, kind="كسر"), {"نوع الصرف": ("kind", "عام")}, ED_CAST)
same("كاستنج: صرفٌ نُسي يُضاف بنوعه", day_enter(cast), dict(c0, sarf=""), {"الصرف (مدين)": ("sarf", "300"), "نوع الصرف": ("kind", "كسر")}, ED_CAST)
same("كاستنج: مسترجعٌ نُسي يُضاف", day_enter(cast), dict(c0, rec=""), {"مسترجع الأشجار": ("rec", "3")}, ED_CAST)


def analysis(op_="صب وتحليل / أبيض", dir="صرف", w="10", carat="21", note="", day=5):
    goto("مراحل التصنيع", "الكاستنج"); app.cast_op.set(op_); app.cast_op._command(op_); app.update()
    app.cast_dir.set(dir); fill(app.cast_date, DAY(day)); fill(app.cast_weight, w); fill(app.cast_carat, carat); fill(app.cast_note, note); app.submit_casting_op()


sweep("صب وتحليل", day_enter(analysis), dict(op_="صب وتحليل / أبيض", dir="صرف", w="10", carat="21", note="", day=DAY(5)),
      {"العملية": ("op_", "صب وتحليل / أصفر"), "صرف / قبض": ("dir", "قبض"), "الوزن": ("w", "12"), "العيار": ("carat", "18"), "التاريخ": ("day", DAY(9)),
       "البيان": ("note", "عينة")},
      ed_tree("الكاستنج", lambda: (app.cast_tree, app.cast_table_rows_map), app.edit_selected_casting_row, ("cast_op", lambda p: p[0]["الاسم"])))


# ═══ التلميع/البف، وبوليش 1، والأقسام المضافة ═══
def polish(row="1", sarf="200", qabd="199", note="", day=5):
    goto("مراحل التصنيع", "التلميع")
    for k, v in (("date", DAY(day)), ("row_num", row), ("sarf", sarf), ("qabd", qabd), ("note", note)): fill(getattr(app, "polish_" + k), v)
    app.submit_polish_op()


four = {"رقم الصف": ("row", "3"), "الصرف (مدين)": ("sarf", "201"), "القبض (دائن)": ("qabd", "198"), "التاريخ": ("day", DAY(9)), "البيان": ("note", "ملمّع")}
sweep("التلميع/البف", day_enter(polish), dict(row="1", sarf="200", qabd="199", note="", day=DAY(5)), four,
      ed_tree("التلميع", lambda: (app.polish_tree, app.polish_table_rows_map), app.edit_selected_polish_row))


def pbuff(op_="فاقد", row="1", sarf="150", qabd="", note="", day=5):
    goto("مراحل التصنيع", "التلميع/البف"); app.pbuff_op.set(op_); app.pbuff_op._command(op_); app.update()
    for k, v in (("date", DAY(day)), ("row_num", row), ("sarf", sarf), ("qabd", qabd), ("note", note)): fill(getattr(app, "pbuff_" + k), v)
    app.submit_polish_buff_op()


ED_P = ed_tree("التلميع/البف", lambda: (app.pbuff_tree, app.pbuff_table_rows_map), app.edit_selected_polish_buff_row,
               ("pbuff_op", lambda p: "ليزر" if p[0]["الاسم"] == app.LASER_NAME else "فاقد"))
p0 = dict(op_="فاقد", row="1", sarf="150", qabd="", note="ن", day=DAY(5))
sweep("بوليش 1", day_enter(pbuff), p0, {"العملية": ("op_", "ليزر"), "رقم الصف": ("row", "3"), "الصرف (مدين)": ("sarf", "151"), "التاريخ": ("day", DAY(9)),
                                        "البيان": ("note", "آخر")}, ED_P)
same("بوليش 1: قبضٌ نُسي", day_enter(pbuff), p0, {"القبض (دائن)": ("qabd", "149")}, ED_P)
sweep("بوليش 1 ليزر", day_enter(pbuff), dict(p0, op_="ليزر"), {"العملية": ("op_", "فاقد"), "الصرف (مدين)": ("sarf", "2"), "البيان": ("note", "")}, ED_P)


def generic(row="1", sarf="40", kind="عام", qabd="39", qkind="عام", note="", day=5):
    goto("مراحل التصنيع", STAGE); w = app.dynamic_stage_widgets[STAGE]
    for k, v in (("date", DAY(day)), ("row_num", row), ("sarf", sarf), ("qabd", qabd), ("note", note)): fill(w[k], v)
    w["sarf_kind"].set(kind); w["qabd_kind"].set(qkind); app.submit_generic_stage_op(STAGE)


ED_G = ed_tree(STAGE, lambda: (app.dynamic_stage_widgets[STAGE]["tree"], app.dynamic_stage_widgets[STAGE]["table_rows_map"]),
               lambda: app.edit_selected_generic_stage_row(STAGE))
g0 = dict(row="1", sarf="40", kind="عام", qabd="39", qkind="عام", note="", day=DAY(5))
sweep("قسم مضاف", day_enter(generic), g0, dict(four, **{"نوع الصرف": ("kind", "شجر"), "نوع القبض": ("qkind", "واير")}), ED_G)
same("قسم مضاف: سبيكة ← كسر، ولحام ← عام", day_enter(generic), dict(g0, kind="سبيكة", qkind="لحام", note="ع"),
     {"نوع الصرف": ("kind", "كسر"), "نوع القبض": ("qkind", "عام")}, ED_G)
sweep("حركة قسمٍ مضاف من الكشف", day_enter(generic), dict(g0, qabd=""), {"رقم الصف": ("row", "3"), "الوزن": ("sarf", "41"), "نوع الصرف": ("kind", "سبيكة"),
      "البيان": ("note", "آخر")}, window(lambda p: app.open_edit_invoice_ui(p[0]["رقم الفاتورة"])))
