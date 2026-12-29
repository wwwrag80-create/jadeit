# -*- coding: utf-8 -*-
"""(2.17) كل عملية في كل شاشة على البرنامج الحقيقي بخاناته وأزراره (HOME نظيف):
    HOME=<مجلد فارغ> xvfb-run -a -s "-screen 0 1366x768x24" python e2e/all_ops_e2e.py <desktop_sync> <build> <مجموعة>
المجموعات: workers casting books editbooks editrows editstages editlink layout names sales saleedit sets buttons
لكل عملية (إضافة، تعديل، حذف، نقل، إقفال، تغيير اسم…):
  ١) نتيجتها هي المطلوبة (تحققٌ خاص بها)                      ٢) الذاكرة = القاعدة لكل حركة
  ٣) كل الشاشات الست عشرة بأقسامها = ما يظهر بعد إعادة التحميل  (لا شاشة على رقمٍ قديم)
  ٤) الخزينة والأقسام = حسابٌ مستقل من القاعدة مباشرة + فحص سلامة الحسابات
  ٥) التراجع يعيد القاعدة وكل الشاشات حرفياً كما كانت، ثم تُعاد العملية ونكمل عليها"""
import importlib.util, os, re, sys, time, sqlite3
DESK, BUILD, GROUP = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, DESK); os.chdir(DESK)
import tkinter as tk
import tkinter.messagebox as mb
from tkinter import ttk
shown, asked, NO = [], [], ["طباعة", "طباعة السند"]          # NO: أسئلةٌ جوابها «لا» (الطباعة)


EARLY = []                                # (2.17.6) رسالةٌ أو سؤال والعملية لم تُختم بعد: لو انقطع الجهاز والرسالة مفتوحة لأُلغيت عمليةٌ مكتملة


def _early(title):
    a = globals().get("app")
    if a is not None and a.__dict__.get("_guard_on") and title not in EARLY: EARLY.append(title)


def _say(kind):
    return lambda title="", message="", **k: (_early(title), shown.append((kind, title, message)))[1]


mb.showinfo, mb.showwarning, mb.showerror = _say("info"), _say("warn"), _say("error")
mb.askyesno = lambda title="", message="", **k: (_early(title), asked.append((title, message)), title not in NO)[2]
spec = importlib.util.spec_from_file_location("app", os.path.join(DESK, BUILD))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
errors = []
mod.log_cloud_error = lambda *a, **k: errors.append(" ".join(str(x) for x in a)[:200])
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
import customtkinter as ctk
G = mod.GoldSystemApp
for n in ("schedule_cloud_backup", "run_cloud_sync_cycle", "check_unclosed_previous_periods", "schedule_permission_refresh", "_print_file",
          "_open_file", "start_live_view", "live_auto_tick"):
    if hasattr(G, n):
        setattr(G, n, lambda self, *a, **k: None)
CID = "11111111-2222-3333-4444-555555555555"
os.makedirs(os.path.dirname(mod.client_db_path(CID)), exist_ok=True)
PERIOD_ANSWER, period_asked = [None], []            # جواب «في أي فترة يُسجَّل؟»: None ← المعروضة، أو "date" ← شهر التاريخ، أو "cancel"
G.ask_period_choice = lambda self, month, shown, parent=None: (period_asked.append((month, shown)), {
    None: shown, "date": month, "cancel": None}[PERIOD_ANSWER[0]])[1]
app = G(client_id=CID, client_name="مصنع", initial_can_edit=True)
app.geometry(os.environ.get("GEO", "1366x768") + "+0+0")
app.report_callback_exception = lambda t, v, tb: errors.append("".join(__import__("traceback").format_exception(t, v, tb))[-600:])
results, T0 = [], time.time()


def ok(c, m):
    results.append(bool(c)); print(("✔ " if c else "✘ ") + m, flush=True)


def pump(secs=0.05):
    end = time.time() + secs
    while True:
        app.update()
        if time.time() >= end:
            return
        time.sleep(0.01)


