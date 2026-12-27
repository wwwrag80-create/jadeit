# «أرجع للفترة الماضية فألاقي الصف محذوفاً»: شهرٌ ماضٍ مليءٌ بالصفوف في كل قسم، ثم كل عمليةٍ ممكنة من الشهر الحالي — بأرقام الصفوف
# والتشغيل والعمال أنفسهم — وبعد كل عملية: صفوف الشهر الماضي في القاعدة كما هي حرفياً، وفي الآخر شاشاته كما كانت
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))


# ═══ ١) الشهر الحالي بالأرقام نفسها ═══
safe("إدخال الشهر الحالي كله بأرقام الصفوف والتشغيل نفسها", fill_month)
safe("تعديل صف المصنّع 1: الصرف ورقم التشغيل والتاريخ", lambda: edit_row("المصنعين", "أحمد", "1", صرف="99", رقم_التشغيل="21", التاريخ=f"{PREV}-20"))
safe("تعديل صف المصنّع 1: كل الخانات صفر ← حذف الصف", lambda: edit_row("المصنعين", "أحمد", "1", **{k: "0" for k in ("صرف", "صرف/لحام", "قبض/كسر", "قبض/سلاسل")}))
safe("↩️ تراجع عنه", undo)
safe("نقل الصف 1 إلى عاملٍ آخر من نافذته", lambda: edit_row("المصنعين", "أحمد", "1", الاسم="خالد")); safe("↩️ تراجع عنه", undo)
safe("🗑️ حذف صف المصنّع 2", lambda: (ledger("المصنعين", "أحمد", "2"), press("🗑️ حذف"))); safe("↩️ تراجع عنه", undo)
safe("🗑️ حذف صف المركّب 1", lambda: (ledger("المركبين", "سالم", "1"), press("🗑️ حذف")))
safe("استبعاد صف ثم إعادته", lambda: (app.set_worker_row_excluded("المصنعين", "أحمد", "2", CUR, True, "س"), app.set_worker_row_excluded("المصنعين", "أحمد", "2", CUR, False)))
CT, CM = (lambda: app.cast_tree), (lambda: app.cast_table_rows_map)
STG = {"الكاستنج": (CT, CM, app.edit_selected_casting_row, app.delete_selected_casting_row), "التلميع": (lambda: app.polish_tree, lambda: app.polish_table_rows_map, app.edit_selected_polish_row, app.delete_selected_polish_row),
       "التلميع/البف": (lambda: app.pbuff_tree, lambda: app.pbuff_table_rows_map, app.edit_selected_polish_buff_row, app.delete_selected_polish_buff_row),
       STAGE: (lambda: app.dynamic_stage_widgets[STAGE]["tree"], lambda: app.dynamic_stage_widgets[STAGE]["table_rows_map"], lambda: app.edit_selected_generic_stage_row(STAGE), lambda: app.delete_selected_generic_stage_row(STAGE))}
for st, (tr, mp, ed, de) in STG.items():
    def zero(st=st, tr=tr, mp=mp, ed=ed):
        if st == "الكاستنج": goto("مراحل التصنيع", st); app.cast_op.set("فاقد"); app.cast_op._command("فاقد")
        if st == "التلميع/البف": goto("مراحل التصنيع", st); app.pbuff_op.set("فاقد"); app.pbuff_op._command("فاقد")
        pick_row(st, tr, mp, "1"); w = dialog(ed)
        for k in ("الصرف (مدين)", "القبض (دائن)", "مسترجع الأشجار"):
            if k in entries(w): fill(entries(w)[k], "0")
        click(w, "حفظ")
        if w.winfo_exists(): w.destroy()
    safe(f"{st}: تصفير الصف 1", zero); safe("↩️ تراجع عنه", undo)
    safe(f"{st}: 🗑️ حذف الصف 2", lambda tr=tr, mp=mp, de=de, st=st: (pick_row(st, tr, mp, "2"), de())); safe("↩️ تراجع عنه", undo)
