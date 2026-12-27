# شهرٌ ماضٍ مليءٌ بالصفوف في كل قسم — لاختباري past وpastfix
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))
import ast
names = {"base", "rec", "IN", "m0", "c0", "p0", "g0", "one", "four", "ED_CAST", "ED_P", "ED_G"}
for g in ("editbooks", "editrows", "editstages"):
    t = ast.parse(open(os.path.join(DESK, "e2e", "all_ops", g + ".py"), encoding="utf-8").read())
    exec(compile(ast.Module([n for n in t.body if isinstance(n, ast.FunctionDef) or (
        isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in names)], []), g, "exec"))
t = ast.parse(open(os.path.join(DESK, "e2e", "all_ops", "sales.py"), encoding="utf-8").read())
exec(compile(ast.Module([n for n in t.body if isinstance(n, ast.FunctionDef) and n.name in ("start", "line", "issue", "key_of", "ops_tab", "edit")], []), "sales", "exec"))
SUP = "مورد أ"; ALL = ["رقم الصف", "رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "الماس", "الأحجار بعد الخصم", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"]
Y, M = int(CUR[:4]), int(CUR[5:])
PREV = f"{Y - (M == 1)}-{(M - 2) % 12 + 1:02d}"
MONTH = [CUR]
DAY = lambda d: f"{MONTH[0]}-{d:02d}"


def period(p):
    """اختيار الفترة من أعلى الشاشة كما يفعل المستخدم"""
    app.combo_active_period.set(p); app.on_period_changed(p); app.update(); MONTH[0] = p


def fill_month():
    """شهرٌ كامل: صفوفٌ في كل قسم بأرقامها"""
    worker("المصنعين")(name="أحمد", day=3, note="أ", kind="زركون", set="11", صرف_ذهب="100", قبض_ذهب="40", قبض_سلاسل="5", صرف_لحام="2")
    worker("المصنعين")(name="أحمد", day=4, set="12", صرف_ذهب="60", قبض_ذهب="58")
    worker("المصنعين")(name="خالد", day=4, set="13", صرف_ذهب="70", قبض_ذهب="69")
    worker("المركبين")(name="سالم", day=6, set="11", صرف_ذهب="38", قبض_ذهب="37.5")
    worker("المركبين")(name="سالم", day=6, set="12", صرف_ذهب="57", قبض_ذهب="56.6")
    for r in ("1", "2"):
        cast(row=r, sarf="500", kind="كسر", qabd="490", rec="6", trees="4", note="ك", day=5); polish(row=r, sarf="200", qabd="199", day=5)
        pbuff(row=r, sarf="150", qabd="149", day=5); generic(row=r, sarf="40", kind="سبيكة", qabd="39", qkind="واير", day=5)
    pbuff(op_="ليزر", row="1", sarf="2", day=5); analysis(day=5)
    inbound(no="1", day=2); inbound(no="2", sup="مورد أ", kind="الماس", w="3", day=2); journal(day=8)
    issue("G1", "ذهب", ("11", dict(gold="37", gems="1", stones="3", khayas="0.4", khayas_polish="0.2", khayas_assembler="0.1")), ("12", dict(gold="50")))()


def rows_of(p):
    return {r[0]: tuple("" if v is None else v for v in r) for r in db(f"SELECT {app.INVOICE_COLUMNS} FROM invoices WHERE period = ?", p)}


def seen(p):
    period(p); out = look(); period(CUR); return out


period(PREV); fill_month(); app._undo_stack.clear(); app._undo_open = None
PAST = rows_of(PREV); print(f"   {PREV}: {len(PAST)} حركة — في {CUR}: {len(rows_of(CUR))}", flush=True)
assert len(PAST) > 40 and not rows_of(CUR), "الشهر الماضي لم يُملأ"
VIEW = seen(PREV); shown.clear(); errors.clear()


def safe(title, do, mine=False):
    """العملية من الشهر الحالي ← صفوف الماضي كما هي. mine: عمليةٌ يختار فيها المستخدم شيئاً من الماضي (تُطبع لتُراجع)"""
    global PAST
    shown.clear(); errors.clear()
    try: do(); pump(0.05)
    except Exception as e:
        import traceback
        ok(False, f"{title}: {type(e).__name__} {e} | {traceback.format_exc()[-400:]}")
        for w in list(app.winfo_children()):
            if isinstance(w, ctk.CTkToplevel): w.destroy()
        return
    now = rows_of(PREV)
    lost = [PAST[i] for i in PAST if i not in now]; new = [now[i] for i in now if i not in PAST]; diff = [(PAST[i], now[i]) for i in now if i in PAST and now[i] != PAST[i]]
    bad = []
    if lost: bad.append(f"اختفت {len(lost)}: {[(r[2], r[3], r[4], 'الصف ' + str(r[11])) for r in lost[:3]]}")
    if new: bad.append(f"زادت {len(new)}: {[(r[2], r[3], r[4]) for r in new[:3]]}")
    if diff: bad.append(f"تغيّرت {len(diff)}: {[[(x, y) for x, y in zip(a, b) if x != y] for a, b in diff[:2]]}")
    if mem_equals_db(): bad.append(f"الذاكرة ≠ القاعدة {mem_equals_db()[:1]}")
    if errors: bad.append(f"خطأ {errors[:1]}")
    if mine: print(f"   ↳ {title}: {bad or 'لا تغيير'}", flush=True)
    else: ok(not bad, title + ("" if not bad else ": " + " | ".join(bad)))
    if lost or new or diff: PAST = now


def undo(): app.undo_last_action()


def ledger(cat, name, row):
    goto("مراحل التصنيع", cat); pick(app.combo_op_name, app.rtl(name)); t = app.op_ledger_tree
    select(t, next(i for i in t.get_children("") if str(app.op_ledger_group_map.get(i)) == row))


def press(text):
    b = [x for x in walk(app.tabview._wrappers["مراحل التصنيع"]) if isinstance(x, ctk.CTkButton) and x.winfo_ismapped() and text in str(x.cget("text"))]; b[0].invoke(); app.update()


def edit_row(cat, name, row, **vals):
    w = dialog(app.open_row_full_edit_dialog, name, cat, row); e = entries(w)
    for k, v in vals.items(): fill(e[k.replace("_", " ")], v)
    click(w, "حفظ")
    if w.winfo_exists(): w.destroy()


def pick_row(stage, tree, rows_map, n):
    goto("مراحل التصنيع", stage); t = tree(); m = rows_map()
    select(t, next(i for i in t.get_children("") if any(str(app.invoices[k].get("row_number")) == n for k in m.get(i, ()) if k in app.invoices)))