def walk(w):
    out, stack = [], [w]
    while stack:
        x = stack.pop(0); out.append(x); stack.extend(x.winfo_children())
    return out


def fill(e, v):
    if isinstance(e, tuple): e = e[0]
    if isinstance(e, ctk.CTkComboBox): return e.set(str(v))
    e.delete(0, "end"); e.insert(0, str(v))


def db(sql, *a):
    with sqlite3.connect(app.db_path) as c:
        return c.execute(sql, a).fetchall()


def dialog(fn, *a):
    """يفتح النافذة ويرجعها"""
    before = set(app.winfo_children())
    fn(*a); pump(0.15)
    new = [w for w in app.winfo_children() if w not in before and isinstance(w, ctk.CTkToplevel)]
    assert new, f"لم تُفتح نافذة: {fn} {shown[-1:]}"
    return new[-1]


def entries(win):
    """{عنوان الخانة: الخانة} — ومعها مفتاحٌ بترتيبها (الخانات المكتوبة وخانات الاختيار)"""
    out = {}
    for i, e in enumerate(w for w in walk(win) if isinstance(w, (ctk.CTkEntry, ctk.CTkComboBox))):
        # العنوان: الذي في العمود نفسه فوق الخانة مباشرة (شبكة نوافذ التعديل)، وإلا أول عنوانٍ بجوارها
        g = tk.Grid.grid_info(e) if e.winfo_manager() == "grid" else {}
        sib = [x for x in e.master.winfo_children() if isinstance(x, ctk.CTkLabel)]
        lab = next((x for x in sib if g and x.winfo_manager() == "grid" and tk.Grid.grid_info(x).get("column") == g["column"]
                    and tk.Grid.grid_info(x).get("row") == g["row"] - 1), None) or (sib[0] if sib and not g else None)
        out.setdefault(str(lab.cget("text")).strip(" :") if lab is not None else "", e); out[i] = e
    return out


def click(win, text):
    b = [w for w in walk(win) if isinstance(w, ctk.CTkButton) and text in str(w.cget("text"))]
    assert b, f"لا زر «{text}» في النافذة: {[w.cget('text') for w in walk(win) if isinstance(w, ctk.CTkButton)]}"
    b[0].invoke(); pump(0.1)


def pick(combo, value):
    """اختيارٌ من القائمة كما يفعل المستخدم (بأمرها)"""
    combo.set(value)
    cmd = getattr(combo, "_command", None)
    if cmd: cmd(value)
    pump(0.02)


def row_of(tree, **want):
    """أول صف تطابق أعمدته (بمعرّف العمود) المطلوب"""
    for i in tree.get_children(""):
        vals = dict(zip(tree["columns"], [str(v) for v in tree.item(i, "values")]))
        if all(str(v) in vals.get(k, "") for k, v in want.items()):
            return i
    return None


def select(tree, iid):
    assert iid is not None, f"الصف غير موجود: {[tree.item(i, 'values') for i in tree.get_children('')][:4]}"
    tree.selection_set(iid); tree.focus(iid); pump(0.02)


# ═══ حالة القاعدة ═══
VOLATILE = ("draft", "window", "geometry", "backup", "last_", "usb", "live_", "sort", "seen", "theme", "gold_price", "update")


def dbstate():
    cols = app.INVOICE_COLUMNS
    inv = {r[0]: tuple("" if v is None else v for v in r) for r in db(f"SELECT {cols} FROM invoices")}
    names = sorted(db("SELECT name, category FROM names"))
    sets = {k: v for k, v in db("SELECT key, value FROM settings") if not any(x in str(k).lower() for x in VOLATILE)}
    return inv, names, sets


