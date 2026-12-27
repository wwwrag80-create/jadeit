# (2.17.3) ما يجعل الصف يبدو محذوفاً: تاريخه في شهرٍ وفترته غيره، وحذف اسم عامله — و«🔍 صفوف ناقصة» تعيده
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))


# ═══ ٦) التاريخ والفترة ═══
def in_ledger(p, name, sn, cat="المصنعين"):
    period(p); goto("مراحل التصنيع", cat); vals = [app.clean_name(v) for v in app.combo_op_name.cget("values")]
    if name not in vals: return "الاسم ليس في القائمة"
    pick(app.combo_op_name, app.rtl(name)); t = app.op_ledger_tree
    return any(sn == str(v) for i in t.get_children("") for v in t.item(i, "values"))


def fresh(answer, sn, shown_p, date_p, **vals):
    period(shown_p); PERIOD_ANSWER[0] = answer; period_asked.clear(); before = set(app.invoices); MONTH[0] = date_p
    worker("المصنعين")(name="أحمد", day=25, set=sn, **(vals or {"صرف_ذهب": "11"})); MONTH[0] = shown_p
    return added(before)


r = fresh("date", "31", CUR, PREV)
ok(period_asked == [(PREV, CUR)] and [(i["period"], i["التاريخ"][:7], i.get("row_number")) for i in r] == [(PREV, PREV, "3")], f"صفٌّ بتاريخ {PREV} والمعروضة {CUR}: يُسأل ويُسجَّل في {PREV} بصفّها التالي {[(i['period'], i['row_number']) for i in r]}")
ok(app.current_display_month == CUR and app.combo_active_period.get() == CUR, "والفترة المعروضة تبقى كما هي")
ok(in_ledger(PREV, "أحمد", "31") is True and in_ledger(CUR, "أحمد", "31") is False, "ويظهر في شهره لا في غيره")
r = fresh(None, "32", CUR, PREV); ok([i["period"] for i in r] == [CUR], "واختيار المعروضة يُسجَّل فيها")
r = fresh("cancel", "33", CUR, PREV); ok(not r and app.current_win_entries["رقم التشغيل"].get() == "33", "وإلغاء السؤال لا يُسجّل شيئاً وما كُتب باقٍ"); fill(app.current_win_entries["رقم التشغيل"], ""); fill(app.current_win_entries["صرف ذهب"], "")
r = fresh("date", "34", PREV, CUR); ok([(i["period"], i["التاريخ"][:7]) for i in r] == [(PREV, CUR)] and not period_asked, f"رجعتَ إلى {PREV} وسجّلتَ صفاً نسيته بتاريخ {CUR}: يبقى في {PREV} بلا سؤال عن الفترة")
period(CUR); period(PREV); ok(in_ledger(PREV, "أحمد", "34") is True and not [g for g in app.missing_rows(PREV) if g["set"] == "34"], "ويظهر فيها بعد الذهاب والعودة، ولا يُعدّ ناقصاً")
r = fresh("cancel", "35", PREV, PREV); ok([i["period"] for i in r] == [PREV] and not period_asked, "وتاريخٌ من الشهر المعروض نفسه: بلا سؤال"); PERIOD_ANSWER[0] = "date"
for title, fn in (("كاستنج", lambda: cast(row="7", sarf="5", day=20)), ("تحليل", lambda: analysis(day=20)), ("التلميع", lambda: polish(row="7", sarf="5", day=20)), ("بوليش 1", lambda: pbuff(row="7", sarf="5", day=20)),
                  ("قسم مضاف", lambda: generic(row="7", sarf="5", day=20)), ("وارد", lambda: inbound(no="77", day=20)), ("قيد", lambda: journal(day=20, v="3"))):
    period(CUR); before = set(app.invoices); MONTH[0] = PREV; fn(); MONTH[0] = CUR; r = added(before)
    ok(r and {i["period"] for i in r} == {PREV} and app.current_display_month == CUR, f"{title}: بتاريخ {PREV} يُسجَّل في {PREV} {[(i['period']) for i in r]}")

# ═══ ٧) تعديل التاريخ إلى شهرٍ آخر ═══
def moved(title, enter, opener, kw, want=PREV):
    period(CUR); before = set(app.invoices); enter(**kw); r = added(before); ids = [i["رقم الفاتورة"] for i in r]
    PERIOD_ANSWER[0] = "date"; opener(r, {"التاريخ": f"{PREV}-21"}); got = [app.invoices[i] for i in ids if i in app.invoices]
    ok(bool(got) and {(i["period"], i["التاريخ"][:10]) for i in got} == {(PREV, f"{PREV}-21")}, f"{title}: التاريخ إلى {PREV} ينقل الصف إلى فترته {[(i['period'], i.get('row_number')) for i in got]}")
    nums = {(i["الاسم"], i.get("row_number")) for i in got if i.get("row_number")}; others = {(v["الاسم"], v.get("row_number")) for k, v in app.invoices.items() if v["period"] == PREV and k not in ids}
    ok(not nums & others, f"{title}: برقم صفٍّ خالٍ هناك {sorted(nums)}")
    app.undo_last_action(); pump(0.05); ok([shape(app.invoices[i]) for i in ids] == [shape(x) for x in SNAP[tuple(ids)]] if tuple(ids) in SNAP else {app.invoices[i]["period"] for i in ids} == {CUR}, f"{title}: والتراجع بخطوةٍ واحدة يعيده")
    clean(before)


