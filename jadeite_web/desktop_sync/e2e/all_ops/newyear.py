# دخول سنةٍ جديدة والبرنامج مفتوح (ليلة 31 ديسمبر ← 1 يناير)، ثم 29 فبراير: الفترات، والأرصدة المرحّلة، والترقيم، والكشوف عبر السنتين
import datetime as _real, types as _types
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
OFF = [_real.timedelta(0)]


class _DT(_real.datetime):
    @classmethod
    def now(cls, tz=None): return _real.datetime.now(tz) + OFF[0]


class _D(_real.date):
    @classmethod
    def today(cls): return (_real.datetime.now() + OFF[0]).date()


mod.datetime = _types.SimpleNamespace(datetime=_DT, date=_D, timedelta=_real.timedelta, time=_real.time, timezone=_real.timezone)


def clock(text): OFF[0] = _real.datetime.strptime(text, "%Y-%m-%d %H:%M") - _real.datetime.now()


def sums(p):
    op_, _r, close_ = app.treasury_ledger(p); return op_, close_


def both(title, *periods):
    bad = [f"{p}: {x}" for p in periods for x in numbers_ok(p)] + integrity() + mem_equals_db()[:2] + errors[:2]
    ok(not bad, f"{title}: أرقام {'، '.join(periods)} = حسابٌ مستقل، وفحص السلامة نظيف" + ("" if not bad else f": {bad[:4]}"))


Y0 = Y + 1; DEC, JAN = f"{Y0}-12", f"{Y0 + 1}-01"                 # سنةٌ كاملة بعد اليوم: لا شيء فيها من قبل
clock(f"{DEC}-31 23:40"); app._last_seen_system_month = DEC; period(DEC)
fill_month(); shown.clear(); errors.clear()
ok(len(rows_of(DEC)) > 40, f"{DEC}: شهرٌ كامل من كل الأقسام ({len(rows_of(DEC))} حركة)")
both("نهاية السنة", DEC); dec_open, dec_close = sums(DEC); dec_rows = rows_of(DEC)

# ═══ منتصف الليل والبرنامج مفتوح ═══
clock(f"{JAN}-01 00:05"); asked.clear(); NO.append("بداية شهر جديد"); app.watch_system_month(); pump(0.1)
ok([t for t, _m in asked] == ["بداية شهر جديد"] and app.current_display_month == DEC, "منتصف الليل: يُسأل عن الشهر الجديد، و«لا» تبقيه في ديسمبر")
before = set(app.invoices); MONTH[0] = JAN; worker("المصنعين")(name="أحمد", day=1, set="31", صرف_ذهب="9"); r = added(before)
ok([i["period"] for i in r] == [DEC], f"والتسجيل بعد «لا» بتاريخ {JAN}-01 يبقى في {DEC} {[(i['period'], i['التاريخ'][:10]) for i in r]}")
app.undo_last_action(); pump(0.05); ok(rows_of(DEC) == dec_rows, "والتراجع يعيد ديسمبر حرفياً")
NO.remove("بداية شهر جديد"); app._last_seen_system_month = DEC; asked.clear(); app.watch_system_month(); pump(0.2); MONTH[0] = JAN
ok(app.current_display_month == JAN and app.combo_active_period.get() == JAN and app.combo_active_year.get() == JAN[:4], f"و«نعم» تنقله إلى {JAN} بسنتها")
ok(JAN[:4] in app.combo_active_year.cget("values") and DEC[:4] in app.combo_active_year.cget("values") and list(app.combo_active_period.cget("values")) == [JAN], f"السنة الجديدة في القائمة بفترتها وحدها {app.combo_active_period.cget('values')}")
app.refresh_live_date_fields(); goto("مراحل التصنيع", "المصنعين"); app.update()
dates = {k: getattr(app, k).get() for k in ("op_date", "in_date", "cast_date", "polish_date", "pbuff_date", "sale_date") if getattr(app, k, None)}
ok(set(dates.values()) == {f"{JAN}-01"}, f"خانات التاريخ صارت {JAN}-01 {dates}")