def mem_equals_db():
    bad = []
    rows = {r[0]: r for r in db(f"SELECT {app.INVOICE_COLUMNS} FROM invoices")}
    if set(rows) != set(app.invoices):
        bad.append(f"حركات القاعدة {len(rows)} والذاكرة {len(app.invoices)}: {sorted(set(rows) ^ set(app.invoices))[:5]}")
    norm = lambda v: "" if v is None else (round(v, 4) if isinstance(v, float) else v)
    for i, r in rows.items():
        if i in app.invoices:
            a, b = app.invoice_from_row(r), app.invoices[i]
            d = {k: (a.get(k), b.get(k)) for k in a if (norm(a.get(k)) or 0) != (norm(b.get(k)) or 0)}
            if d: bad.append(f"حركة {i}: {d}")
    return bad


# ═══ ما يراه المستخدم في كل الشاشات ═══
def tree_rows(t):
    # بمعرّفات الأعمدة لا عناوينها: العنوان يُختصر أو يطول حسب العرض المتاح
    out, stack = [tuple(str(c) for c in t["columns"])], list(t.get_children(""))
    while stack:
        i = stack.pop(0)
        out.append((str(t.item(i, "text")),) + tuple(str(v) for v in t.item(i, "values")))
        stack = list(t.get_children(i)) + stack
    return out


# رسائل الحالة المؤقتة، ورقم القيد التالي (الأرقام لا تُعاد بعد حذفٍ أو تراجع — بقصد)
SKIP_TEXT = re.compile(r"^✅|^✏️ تم|^🗑️ تم|^↩️|^# \d+$")


def see(root):
    out = []
    for w in walk(root):
        try:
            if isinstance(w, ttk.Treeview):
                if w.winfo_ismapped(): out.append(("جدول", tuple(tree_rows(w))))
            elif isinstance(w, ctk.CTkLabel) and w.winfo_ismapped():
                t = str(w.cget("text")).strip()
                if any(ch.isdigit() for ch in t) and not SKIP_TEXT.match(t): out.append(("نص", t))
            elif isinstance(w, (ctk.CTkComboBox, ctk.CTkOptionMenu)) and w.winfo_ismapped():
                out.append(("قائمة", tuple(w.cget("values")), w.get()))
        except tk.TclError:
            pass
    return out


SCREENS = [s[0] for s in app.SIDEBAR_PRIMARY + app.SIDEBAR_SECONDARY]


def look():
    """{الشاشة: ما يظهر فيها} — بفتحها كما يفتحها المستخدم"""
    out, tv = {}, app.tabview
    keep = (tv.current_screen, tv.visible, getattr(app, "current_op_stage", None), getattr(app, "current_view_cat", None))
    for n in SCREENS:
        app.navigate_to_screen(n); app.update(); app.update()
        if n == "الوارد" and app.in_type.get() != "ذهب": pick(app.in_type, "ذهب")
        if n == "قالب رقم التشغيل" and (getattr(app, "_sb_state", None) or {}).get("mfgp"): app._sb_state["mfgp"]["name"].set("")
        if n == "كشف حساب" and app.statement_range() != ("", ""):          # اختيار اسمٍ في شاشةٍ أخرى يفتح كشفه بفترته
            app.set_statement_range("", ""); app.kh_account_name.set("المصنع"); app.refresh_account_statement()
        if n == "الرصيد الافتتاحي" and app.opening_type.get() != "ذهب": pick(app.opening_type, "ذهب")
        if n == "مراحل التصنيع":
            for st in ["المصنعين", "المركبين"] + [c for c in app.get_all_stage_categories() if not app.box_hidden(c)]:
                app.switch_op_stage(st); app.update()
                if st == "الكاستنج":
                    for m in reversed(app.CAST_OPERATIONS):
                        app.cast_op.set(m); app.cast_op._command(m); app.update(); out[f"{n}/{st}/{m}"] = see(tv._wrappers[n])
                    continue
                if st == "التلميع/البف":
                    for m in ("ليزر", "فاقد"):
                        app.pbuff_op.set(m); app.pbuff_op._command(m); app.update(); out[f"{n}/{st}/{m}"] = see(tv._wrappers[n])
                    continue
                out[f"{n}/{st}"] = see(tv._wrappers[n])
                if st in ("المصنعين", "المركبين"):
                    for nm in list(app.categories.get(st, []))[:3]:
                        pick(app.combo_op_name, app.rtl(nm)); app.update()
                        out[f"{n}/{st}/{nm}"] = see(tv._wrappers[n])
        elif n == "صناديق الخياس":
            for c in ["المصنعين", "المركبين"] + list(app.get_all_stage_categories()):
                if app.box_hidden(c): continue
                app.switch_category_view(c); app.update(); out[f"{n}/{c}"] = see(tv._wrappers[n])
        elif n == "المبيعات":
            if app.current_sale_kind() != "ذهب" and not app.pending_sale_rows: app.request_sale_kind("ذهب")
            for sub in SUBTABS:
                app.switch_sales_subtab(sub); app.update()
                if sub == "العمليات":
                    app.switch_sales_ops_kind("الماس"); app.update(); out[f"{n}/{sub}/الماس"] = see(tv._wrappers[n]); app.switch_sales_ops_kind("ذهب"); app.update()
                out[f"{n}/{sub}"] = see(tv._wrappers[n])
        else:
            out[n] = see(tv._wrappers[n])
        for attr, getter in getattr(app, "SCREEN_NAME_LISTS", {}).get(n, ()):       # القائمة = الأسماء المسجّلة الآن
            if list(getattr(app, attr).cget("values")) != list(getattr(app, getter)()): out[f"{n}/قائمة {attr}"] = time.time()
    app.show_home_screen(); app.update(); out["الرئيسية"] = see(app.top_frame) + see(app.home_frame)
    return out


