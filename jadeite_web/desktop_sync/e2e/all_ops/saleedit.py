# (2.17) فاتورة المبيعات: كل خانةٍ في الإصدار تُضاف أو تُغيَّر أو تُمسح بالتعديل = الفاتورة نفسها لو صدرت من البداية بقيمها
# في كل ما تؤثر فيه: الحركات، والمبيعات الصادرة، والخزينة وتفصيلها، والأرصدة، والقالب، والتتبع، وربح الطقم، والسند والتذكرة وبيانات الطباعة
# SALE_STATES / SALE_KINDS (اختياري): لتوزيع الحالات على عملياتٍ متوازية
SUP = "زبون"
for cat, nm in (("المصنعين", "أحمد"), ("المركبين", "سالم"), ("الموردين", SUP), ("الموردين", "زبون ثانٍ")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
app.recalculate_all()
PREV = f"{int(CUR[:4]) - (CUR[5:] == '01')}-{(int(CUR[5:]) - 2) % 12 + 1:02d}"
BASE = app.db_path + ".base"
FULL = {"ذهب": dict(gold="20", gems="1", stones="2", khayas="0.35", khayas_polish="0.25", khayas_assembler="0.15", row_note="بيان السطر"),
        "الماس": dict(gold="20", stones="2", diamond="0.6", khayas="0.35", khayas_polish="0.25", khayas_assembler="0.15", row_note="بيان السطر")}
OTHER = dict(gold="21.5", gems="1.4", stones="3", diamond="0.9", khayas="0.6", khayas_polish="0.4", khayas_assembler="0.3", row_note="غيره")
EDITOR = dict(gold="الذهب", gems="الفصوص", stones="الأحجار", diamond="الماس", khayas="خياس بوليش 2", khayas_polish="خياس البوليش",
              khayas_assembler="خياس المركب", row_note="البيان")
STATES = {"رقم عادي": "901", "قبل البوليش مسجّل": "902", "له قالب": "903", "قالب فيه بوليش 2": "904", "عند المركّب": "905", "بلا رقم تشغيل": ""}


def mv(typ, w, name, sn, row=""):
    app.invoice_counter += 1; i = app.invoice_counter
    r = {"رقم الفاتورة": i, "التاريخ": f"{app.current_display_month}-02 08:00:00", "الاسم": name, "النوع": typ, "الوزن": w, "البيان": "-", "settled_status": "ACTIVE",
         "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0, "set_number": sn, "row_number": row}
    app.invoices[i] = r; app.save_invoice_to_db(i, r)


def world(state, p2, month):
    """قاعدةٌ جديدة لهذه الحالة: ما سُجّل لرقم التشغيل قبل البيع"""
    a, b = (app.db_path, BASE) if not os.path.exists(BASE) else (BASE, app.db_path)
    x, y = sqlite3.connect(a), sqlite3.connect(b); x.backup(y); x.close(); y.close()          # كاملةً ولو كانت في وضع WAL
    app.load_data_from_db()
    app.current_display_month = month; app.pending_sale_rows.clear(); shown.clear(); errors.clear()
    if state == "قبل البوليش مسجّل": app.set_setting(app.POLISH_BEFORE_PREFIX + "902", "22.00")
    elif state == "له قالب": app.sb_save(app.sb_new_record("903"))
    elif state == "قالب فيه بوليش 2":
        app.sb_save(app.sb_new_record("904")); mv(app.SB_P2_IN, round(20.6 + p2, 2), app.SB_NAME, "904"); mv(app.SB_P2_OUT, 20.6, app.SB_NAME, "904")
    elif state == "عند المركّب": mv("صرف ذهب", 30, "سالم", "905", "9"); mv("قبض ذهب", 29.5, "سالم", "905", "9")
    app.recalculate_all()


def issue(kind, sn, vals, note="بيان الفاتورة", name=SUP, no="77", day="10", more=()):
    app.switch_sales_subtab("المبيعات"); app.request_sale_kind(kind); app.sale_name.set(name); fill(app.sale_invoice_num, no)
    fill(app.sale_date, f"{app.current_display_month}-{day}"); fill(app.sale_note, note)
    for line_sn, line in ((sn, vals),) + tuple(more):
        fill(app.sale_set_number, line_sn); app.autofill_assembler_khayas()
        for k in FULL[kind]: fill(getattr(app, "sale_" + k), line.get(k, ""))
        app._auto_compute_stones_discount(); app.stage_sale_row()
    app.commit_sale_invoice(); app.update()
    assert any(i.get("رقم الفاتورة اليدوي") == no for i in app.invoices.values()), f"لم تصدر: {shown[-1:]}"


ALL = ["رقم الصف", "رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "الماس", "الأحجار بعد الخصم", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"]
key77 = lambda: next(iter(app.sales_ops_map.values()))          # فاتورةٌ واحدة في كل تجربة


def opened(kind):
    app.switch_sales_subtab("العمليات"); app.switch_sales_ops_kind(kind); app.update()
    w = dialog(app.open_sale_invoice_editor, key77()); ds = walk(w)
    lab = next(x for x in ds if isinstance(x, ctk.CTkLabel) and x.cget("text") == "رقم التشغيل"); kids = lab.master.winfo_children()
    e = {x.cget("text"): kids[i + 1] for i, x in enumerate(kids) if isinstance(x, ctk.CTkLabel) and x.cget("text") in ALL}
    t = next(x for x in ds if isinstance(x, ttk.Treeview)); t.selection_set(t.get_children()[0]); click(w, "تحميل السطر")
    return w, e, t


def edit_head(kind, line=None, drop=None, **vals):
    """رأس الفاتورة (name/no/date/note)، أو إضافة سطر، أو حذف سطر"""
    w, e, t = opened(kind); click(w, "تفريغ الخانات")
    ents = [x for x in walk(w) if isinstance(x, (ctk.CTkEntry, ctk.CTkComboBox)) and x not in e.values()]
    head = {"no": ents[0], "date": ents[1], "note": next(x for x in ents[2:] if isinstance(x, ctk.CTkEntry) and not isinstance(x.master, ctk.CTkComboBox))}
    for k, v in vals.items():
        if k == "name": next(x for x in ents if isinstance(x, ctk.CTkComboBox) and SUP in x.cget("values")).set(v)
        else: fill(head[k], v)
    if line:
        fill(e["رقم التشغيل"], line[0])
        for k, v in line[1].items(): fill(e[EDITOR[k]], v)
        getattr(e["الأحجار"], "_entry", e["الأحجار"]).event_generate("<KeyRelease>")
    if drop: t.selection_set(next(i for i in t.get_children() if t.set(i, "رقم التشغيل") == drop)); click(w, "حذف السطر")
    shown.clear(); click(w, "حفظ تعديلات"); assert not w.winfo_exists(), f"لم تُحفظ: {shown[-1:]}"


def edit(kind, **vals):
    w, e, _t = opened(kind)
    for k, v in vals.items():
        assert e[EDITOR[k]].winfo_ismapped(), f"خانة «{EDITOR[k]}» لا تظهر في التعديل"
        fill(e[EDITOR[k]], v); inner = getattr(e[EDITOR[k]], "_entry", e[EDITOR[k]]); inner.event_generate("<KeyRelease>")
    shown.clear(); click(w, "حفظ تعديلات")
    assert not w.winfo_exists(), f"لم تُحفظ: {shown[-1:]}"


def clean(x):
    if isinstance(x, dict): return {str(k): clean(v) for k, v in x.items() if k not in ("ids", "first_id", "id", "رقم الفاتورة", "التاريخ", "time", "dt", "invoice_no", "ref")}
    if isinstance(x, (list, tuple, set)): return [clean(v) for v in (sorted(x, key=str) if isinstance(x, set) else x)]
    if isinstance(x, float): return round(x, 3) + 0.0
    return re.sub(r"\d\d:\d\d:\d\d", "", str(x)) if isinstance(x, str) else x


def everything(kind, sn, month):
    """كل ما تؤثر فيه الفاتورة"""
    app.recalculate_all(); app.switch_sales_subtab("العمليات"); app.switch_sales_ops_kind(kind); app.update()
    t = app.sales_ops_tree
    out = {"الحركات": sorted(tuple(str(clean(v)) for j, v in enumerate(r) if j not in (0,)) for r in dbstate()[0].values()),
           "القوالب والتتبع": {k: clean(__import__("json").loads(v)) if v[:1] == "{" else v for k, v in dbstate()[2].items() if "set_build" in k or app.POLISH_BEFORE_PREFIX in k},
           "المبيعات الصادرة": [clean(list(t.item(i, "values"))) for i in t.get_children()], "الخزينة": round(app.current_treasury_balance, 2),
           "الرصيد الحالي": round(app.current_total_gold, 2), "فصوص وأحجار": app.get_material_balance("فصوص وأحجار"), "الماس": app.get_material_balance("الماس"),
           "تفصيل الخزينة": clean(app.treasury_kind_breakdown(month)), "حساب العميل": round(app.statement_balance(SUP), 2), "حساب المبيعات": app.statement_balance("المبيعات"),
           "كشف العميل": clean([{k: v for k, v in r.items()} for r in app.get_account_ledger_rows(SUP, "", "")]), "صافي الطقوم": clean(sorted(app.get_sets_net_rows(month), key=str)),
           "خياس الطقوم": clean(app.get_set_khayas_breakdown(month)), "التقرير الشهري": clean(app.get_monthly_report_rows()),
           "بيانات الطباعة": clean([app.get_invoice_group_data(*g) for g in app.sale_invoice_groups(key77())]),
           "التذاكر": clean(app.sale_ticket_data(app.sale_invoice_groups(key77()))),
           "السند": clean([app.set_voucher_sections(app.get_invoice_group_data(*g)) for g in app.sale_invoice_groups(key77())])}
    if sn: out["قيم القالب"] = clean({k: v for k, v in app.sb_values(sn).items() if k != "sale"}); out["مباع"] = app.sb_is_sold(sn); out["تتبع"] = clean(app.set_tracking_values(sn))
    return out


def gap(a, b, path=""):
    """الفرق وحده: [المسار: المعدّلة ← الجديدة]"""
    if a == b: return []
    if isinstance(a, dict) and isinstance(b, dict): return [x for k in {**a, **b} for x in gap(a.get(k), b.get(k), f"{path}/{k}")]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b): return [x for i, (p, q) in enumerate(zip(a, b)) for x in gap(p, q, f"{path}[{i}]")]
    return [f"{path}: المعدّلة {str(a)[:160]} | الجديدة {str(b)[:160]}"]


def same(a, b): return [x for k in b for x in gap(a.get(k), b[k], k)][:6]


goto("المبيعات")
states = os.environ.get("SALE_STATES", "").split(",") if os.environ.get("SALE_STATES") else list(STATES)
kinds = os.environ.get("SALE_KINDS", "").split(",") if os.environ.get("SALE_KINDS") else ["ذهب", "الماس"]
for month in (CUR, PREV):
    for kind in kinds:
        for state in (states if month == CUR else [s for s in states if s in ("رقم عادي", "قالب فيه بوليش 2")]):
            sn, full, own = STATES[state], FULL[kind], state == "قالب فيه بوليش 2"
            t0, bad, n = time.time(), [], 0
            p2 = lambda v: float(v or 0)          # خياس بوليش 2 من القالب حيث رُحِّل له: القيمة قيمته
            world(state, p2(full["khayas"]), month); issue(kind, sn, full); fresh = everything(kind, sn, month)
            for f in full:
                try:
                    if not (own and f == "khayas"):
                        # أُصدرت بلا الخانة ثم أُضيفت
                        world(state, p2(full["khayas"]), month); issue(kind, sn, {k: v for k, v in full.items() if k != f}); without = everything(kind, sn, month)
                        edit(kind, **{f: full[f]}); n += 1; bad += [f"أُضيفت «{EDITOR[f]}» — {x}" for x in same(everything(kind, sn, month), fresh)]
                        w, e, _t = opened(kind); v = e[EDITOR[f]].get(); w.destroy()
                        if v != full[f]: bad.append(f"أُضيفت «{EDITOR[f]}» وعند الفتح مرة ثانية: {v!r}")
                        # أُصدرت كاملة ثم مُسحت
                        if f != "gold":
                            if f == "row_note":          # بيان السطر حلّ محلّ بيان الفاتورة عند الإصدار: ومسحه يتركها بلا بيان
                                world(state, p2(full["khayas"]), month); issue(kind, sn, {k: v for k, v in full.items() if k != f}, note=""); without = everything(kind, sn, month)
                            world(state, p2(full["khayas"]), month); issue(kind, sn, full); edit(kind, **{f: ""}); n += 1
                            bad += [f"مُسحت «{EDITOR[f]}» — {x}" for x in same(everything(kind, sn, month), without)]
                    # أُصدرت بقيمةٍ أخرى ثم صُحّحت
                    world(state, p2(OTHER["khayas"] if f == "khayas" else full["khayas"]), month); issue(kind, sn, dict(full, **{f: OTHER[f]})); before = dbstate()
                    edit(kind, **{f: full[f]}); n += 1; bad += [f"غُيّرت «{EDITOR[f]}» — {x}" for x in same(everything(kind, sn, month), fresh)]
                    app.undo_last_action(); app.update(); now = dbstate()
                    if (now[0], now[2]) != (before[0], before[2]): bad.append(f"غُيّرت «{EDITOR[f]}»: التراجع لم يُعدها كما كانت")
                    if errors: bad.append(f"«{EDITOR[f]}» خطأ: {errors[0][-300:]}"); errors.clear()
                except Exception as x:
                    import traceback
                    bad.append(f"«{EDITOR[f]}»: {type(x).__name__} {x} {traceback.format_exc()[-300:]}")
                    for w in list(app.winfo_children()):
                        if isinstance(w, ctk.CTkToplevel): w.destroy()
            # رأس الفاتورة وسطورها: المعدّلة = الجديدة كذلك
            plain, two = {k: v for k, v in full.items() if k != "row_note"}, ("990", {k: v for k, v in OTHER.items() if k in full and k != "row_note"})
            for what, change, want in (("الاسم", dict(name="زبون ثانٍ"), dict(name="زبون ثانٍ")), ("رقم الفاتورة", dict(no="78"), dict(no="78")),
                                       ("التاريخ", dict(date=f"{month}-12"), dict(day="12")), ("بيان الفاتورة", dict(note="بيانٌ آخر"), dict(note="بيانٌ آخر")),
                                       ("إضافة سطر", dict(line=two), dict(more=(two,))), ("حذف سطر", dict(drop="990"), {})):
                try:
                    world(state, p2(full["khayas"]), month); issue(kind, sn, plain, **want); fresh2 = everything(kind, sn, month)
                    world(state, p2(full["khayas"]), month); issue(kind, sn, plain, **(dict(more=(two,)) if what == "حذف سطر" else {})); edit_head(kind, **change); n += 1
                    bad += [f"«{what}» — {x}" for x in same(everything(kind, sn, month), fresh2)]
                except Exception as x:
                    import traceback
                    bad.append(f"«{what}»: {type(x).__name__} {x} {traceback.format_exc()[-300:]}")
                    for w in list(app.winfo_children()):
                        if isinstance(w, ctk.CTkToplevel): w.destroy()
            chk = integrity()
            ok(not bad and not chk, f"{kind} — {state} — {'هذا الشهر' if month == CUR else 'شهرٌ سابق'}: {n} تعديلاً ({time.time() - t0:.0f} ث) {chk}"
               + "".join("\n    " + b[:420] for b in bad[:14]))