SNAP = {}
moved("صف المصنّع", worker("المصنعين"), ed_row("المصنعين"), dict(m0, day=5, set="41"))
moved("صف الكاستنج", cast, ED_CAST, dict(row="1", sarf="9", qabd="8", day=5) if not any(i.get("row_number") == "1" and i["period"] == CUR and i["الاسم"] == app.CAST_NAME for i in app.invoices.values()) else dict(row="19", sarf="9", qabd="8", day=5))
moved("وارد", inbound, window(ed_in), dict(no="88", day=5))
moved("قيد", journal, window(ed_je), dict(day=5, v="4"))
PERIOD_ANSWER[0] = None

# ═══ ٨) حذف اسم عامل ═══
period(CUR); kh = {p: app.get_actual_section_khayas("المصنعين", target_month=p) for p in (PREV, CUR)}; tr = app.treasury_ledger(PREV)[2]
app.delete_worker_from_db("خالد", "المصنعين"); app.recalculate_all(); pump(0.1)
ok({p: app.get_actual_section_khayas("المصنعين", target_month=p) for p in (PREV, CUR)} == kh and app.treasury_ledger(PREV)[2] == tr, "حذف اسم عامل: خياس كل الشهور والخزينة كما كانت")
ok(in_ledger(PREV, "خالد", "13") is True, "وصفوفه تظهر في شهره الماضي")
nxt = f"{Y + (M == 12)}-{M % 12 + 1:02d}"; period(nxt); goto("مراحل التصنيع", "المصنعين")
ok("خالد" not in [app.clean_name(v) for v in app.combo_op_name.cget("values")], "ولا يظهر في قائمة شهرٍ ليس له فيه شيء"); period(CUR)
app.undo_last_action(); ok(not app.retired_workers().get("المصنعين"), "والتراجع يعيد الاسم")
app.delete_worker_from_db("خالد", "المصنعين"); reload_keep_undo(); period(CUR); ok(in_ledger(PREV, "خالد", "13") is True, "وبعد إغلاق البرنامج وفتحه كذلك"); app.unretire_worker("خالد", "المصنعين")

# ═══ ٩) «🔍 صفوف ناقصة» ═══
period(PREV); base_missing = {g["sig"] for g in app.missing_rows()}; period(CUR)
r = fresh(None, "51", CUR, PREV); a = r[0]["رقم الفاتورة"]                                      # سُجّل في الحالي بتاريخ الماضي
old = next(i for i, v in app.invoices.items() if v["period"] == PREV and v["set_number"] == "12" and v["الاسم"] == "أحمد"); was = shape(app.invoices[old]); row12 = app.invoices[old]["row_number"]
period(PREV); ledger("المصنعين", "أحمد", row12); press("🗑️ حذف")                              # حُذف صفٌّ من الماضي بعد انتهائه
with sqlite3.connect(app.db_path) as c: c.execute("DELETE FROM names WHERE name = 'سالم'")        # اسمٌ حُذف بنسخةٍ قبل هذه
app.categories["المركبين"].remove("سالم"); app.recalculate_all(); period(CUR); period(PREV)
M_ = [g for g in app.missing_rows() if g["sig"] not in base_missing]; kinds = sorted({g["kind"] for g in M_})
ok(kinds == ["deleted", "elsewhere", "name"], f"الثلاثة تظهر بمكانها: {[(g['kind'], g['name'], g['row'], g['what'][:40]) for g in M_]}")
ok(app.btn_missing_rows.winfo_manager() and str(len(app.missing_rows())) in app.btn_missing_rows.cget("text"), f"والزر في صف الفترة: «{app.btn_missing_rows.cget('text')}»")
w = app.open_missing_rows_window(); pump(0.2); w._back(M_); pump(0.1)
left = [g for g in app.missing_rows() if g["sig"] not in base_missing]
back = {"نُقل": app.invoices[a]["period"] == PREV, "استُعيد": any(shape(i)[:5] == was[:5] for i in app.invoices.values()), "الاسم": in_ledger(PREV, "سالم", "11", "المركبين")}
ok(not left and set(back.values()) == {True}, f"و«إعادة» ترجعها كلها إلى شهرها {back} {[(g['kind'], g['what']) for g in left]}")
w.destroy(); period(CUR); ok(not app.btn_missing_rows.winfo_manager(), "وفي الشهر الحالي لا زر")
ok(not mem_equals_db() and not integrity(), f"والذاكرة = القاعدة والحسابات سليمة {mem_equals_db()[:2]} {integrity()[:2]}")

# ═══ ١٠) رقم حركةٍ في القاعدة لا تعرفه الذاكرة: لا يُكتب فوقه من أي مسار ═══
def foreign():
    k = app.invoice_counter + 1
    with sqlite3.connect(app.db_path) as c: c.execute("INSERT INTO invoices (invoice_id,date_time,name,op_type,weight,before_w,after_w,note,settled_status,trees_count,set_number,row_number,manual_no,period,sale_kind) VALUES (?,?,?,?,?,0,0,'','ACTIVE',0,'77','9','',?,'')", (k, f"{PREV}-15 10:00:00", "خالد", "صرف ذهب", 77.0, PREV))
    return k


for title, act in (("خانةٌ جديدة من نافذة الصف", lambda: edit_row("المصنعين", "أحمد", next(i.get("row_number") for i in app.invoices.values() if i["الاسم"] == "أحمد" and i["period"] == CUR), سلك_راجع="1")), ("إقفال خياس", lambda: app.close_khayas_box("المصنعين")), ("قيد يومي", lambda: journal(day=6))):
    k = foreign(); act(); pump(0.05); ok(db("SELECT name, weight FROM invoices WHERE invoice_id = ?", k) == [("خالد", 77.0)], f"{title}: حركةٌ أخرى بالرقم نفسه تبقى كما هي {db('SELECT name, weight FROM invoices WHERE invoice_id = ?', k)}")