SUBTABS = ("المبيعات", "العمليات", "المعلقات")


def differ(a, b):
    out = []
    for k in a:
        if k not in b: out.append(f"{k}: غابت"); continue
        if a[k] == b[k]: continue
        x = [i for i in a[k] if i not in b[k]][:2]; y = [i for i in b[k] if i not in a[k]][:2]

        def small(p, q):
            if p and q and p[0][0] == q[0][0] == "جدول":
                r1 = [r for r in p[0][1] if r not in q[0][1]][:2]; r2 = [r for r in q[0][1] if r not in p[0][1]][:2]
                return f"{r1} ⇄ {r2}"
            return f"{str(p)[:300]} ⇄ {str(q)[:300]}"
        out.append(f"{k}: {small(x, y)}")
    return out


# ═══ حسابٌ مستقل من القاعدة وحدها ═══
def r2(x): return round(x + 1e-9 * (1 if x >= 0 else -1), 2)


def independent(period):
    """الخزينة والأقسام للفترة من صفوف القاعدة مباشرة، بالمعادلات المعتمدة مكتوبةً هنا من جديد"""
    rows = [dict(zip(("id", "dt", "name", "type", "w", "b", "a", "note", "st", "trees", "set", "row"), r))
            for r in db("SELECT invoice_id,date_time,name,op_type,weight,before_w,after_w,note,settled_status,trees_count,set_number,row_number "
                        "FROM invoices WHERE period = ? AND settled_status = 'ACTIVE'", period)]
    r8, r4 = app.allowance_rates(period)
    out = {}
    for cat in ("المصنعين", "المركبين"):
        total = 0.0                       # القسم: إجمالي (ذهب/باقي) − المرجع ٧٥٠ − الخياس الموجب وحده (المعادلة المعتمدة)
        for nm in app.categories[cat]:
            mine = [r for r in rows if r["name"] == nm]
            s = lambda t: sum(r["w"] for r in mine if r["type"] == t)
            wr8, wr4 = app.allowance_rates(period, nm)
            raji = 0.0
            for rn in {r["row"] for r in mine}:
                rr = [r for r in mine if r["row"] == rn]
                wire = sum(r["w"] for r in rr if r["type"] == "السلك الراجع"); car = [r["w"] for r in rr if r["type"] == "العيار بعد الفحص"]
                raji += round(wire * (car[-1] if car else 0) / 750, 3) if wire else 0.0       # كل صفٍّ بثلاث خانات، والمجموع بخانتين
            raji = r2(raji)
            if cat == "المصنعين":
                left = r2(s("صرف ذهب") - s("قبض ذهب") - s("البوليش") + s("الليز") - s("المفنش ٨ بالالف") - s("المفنش ٤ بالالف"))
                net = r2(left - r2(s("المفنش ٨ بالالف") * wr8) - r2(s("المفنش ٤ بالالف") * wr4))
            else:
                left = r2(s("صرف ذهب") - s("قبض ذهب") + s("الليز")); net = r2(left - r2(s("قبض ذهب") * wr8))
            out[(cat, nm)] = r2(raji - net); total += left - raji - max(0.0, r2(raji - net))
        out[cat] = r2(total)
    for box, (s_t, q_t) in {"الكاستنج": ("صرف كاستنج", "قبض كاستنج"), "التلميع": ("صرف تلميع", "قبض تلميع"),
                            "التلميع/البف": ("صرف تلميع بف", "قبض تلميع بف")}.items():
        acc = app.get_box_account_name(box)                # والإقفال بقيدٍ يومي على حساب الصندوق
        shut = sum((1 if r["type"] == "قيد يومي دائن" else -1) * r["w"] for r in rows if r["name"] == acc and str(r["type"]).startswith("قيد يومي"))
        out[box] = r2(sum(r["w"] for r in rows if r["type"] == s_t) - sum(r["w"] for r in rows if r["type"] == q_t) - shut)
    out["وارد"] = r2(sum(r["w"] for r in rows if r["type"] == "وارد ذهب (عيار 18)" and not (r["trees"] == 1.0 and r["note"] == "قيد افتتاحي")))
    out["مبيعات"] = r2(sum(r["w"] for r in rows if r["type"] in ("مبيعات ذهب", "مبيعات ذهب مع الماس", "صادر ذهب")))
    return out