safe("تعديل فاتورة المبيعات بالرقم نفسه", edit("G1", "11", الذهب="36", خياس_بوليش_2="0.5"))
safe("حذف سطرٍ من الفاتورة", edit("G1", "12", remove=True))


def del_sale():
    ops_tab(); k = next(k for i, k in app.sales_ops_map.items() if k[0] == "G1" and str(k[1]).startswith(CUR)); iid = next(i for i, v in app.sales_ops_map.items() if v == k)
    t = app.sales_ops_tree; select(t, iid); app.delete_selected_sale_invoice()


safe("حذف فاتورة المبيعات بالرقم نفسه", del_sale); safe("↩️ تراجع عنه", undo)
safe("حذف وارد", lambda: (goto("الوارد"), select(app.tree_in, next(i for i in app.tree_in.get_children("") if str(i).isdigit())), app.delete_selected_inout_row()))
for box in ("الكاستنج", "التلميع", "المصنعين"):
    safe(f"إقفال خياس {box}", lambda b=box: app.close_khayas_box(b)); safe("↩️ تراجع عنه", undo)
safe("تغيير رقم التشغيل من الجدول 12 ← 22", lambda: app.update_set_move(next(i for i, v in app.invoices.items() if v["period"] == CUR and v["set_number"] == "12" and v["الاسم"] == "أحمد"), set_number="22"))

# ═══ ٢) الأسماء ═══
safe("حذف اسم المصنّع خالد (حركاته تبقى)", lambda: app.delete_worker_from_db("خالد", "المصنعين")); safe("↩️ تراجع عنه", undo)

# ═══ ٣) التنقّل والفتح من جديد ═══
safe("التنقّل بين الفترات عشر مرات", lambda: [period(p) for p in (PREV, CUR) * 5])
safe("إغلاق البرنامج وفتحه", lambda: (reload_keep_undo(), period(CUR)))
safe("شهرٌ جديد ثم العودة", lambda: (period(f"{Y + (M == 12)}-{M % 12 + 1:02d}"), period(CUR)))

# ═══ ٤) قالب رقم التشغيل: رقمٌ شغلُه في الشهر الماضي ═══
def tpl(sn, **vals):
    def go():
        goto("قالب رقم التشغيل"); app.update(); app.sb_show(sn); app.sb_set_editing(True); app.update()
        for k, v in vals.items(): app.sb_commit_cell(k, v)
    return go


safe("فتح قالب 13 (شغل الشهر الماضي والحالي) بلا تعديل", tpl("13"))
safe("القالب 13: ترحيل قبل/بعد بوليش 1", lambda: [app.sb_post("13", f, v) for f, v in (("p1_before", 60), ("p1_after", 59.5))])
safe("القالب 13: تعديل قبل بوليش 1", lambda: app.sb_post("13", "p1_before", 61))
safe("القالب 13: تفريغ الخانتين", lambda: [app.sb_post("13", f, None) for f in ("p1_before", "p1_after")])
asked.clear(); safe("القالب 11: تعديل قبض المركّب المسجّل في الشهر الماضي وحده", lambda: app.sb_post("11", "asm_after", 30), mine=True)
ok(any(PREV in m and "ليست المعروضة" in m for _t, m in asked), "والقالب يسمّي الفترة قبل أن يغيّر رقماً فيها"); undo(); PAST = rows_of(PREV)
safe("حذف القالب 13", lambda: app.sb_delete("13") if hasattr(app, "sb_delete") else None)

# ═══ ٥) الشهر الماضي كما يراه المستخدم ═══
AFTER = seen(PREV); d = [x for x in differ(VIEW, AFTER) if x.startswith(("مراحل", "صناديق الخياس", "الوارد"))]
ok(not d, "شاشات الشهر الماضي كما كانت بعد كل ذلك" + ("" if not d else f": {d[:4]}"))
