# قالب رقم التشغيل، والتتبع، ونسب الخياس، وإقفال المصنعين/المركبين، والمكائن، ونقل الأقسام، وتصفير البيانات
def rows(**k): return [i for i in app.invoices.values() if all(i.get(a) == b for a, b in k.items())]


for cat, nm in (("المصنعين", "أحمد"), ("المركبين", "سالم"), ("الموردين", "زبون")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
app.recalculate_all()


def tpl():
    goto("قالب رقم التشغيل"); app.update()


def mfg(sn, sarf, work):
    def go():
        tpl(); m = app._sb_state["mfgp"]; m["name"].set("أحمد"); fill(m["set"], sn); fill(m["sarf"], sarf); fill(m["work"], work); app.sb_mfg_submit()
    return go


op("القالب: صرف وقبض المصنّع", mfg("900", "60", "58"), lambda: len(rows(الاسم="أحمد", set_number="900")) == 2 and app.sb_load("900") is not None or [(i["الاسم"], i["النوع"], i["الوزن"], i["set_number"]) for i in rows()])
op("القالب: وزنٌ خطأ لا يُرحَّل", mfg("901", "60", "5..8"), lambda: not rows(set_number="901"), expect_warn=True)
fill(app._sb_state["mfgp"]["sarf"], ""); fill(app._sb_state["mfgp"]["work"], ""); fill(app._sb_state["mfgp"]["set"], ""); PRE = None
CELLS = app.SB_POST_CELLS; print("   خانات الترحيل:", CELLS)


def cells(sn, asm=None, **vals):
    def go():
        tpl(); app.sb_show(sn); app.sb_set_editing(True); app.update()
        if asm: app.sb_put("assembler", asm); assert app.sb_commit_cell("assembler", asm) is not False
        for k, v in vals.items(): assert app.sb_commit_cell(k, str(v)), (k, v, shown[-1:])
    return go


FIELD = {v: k for k, v in CELLS.items()}
print("   ", FIELD)
A_IN, A_OUT = (next(k for k, v in CELLS.items() if x in str(v)) for x in ("asm_in", "asm_out")) if any("asm_in" in str(v) for v in CELLS.values()) else (None, None)
if A_IN:
    op("القالب: صرف المركّب وقبضه", cells("900", "سالم", **{A_IN: 57.5, A_OUT: 57}), lambda: len(rows(الاسم="سالم")) == 2 or [(i["الاسم"], i["النوع"], i["الوزن"]) for i in rows()])
P2 = [k for k, v in CELLS.items() if "p2" in str(v) or "p2" in str(k)]
if len(P2) == 2:
    op("القالب: بوليش 2 قبل وبعد", cells("900", **{P2[0]: 57, P2[1]: 56.4}), lambda: app.sb_polish2_khayas("900") == 0.6 or app.sb_polish2_khayas("900"))
op("القالب: توليد الطقم", lambda: (tpl(), app.sb_show("900"), app.sb_produce_current()), lambda: app.sb_load("900")["status"] == app.SB_READY, undo=False)


def close_split(cat): return lambda: app.close_khayas_box(cat)


op("إقفال خياس المصنعين", close_split("المصنعين"), lambda: abs(app.get_current_unclosed_khayas("المصنعين")) < 0.005)
op("نسبة الخياس العامة 9 و5 من هذه الفترة", lambda: (app.set_allowance_rates(CUR, 0.009, 0.005), app.recalculate_all()), lambda: app.allowance_rates(CUR) == (0.009, 0.005), undo=False)
op("نسبةٌ لعاملٍ وحده", lambda: (app.set_allowance_rates(CUR, 0.01, 0.006, worker="أحمد"), app.recalculate_all()), lambda: app.allowance_rates(CUR, "أحمد") == (0.01, 0.006), undo=False)
op("إلغاء نسبة العامل", lambda: (app.set_allowance_rates(CUR, 0, 0, worker="أحمد", reset=True), app.recalculate_all()), lambda: app.allowance_rates(CUR, "أحمد") == (0.009, 0.005), undo=False)


def track():
    goto("مراحل التصنيع", app.SET_TRACK_KEY); app.set_polish_before("900", 57.2) if hasattr(app, "set_polish_before") else None


op("حذف القالب بحركاته أو بلا حركاته", lambda: (tpl(), app.sb_show("900"), app.sb_delete_current()), lambda: app.sb_load("900") is None)


# ═══ تصفير البيانات (آخرها) ═══
def clear():
    b = next(x for x in walk(app.top_frame) if isinstance(x, ctk.CTkButton) and "تصفير البيانات" in str(x.cget("text")))
    import tkinter.simpledialog as sd
    real = ctk.CTkInputDialog
    ctk.CTkInputDialog = type("D", (), {"__init__": lambda s, **k: None, "get_input": lambda s: "تصفير"})
    try: b.invoke()
    finally: ctk.CTkInputDialog = real


if BUILD == "rageh-CLIENT.py":
    op("تصفير البيانات", clear, lambda: not app.invoices or len(app.invoices), undo=False)