def numbers_ok(period):
    ind, bad = independent(period), []
    for k, v in ind.items():
        if isinstance(k, tuple):
            got = app.calculate_single_ledger(k[1], k[0], target_month=period)["الخياس"]
        elif k in ("المصنعين", "المركبين"):
            got = app.get_actual_section_khayas(k, target_month=period)
        elif k in ("الكاستنج", "التلميع", "التلميع/البف"):
            m, d = app.get_stage_totals_for_month(k, period); got = r2(m - d)
        elif k == "وارد":
            got = r2(sum(a for _i, b, a, _r in app.treasury_ledger(period)[1] if b == "inbound"))
        else:
            got = r2(-sum(a for _i, b, a, _r in app.treasury_ledger(period)[1] if b == "sales"))
        if abs(got - v) > 0.011: bad.append(f"{k}: البرنامج {got} والمستقل {v}")
    # الخزينة: افتتاح الفترة + كل حركاتها − خياس المصنعين والمركبين، واللوحة = الدفتر
    comp = app.treasury_ledger(period)
    lab = str(app.lbl_live_treasury.cget("text"))
    if period == app.current_display_month and f"{mod.en(comp[2])}" not in lab: bad.append(f"لوحة الخزينة «{lab}» والدفتر {comp[2]}")
    return bad


def integrity():
    res, _n = app.run_integrity_checks()
    return [f"{g}: {v[1][:2]}" for g, v in res.items() if v[1]]


def reload_keep_undo():
    stack, month = app._undo_stack, app.current_display_month
    app.load_data_from_db(); app.current_display_month = month
    app.recalculate_all(); app._undo_stack = stack; app._undo_open = None; app.update_undo_buttons()


def norm_db(s):
    """بلا أرقام الحركات والساعة: لمقارنة العملية المُعادة بالأولى"""
    return sorted(tuple(str(x)[:10] if j == 1 else re.sub(r"^JE-\d+$", "JE", str(x)) for j, x in enumerate(r))[1:]
                  for r in s[0].values()), s[1]


PRE = None


