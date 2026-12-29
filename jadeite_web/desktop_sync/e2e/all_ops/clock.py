# تاريخ الجهاز رجع سنواتٍ للخلف (بطارية اللوحة)، والبرنامج يفتح: يُسأل صاحبه ويبقى على شهر عمله — ولا حركة تضيع في شهرٍ قديم
import datetime as _real, types as _types
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))
OFF = [_real.timedelta(0)]


class _DT(_real.datetime):
    @classmethod
    def now(cls, tz=None): return _real.datetime.now(tz) + OFF[0]


class _D(_real.date):
    @classmethod
    def today(cls): return (_real.datetime.now() + OFF[0]).date()


mod.datetime = _types.SimpleNamespace(datetime=_DT, date=_D, timedelta=_real.timedelta, time=_real.time, timezone=_real.timezone)
def clock(text): OFF[0] = _real.datetime.strptime(text, "%Y-%m-%d %H:%M") - _real.datetime.now()
def day(text): return _real.datetime.strptime(text, "%Y-%m-%d").date()
def opened(text):
    """البرنامج يُفتح والجهاز بهذا التاريخ"""
    clock(text); shown.clear(); asked.clear(); app.current_display_month = text[:7]; app._last_seen_system_month = text[:7]; app.update_period_selector(); app.on_period_changed(text[:7]); return app.check_device_date()


pump(1.8); today = _real.date.today()
ok(app.last_day_seen() == today and not [a for a in asked if a[0] == "تاريخ الجهاز"], f"أول فتحٍ يحفظ يوم العمل بلا سؤال ({app.last_day_seen()})")
mod.save_ui_pref(app.LAST_DAY_PREF, "2027-03-15")
ok(opened("2027-03-16 09:00") and not asked and app.last_day_seen() == day("2027-03-16"), "اليوم التالي: بلا سؤال")
ok(opened("2027-04-20 09:00") and not asked and app.current_display_month == "2027-04", "إجازةُ شهر: بلا سؤال")
NO.append("تاريخ الجهاز")
ok(opened("2020-01-01 00:03") is False and [a[0] for a in asked] == ["تاريخ الجهاز"] and app.current_display_month == "2027-04" and app.combo_active_period.get() == "2027-04", f"التاريخ رجع إلى 2020: يُسأل ويبقى على شهر العمل {app.current_display_month}")
ok(app.last_day_seen() == day("2027-04-20") and any("ويندوز" in m[2] for m in shown), "ولا يُحفظ التاريخ الخطأ، ويُقال له أن يصحّحه")
app.watch_system_month(); ok(app.last_day_seen() == day("2027-04-20"), "ولا يُحفظ بعد ذلك أيضاً")
clock("2027-04-21 09:00"); asked.clear(); app._last_seen_system_month = "2020-01"; app.watch_system_month()
ok(app.current_display_month == "2027-04" and "بداية شهر جديد" not in [a[0] for a in asked] and app.last_day_seen() == day("2027-04-21"), f"وبعد تصحيح التاريخ والبرنامج مفتوح: لا يُسأل عن «شهر جديد» وهو عليه {asked}")
ok(opened("2031-01-01 09:00") is False and app.current_display_month == "2027-04", "والقفز سنواتٍ للأمام كذلك")
NO.remove("تاريخ الجهاز"); ok(opened("2031-01-01 09:00") and app.current_display_month == "2031-01" and app.last_day_seen() == day("2031-01-01"), "ومن قال «نعم» يعمل بتاريخه ولا يُسأل ثانيةً")
ok(opened("2031-01-02 09:00") and not asked, "في اليوم التالي"); ok(not errors, f"بلا خطأ {errors[:1]}")
