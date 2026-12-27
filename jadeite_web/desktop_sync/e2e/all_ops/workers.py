# المصنعون والمركبون: إدخالٌ وتعديلٌ وحذفٌ ونقل
for cat, nm in (("المصنعين", "أحمد"), ("المصنعين", "خالد"), ("المركبين", "سالم")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
app.recalculate_all()


def enter(cat, name, note="", **vals):
    def go():
        goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name))
        for k, v in vals.items():
            fill(app.current_win_entries[k.replace("_", " ")], v)
        fill(app.op_note, note); app.submit_unified_op()
    return go


def mine(name, **k):
    return [i for i in app.invoices.values() if i["الاسم"] == name and all(i.get(a) == b for a, b in k.items())]


def led(name, row):
    app.combo_op_name.set(app.rtl(name)); app.refresh_op_ledger_table(); t = app.op_ledger_tree
    return next(({str(t.heading(c)["text"]): str(v) for c, v in zip(t["columns"], t.item(i, "values"))} for i in t.get_children("")
                 if str(app.op_ledger_group_map.get(i)) == str(row)), None)


op("المصنعون: صرف 100 برقم تشغيل 11", enter("المصنعين", "أحمد", "أول", رقم_التشغيل="11", صرف_ذهب="100"),
   lambda: len(mine("أحمد", النوع="صرف ذهب", الوزن=100.0, row_number="1", set_number="11")) == 1 or mine("أحمد"))
op("المصنعون: كل القبض في الصف نفسه", enter("المصنعين", "أحمد", رقم_التشغيل="11", قبض_ذهب="2.5", **{"المفنش_٨_بالالف": "40", "المفنش_٤_بالالف": "30",
   "قبض_سلاسل": "20"}, البوليش="1.2", الليز="0.7"), lambda: len(mine("أحمد", row_number="1")) == 7 or [i["النوع"] for i in mine("أحمد")])
op("المصنعون: السلك الراجع وعياره", enter("المصنعين", "أحمد", رقم_التشغيل="11", السلك_الراجع="5", العيار_بعد_الفحص="740"),
   lambda: len(mine("أحمد", row_number="1")) == 9)
op("المصنعون: صفٌّ ثانٍ بلا رقم تشغيل", enter("المصنعين", "أحمد", صرف_ذهب="50.55"), lambda: len(mine("أحمد", row_number="2")) == 1)
op("المصنعون: عاملٌ آخر", enter("المصنعين", "خالد", رقم_التشغيل="12", صرف_ذهب="80", قبض_ذهب="79"), lambda: len(mine("خالد")) == 2)
op("المركبون: صرف وقبض وليز", enter("المركبين", "سالم", رقم_التشغيل="11", صرف_ذهب="60", قبض_ذهب="58.2", الليز="0.3"), lambda: len(mine("سالم")) == 3)


def edit_row(cat, name, row, **vals):
    def go():
        goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name))
        w = dialog(app.open_row_full_edit_dialog, name, cat, row); e = entries(w)
        for k, v in vals.items(): fill(e[k.replace("_", " ")], v)
        click(w, "حفظ")
        assert not w.winfo_exists(), f"النافذة لم تُغلق: {shown[-1:]} الخانات {[k for k in e if isinstance(k, str)]}"
    return go


w = dialog(app.open_row_full_edit_dialog, "أحمد", "المصنعين", "1"); FIELDS = [k for k in entries(w) if isinstance(k, str)]; w.destroy(); print("  خانات التعديل:", FIELDS)
SARF = next(f for f in FIELDS if "صرف" in f)
op("تعديل صف: الصرف 100 ← 101.5", edit_row("المصنعين", "أحمد", "1", **{SARF: "101.5"}), lambda: bool(mine("أحمد", النوع="صرف ذهب", الوزن=101.5, row_number="1")))
op("تعديل صف: البيان والتاريخ", edit_row("المصنعين", "أحمد", "1", البيان="بيان جديد", التاريخ=DAY(3)),
   lambda: all(i["التاريخ"].startswith(DAY(3)) and "بيان جديد" in i["البيان"] for i in mine("أحمد", row_number="1")) or [i["البيان"] for i in mine("أحمد", row_number="1")])
op("نقل صف إلى رقم 7", edit_row("المصنعين", "أحمد", "2", رقم_الصف="7"), lambda: len(mine("أحمد", row_number="7")) == 1 and not mine("أحمد", row_number="2"))
op("نقل صف إلى رقمٍ مستخدم: يُرفض", lambda: [setattr(app, "_dlg", dialog(app.open_row_full_edit_dialog, "أحمد", "المصنعين", "7")), fill(entries(app._dlg)["رقم الصف"], "1"),
   click(app._dlg, "حفظ"), app._dlg.destroy()], lambda: len(mine("أحمد", row_number="7")) == 1, expect_warn=True)
op("تعديل صف: خانةٌ تُفرَّغ تُحذف", edit_row("المصنعين", "أحمد", "1", بوليش=""), lambda: not mine("أحمد", النوع="البوليش"))
op("تعديل رقم التشغيل للصف", edit_row("المصنعين", "أحمد", "7", رقم_التشغيل="77"), lambda: all(i["set_number"] == "77" for i in mine("أحمد", row_number="7")))


def del_row(cat, name, row):
    def go():
        goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name))
        t = app.op_ledger_tree
        select(t, next((i for i in t.get_children("") if str(app.op_ledger_group_map.get(i)) == row), None))
        click(app.tabview._wrappers["مراحل التصنيع"], "🗑️ حذف")
    return go


op("حذف صفٍّ كامل", del_row("المصنعين", "أحمد", "7"), lambda: not mine("أحمد", row_number="7"))
op("حذف صف مركّب", del_row("المركبين", "سالم", "1"), lambda: not mine("سالم"))
op("المركبون: صفٌّ جديد بعد الحذف", enter("المركبين", "سالم", رقم_التشغيل="11", صرف_ذهب="33", قبض_ذهب="32.5"), lambda: len(mine("سالم")) == 2)
op("قيمةٌ مكتوبة خطأ لا يُرحَّل معها شيء", enter("المصنعين", "خالد", رقم_التشغيل="13", صرف_ذهب="90", قبض_ذهب="8..5"), lambda: not mine("خالد", set_number="13"), expect_warn=True)
for e in app.current_win_entries.values(): fill(e, "")


# نقل عامل لفترة أخرى، والنسبة
def move_worker(name, month):
    def go():
        goto("صناديق الخياس"); app.switch_category_view("المصنعين"); app.update()
        w = dialog(app.open_move_worker_period_dialog, name)
        click(w, app.ARABIC_MONTHS[int(month[5:]) - 1]); click(w, "نقل")
    return go


PREV = f"{int(CUR[:4]) - (CUR[5:] == '01')}-{(int(CUR[5:]) - 2) % 12 + 1:02d}"
if PREV[:4] == CUR[:4]:
    op(f"نقل عامل إلى فترة {PREV}", move_worker("خالد", PREV), lambda: all(i["period"] == PREV for i in mine("خالد")) or [i["period"] for i in mine("خالد")])
op("نسبة 8 لعاملٍ وحده", lambda: (app.set_allowance_rates(CUR, 0.009, 0.004, worker="أحمد"), app.recalculate_all()),
   lambda: app.allowance_rates(CUR, "أحمد")[0] == 0.009, undo=False)