# ═══ الأرصدة المرحّلة ═══
ok(sums(JAN)[0] == dec_close and sums(DEC) == (dec_open, dec_close), f"رصيد أول {JAN} = آخر {DEC} ({dec_close})")
ok(sums(JAN)[1] == dec_close, "وقبل أي حركةٍ في يناير: الخزينة = آخر ديسمبر")
fill_month(); shown.clear()
both("بعد شهرٍ كامل في السنة الجديدة", DEC, JAN)
ok(rows_of(DEC) == dec_rows and sums(DEC)[1] == dec_close and sums(JAN)[0] == dec_close, "وديسمبر كما هو: صفوفه ورصيده")
j = [v for v in app.invoices.values() if v["period"] == JAN and v["النوع"] == "صرف ذهب" and v["الاسم"] == "أحمد"]
ok(sorted({v["row_number"] for v in j}) == ["1", "2"], f"وأرقام الصفوف تبدأ من 1 في الشهر الجديد {sorted({v['row_number'] for v in j})}")
refs = [v["set_number"] for v in app.invoices.values() if str(v["النوع"]).startswith("قيد يومي")]
ok(len(set(refs)) * 2 == len(refs), f"وأرقام القيود لا تتكرر بين السنتين {sorted(set(refs))}")

# ═══ الشاشات والكشوف عبر السنتين ═══
A = seen(DEC); B = seen(JAN); period(JAN); reload_keep_undo(); period(JAN)
ok(not differ(B, seen(JAN)) and not differ(A, seen(DEC)), f"كل الشاشات للفترتين بعد إعادة الفتح كما كانت {(differ(B, seen(JAN)) + differ(A, seen(DEC)))[:2]}"); period(JAN)
for acc in ("حساب الخزينة", SUP, "أحمد"):
    kk = app._resolve_statement_account(acc) if hasattr(app, "_resolve_statement_account") else acc
    a, b, c = (app.statement_balance(kk, f, t, period_rows_only=True) for f, t in ((DEC, DEC), (JAN, JAN), (DEC, JAN)))
    ok(abs(a + b - c) < 0.011, f"كشف «{acc}»: ديسمبر {a} + يناير {b} = من ديسمبر إلى يناير {c}")
app.navigate_to_screen("التقرير الشهري"); app.update(); ok(not errors, f"التقرير الشهري للفترتين بلا خطأ {errors[:1]}")
for title, box in (("الكاستنج", "الكاستنج"), ("المصنعين", "المصنعين")):
    app.close_khayas_box(box); pump(0.05); shut = [v for v in app.invoices.values() if v["period"] == JAN and "إقفال" in str(v.get("البيان"))]
    ok(shut and all(v["التاريخ"].startswith(JAN) for v in shut) and rows_of(DEC) == dec_rows, f"إقفال {title} في يناير بتاريخه، وديسمبر لا يتغيّر")
both("بعد الإقفال", DEC, JAN)
period(DEC); jan_rows = rows_of(JAN); app.close_khayas_box("التلميع"); pump(0.05)
shut = [v for v in app.invoices.values() if v["period"] == DEC and "إقفال" in str(v.get("البيان"))]
ok(shut and {v["التاريخ"][:10] for v in shut} == {f"{DEC}-31"} and rows_of(JAN) == jan_rows, f"وإقفال ديسمبر من يناير يُكتب بتاريخ {DEC}-31 {[v['التاريخ'] for v in shut]}")
ok(sums(JAN)[0] == sums(DEC)[1], "ورصيد أول يناير يبقى = آخر ديسمبر بعد الإقفال")
both("بعد إقفال ديسمبر", DEC, JAN)

# ═══ 29 فبراير ═══
leap = next(y for y in range(Y0 + 1, Y0 + 6) if y % 4 == 0); FEB = f"{leap}-02"
clock(f"{FEB}-29 09:00"); app._last_seen_system_month = JAN; app.watch_system_month(); pump(0.2); MONTH[0] = FEB
app.refresh_live_date_fields(); before = set(app.invoices); worker("المصنعين")(name="أحمد", day=29, set="91", صرف_ذهب="12", قبض_ذهب="11"); r = added(before)
ok(r and {(v["period"], v["التاريخ"][:10]) for v in r} == {(FEB, f"{FEB}-29")}, f"التسجيل يوم {FEB}-29 في فترته")
ok(app.period_closing_datetime(FEB).startswith(f"{FEB}-29") and app.year_period_values(str(leap)) == [FEB, f"{leap}-01"], f"وآخر فبراير يومه 29، وقائمة السنة {app.year_period_values(str(leap))}")
ok(mod.add_months(_real.date(leap, 1, 31), 1) == _real.date(leap, 2, 29) and mod.add_months(_real.date(leap, 2, 29), 12) == _real.date(leap + 1, 2, 28), "والاشتراك يُمدَّد من 31 يناير إلى 29 فبراير، وسنةً من 29 فبراير إلى 28")
ok(sums(FEB)[0] == sums(JAN)[1], f"ورصيد أول {FEB} = آخر فترةٍ قبلها ولو كانت بينهما شهورٌ بلا حركة")
both("السنة الكبيسة", DEC, JAN, FEB)