def op(title, do, check=None, undo=True, expect_warn=False):
    """العملية بكل فحوصها. undo=False: ما لا يُتراجع عنه بقصد"""
    global PRE
    t0 = time.time()
    if PRE is None: PRE = look()
    before, view0, month0 = dbstate(), PRE, app.current_display_month
    shown.clear(); errors.clear()
    try:
        do(); pump(0.05)
        said = check() if check else True
    except Exception as e:
        import traceback
        ok(False, f"{title}: {type(e).__name__} {e} | {traceback.format_exc()[-500:]}"); PRE = None
        for w in list(app.winfo_children()):
            if isinstance(w, ctk.CTkToplevel): w.destroy()
        return
    warns = [f"{t}: {m[:120]}" for k, t, m in shown if k in ("warn", "error")]
    after = dbstate()
    problems = []
    if said is not True and said is not None: problems.append(f"النتيجة ليست المطلوبة: {said}")
    if bool(warns) != bool(expect_warn): problems.append(f"تنبيهات {warns}")
    if errors: problems.append(f"خطأ في السجل: {errors[:2]}")
    problems += mem_equals_db()[:3]
    problems += numbers_ok(app.current_display_month) + integrity()
    A = look()
    reload_keep_undo()
    B = look()
    problems += [f"شاشة على قيمةٍ قديمة — {x}" for x in differ(A, B)[:4]]
    if undo and before != after:
        n = len(app._undo_stack)
        app.undo_last_action(); pump(0.05)
        if app.current_display_month != month0:            # عمليةٌ نقلت المستخدم إلى فترةٍ أخرى: يعود إليها كما يفعل بنفسه
            app.current_display_month = month0; app.update_period_selector(); app.on_period_changed(month0); pump(0.2)
        now = dbstate()
        # الاسم الذي أضافته العملية يبقى مسجّلاً بعد التراجع عنها (بلا حركات) — وما سواه يعود حرفياً
        if (now[0], now[2]) != (before[0], before[2]) or set(before[1]) - set(now[1]):
            lost = [(before[0].get(i), now[0].get(i)) for i in set(before[0]) | set(now[0]) if before[0].get(i) != now[0].get(i)]
            problems.append(f"التراجع لم يُعد القاعدة: حركات {lost[:2]} أسماء {set(before[1]) ^ set(now[1])} إعدادات "
                            f"{[k for k in set(before[2]) | set(now[2]) if before[2].get(k) != now[2].get(k)]}")
        U = look()
        problems += [f"بعد التراجع — {x}" for x in differ(view0, U)[:4]]
        problems += [f"بعد التراجع: {x}" for x in mem_equals_db()[:2]]
        shown.clear(); do(); pump(0.05)
        again = dbstate()
        if norm_db(again) != norm_db(after): problems.append("إعادة العملية بعد التراجع لم تعطِ النتيجة نفسها")
        PRE = look()
    else:
        PRE = B
    ok(not problems, f"{title} ({time.time() - t0:.1f} ث)" + ("" if not problems else ":\n    " + "\n    ".join(str(p)[:700] for p in problems)))


CUR = app.current_display_month
DAY = lambda d: f"{CUR}-{d:02d}"
pump(1.0)


def last(n=1):
    return [app.invoices[i] for i in sorted(app.invoices)[-n:]]


def goto(name, stage=None):
    app.navigate_to_screen(name); app.update()
    if stage: app.switch_op_stage(stage); app.update()


if GROUP == "--profile":
    import cProfile, pstats
    look(); t = time.time(); look(); print(f"نظرة واحدة: {time.time() - t:.2f} ث")
    pr = cProfile.Profile(); pr.enable(); look(); pr.disable(); pstats.Stats(pr).sort_stats("cumulative").print_stats(28); os._exit(0)
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", GROUP + ".py"), encoding="utf-8").read(), GROUP, "exec"))
if EARLY: ok(False, f"رسائل ظهرت قبل ختم العملية (_finish_guard): {EARLY}")
print(f"{'OK' if all(results) else 'FAIL'} {GROUP} {sum(results)}/{len(results)} ({time.time() - T0:.0f} ث)", flush=True)
os._exit(0 if all(results) else 1)
