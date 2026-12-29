# محاسبةٌ عشوائية على سنتين: آلاف الحركات من كل نوع، وكل رقمٍ يعرضه البرنامج = حسابٌ مستقل مكتوبٌ هنا من صفوف القاعدة وحدها
import random
seed = int(os.environ.get("SEED", "7")); R = random.Random(seed); print(f"SEED {seed}", flush=True)
MFG, ASM = [f"مصنّع {i}" for i in range(1, 7)], [f"مركّب {i}" for i in range(1, 4)]
for c, ns in (("المصنعين", MFG), ("المركبين", ASM), ("الموردين", ["مورد أ", "مورد ب"]), ("العملاء", ["زبون أ", "زبون ب"])):
    for n in ns: app.categories.setdefault(c, []).append(n) if n not in app.categories.get(c, []) else None; app.save_name_to_db(n, c)
Y, M = int(CUR[:4]), int(CUR[5:]); PER = []
for k in range(23, -1, -1): t = Y * 12 + M - 1 - k; PER.append(f"{t // 12}-{t % 12 + 1:02d}")
w = lambda a=.01, b=400.: round(R.uniform(a, b), 2)
rows, n = [], app.invoice_counter


def add(p, name, typ, wt, st="ACTIVE", trees=0.0, sn="", rn="", note="", kind=""):
    global n
    n += 1; d = R.randint(1, 28)
    rows.append((n, f"{p}-{d:02d} {R.randint(0, 23):02d}:{R.randint(0, 59):02d}:00", name, typ, wt, 0.0, 0.0, note, st, trees, sn, rn, "", p, kind)); return n


cats = [c for c in app.get_all_stage_categories() if c != "خياس الطقوم"]        # بوليش 2 يأتي من فواتير المبيعات وحدها
for p in PER:
    for name in MFG + ASM:
        for rn in range(1, R.randint(2, 7)):
            sn = str(R.randint(1000, 9999)); s = w(20, 300)
            add(p, name, "صرف ذهب", s, sn=sn, rn=str(rn)); add(p, name, "قبض ذهب", round(s * R.uniform(.7, 1.02), 2), sn=sn, rn=str(rn))
            for typ, pr in (("الليز", .15), ("البوليش", .3), ("المفنش ٨ بالالف", .4), ("المفنش ٤ بالالف", .4)):
                if R.random() < pr and (name in MFG or typ == "الليز"): add(p, name, typ, w(.1, 20), sn=sn, rn=str(rn))
            if R.random() < .2: add(p, name, "السلك الراجع", w(1, 15), sn=sn, rn=str(rn)); add(p, name, "العيار بعد الفحص", float(R.choice((735, 740, 747, 750))), sn=sn, rn=str(rn))
            if R.random() < .1: add(p, name, "صرف ذهب", w(), st=R.choice(("MEMO", "VOID", "SETTLED")), sn=sn, rn=str(rn))
    for c in cats:
        madin, _q, _m = app.get_stage_config(c); mt, qt = app.stage_types(c)
        for rn in range(1, R.randint(2, 9)):
            s = w(50, 900); add(p, app.get_box_account_name(c), R.choice(sorted(mt)), s, rn=str(rn)); add(p, app.get_box_account_name(c), R.choice(sorted(qt)), round(s * R.uniform(.9, 1.01), 2), rn=str(rn), trees=float(R.randint(0, 9)))
    for _ in range(R.randint(1, 6)): add(p, R.choice(("مورد أ", "مورد ب")), "وارد ذهب (عيار 18)", w(100, 3000))
    for _ in range(R.randint(1, 6)): add(p, R.choice(("زبون أ", "زبون ب")), R.choice(("مبيعات ذهب", "مبيعات ذهب مع الماس", "صادر ذهب")), w(100, 2500), sn=str(R.randint(1000, 9999)))
    for _ in range(R.randint(0, 3)):
        v = w(1, 50); a, b = R.sample(["حساب الخزينة", "حساب الخسائر", app.get_box_loss_account("الكاستنج"), "مورد أ", "زبون أ"], 2); add(p, a, "قيد يومي مدين", v, sn=f"JE-{n}"); add(p, b, "قيد يومي دائن", v, sn=f"JE-{n - 1}")
    if R.random() < .2: add(p, "حساب الخزينة", "رصيد افتتاحي", w(1, 500))
app.invoice_counter = n
with sqlite3.connect(app.db_path) as c:
    c.executemany(f"INSERT INTO invoices (invoice_id,date_time,name,op_type,weight,before_w,after_w,note,settled_status,trees_count,set_number,row_number,manual_no,period,sale_kind) VALUES ({','.join('?' * 15)})", rows)
for p in R.sample(PER, 6):                                            # نسبٌ مختلفة لفتراتٍ وعمّال: كما تُضبط من البرنامج
    if hasattr(app, "set_allowance_rates"):
        try: app.set_allowance_rates(p, R.choice((.006, .008, .01)), R.choice((.004, .003)))
        except Exception as e: print("   rates", type(e).__name__, e)
app.load_data_from_db(); app.recalculate_all(); app.update()
print(f"   {len(rows)} حركة في {len(PER)} فترة: {PER[0]} ← {PER[-1]}", flush=True)

r2 = lambda x: round(x, 2)                                            # تقريب البرنامج نفسه عند نصف السنت (0.125 ← 0.12): الفرق سواه خطأ
carry, worst, bad = 0.0, 0.0, []
SARF = {t for c in cats for t in app.stage_types(c)[0]}; QABD = {t for c in cats for t in app.stage_types(c)[1]}
for p in PER:
    q = db("SELECT name, op_type, weight, trees_count, note FROM invoices WHERE period=? AND settled_status IN ('ACTIVE','SETTLED_INOUT')", p)
    ind = independent(p); net = 0.0
    for name, typ, wt, trees, note in q:
        if typ in ("رصيد افتتاحي", "وارد ذهب (عيار 18)"): net += wt
        elif typ in ("مبيعات ذهب", "مبيعات ذهب مع الماس", "صادر ذهب", "صرف خياس مقفل"): net -= wt
        elif typ in SARF: net -= wt
        elif typ in QABD: net += wt
        elif name == "حساب الخزينة" and typ.startswith("قيد يومي"): net += wt if typ.endswith("مدين") else -wt
    close_ = round(carry + net - ind["المصنعين"] - ind["المركبين"], 2)
    got = app.treasury_ledger(p); d = max(abs(got[0] - carry), abs(got[2] - close_)); worst = max(worst, d)
    if d > .015: bad.append(f"{p}: أول المدة {got[0]}/{round(carry, 2)} وآخرها {got[2]}/{close_}")
    bad += [f"{p}: {x}" for x in numbers_ok(p)]; carry = close_
ok(not bad, f"الخزينة المرحّلة وكل قسمٍ وكل عامل في {len(PER)} فترة = الحساب المستقل (أكبر فرق {worst:.3f} جم)" + ("" if not bad else f": {len(bad)} {bad[:5]}"))
i = integrity(); ok(not i, f"فحص سلامة الحسابات نظيف {i[:3]}")
for p in (PER[0], PER[11], PER[12], PER[-1]):
    app.current_display_month = p; app.recalculate_all(); t = app.current_total_gold; parts = sum(v for _k, v in app.get_gold_balance_breakdown())
    ok(abs(t - parts) < .011, f"{p}: الرصيد الحالي {t} = مجموع تفصيله {round(parts, 2)}")
for a in ("حساب الخزينة", "مورد أ", "زبون أ", "مصنّع 1", "حساب الخسائر"):
    try: whole = app.statement_balance(a, PER[0], PER[-1], period_rows_only=True); part = sum(app.statement_balance(a, p, p, period_rows_only=True) for p in PER)
    except Exception as e: ok(False, f"كشف {a}: {type(e).__name__} {e}"); continue
    ok(abs(whole - part) < .02, f"كشف «{a}» لسنتين = مجموع كشوف شهوره ({whole})")
ok(not errors, f"بلا خطأ في السجل {errors[:2]}")
if os.environ.get("DIG"):
    for p in PER:
        ind = independent(p)
        for cat in ("المصنعين", "المركبين"):
            got = app.get_actual_section_khayas(cat, target_month=p)
            if abs(got - ind[cat]) < .011: continue
            print("DIG", p, cat, got, ind[cat]); tot = 0
            for nm in app.categories[cat]:
                l = app.calculate_single_ledger(nm, cat, target_month=p); tot += l["ذهب/باقي"] - l["المرجع 750"] - max(0, l["الخياس"])
                if abs(l["الخياس"] - ind[(cat, nm)]) > .004: print("   ", nm, l["الخياس"], ind[(cat, nm)], {k: v for k, v in l.items() if v})
            print("    مجموع البطاقات", round(tot, 4))
