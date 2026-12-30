# (2.18.1) كل لوحةٍ وقسمٍ في الرابط متصلٌ بوقته: بعد كل نوع عمليةٍ على الجهاز، كل صفحةٍ تغيّر ما تعرضه تتغيّر بصمتها (وإلا بقي الجوال على القديم)
import hashlib, json
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read(), "_past", "exec"))
from urllib.parse import parse_qsl
fill_month(); app.sb_post("11", "p1_before", 60); app.recalculate_all(); pump(.2); app._live = {"server": None, "msgs": {}}; K = "testkey-abcdef1234567890"
CLEAN = (re.compile(r'data-(?:sig|gen)="[^"]*"'), re.compile(r'مباشر · [\d: -]+'), re.compile(r'name="n" value="[^"]*"'), re.compile(r'logo-\w+\.png'), re.compile(r'name="_cs" value="[^"]*"'))


STRIP = re.compile(r'<div class="bal" data-m="([^"]*)">.*?<b>([^<]*)</b>.*?<b>([^<]*)</b></a>', re.S); WRONG = []


def shots():
    """{الصفحة: (بصمتها، ما تعرضه)} لكل صفحات الرابط"""
    out = {}; BAL = app.live_bal_info()
    for p in app.live_offline_list({"k": K})["pages"]:
        q = dict(parse_qsl(p["u"].partition("?")[2])); r = app.live_respond(dict(q, k=K)); t = r["html"] if r.get("html") is not None else r["body"].decode()
        for c in CLEAN: t = c.sub("", t)
        # شريط الأرصدة لفترة العمل يصل كل صفحةٍ مفتوحة وحده مع «/ver» (live_bal_info): هنا يُتحقق أنه هو نفسه المرسوم في الصفحة
        m = STRIP.search(t)
        if m and m[1] == BAL["m"]:
            if (m[2], m[3]) != (BAL["t"], BAL["w"]): WRONG.append((p["u"], m[2], BAL["t"]))
            t = t[:m.start()] + t[m.end():]
        out[p["u"].partition("?")[2]] = (p["f"], t)
    return out


def short(q): return " ".join(v for _k, v in parse_qsl(q)) or "الرئيسية"


base_ = shots(); print(f"   {len(base_)} صفحة", flush=True); BAD = {}; ONLY = os.environ.get("ONLY")


def step(name, do):
    global base_
    if ONLY and ONLY not in name: return
    sig = app.live_data_sig(); shown.clear(); errors.clear()
    try: do(); pump(.05)
    except Exception as e:
        import traceback; ok(False, f"{name}: {type(e).__name__} {e} {traceback.format_exc()[-300:]}"); return
    now = shots(); old = [short(q) for q in now if q in base_ and now[q][1] != base_[q][1] and now[q][0] == base_[q][0]]
    changed = sum(1 for q in now if q in base_ and now[q][1] != base_[q][1]); idle_ = sum(1 for q in now if q in base_ and now[q][1] == base_[q][1] and now[q][0] != base_[q][0])
    if old:
        i = next(q for q in now if q in base_ and now[q][1] != base_[q][1] and now[q][0] == base_[q][0]); a, b = base_[i][1], now[i][1]; k = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), 0); print("      الفرق:", a[max(0, k - 60):k + 40].replace("\n", " "), "⇐⇒", b[max(0, k - 10):k + 40].replace("\n", " "), flush=True)
    ok(app.live_data_sig() != sig and not old, f"{name}: تغيّرت {changed} صفحة وكلها ببصمةٍ جديدة" + (f" ✘ بقيت على القديم {len(old)}: {old[:8]}" if old else "") + ("" if app.live_data_sig() != sig else " ✘ بصمة البيانات لم تتغيّر") + f" (وأُعيد تنزيل {idle_} بلا حاجة)" + (f" {errors[:1]}" if errors else ""))
    base_ = now


def last(*types): return max((i for i in app.invoices.values() if i["النوع"] in types and i["settled_status"] == "ACTIVE"), key=lambda i: i["رقم الفاتورة"])


def edit(inv, **ch): inv.update(ch); app.save_invoice_to_db(inv["رقم الفاتورة"], inv); app.recalculate_all()


def rec(k, v): r = app.sb_load("12") or app.sb_new_record("12"); r[k] = v; app.sb_save(r)


step("المصنعين: صف جديد", lambda: worker("المصنعين")(name="أحمد", day=9, set="31", صرف_ذهب="33.33", قبض_ذهب="30"))
step("المركبين: صف جديد", lambda: worker("المركبين")(name="سالم", day=9, set="31", صرف_ذهب="30", قبض_ذهب="29.5"))
step("الكاستنج: صف جديد", lambda: cast(row="7", sarf="77", kind="كسر", qabd="76", rec="0.5", trees="3", note="ك", day=9))
step("التلميع: صف جديد", lambda: polish(row="7", sarf="70", qabd="69.5", day=9))
step("البف: صف جديد", lambda: pbuff(row="7", sarf="71", qabd="70.5", day=9))
step("قسمٌ مضاف: صف جديد", lambda: generic(row="7", sarf="72", kind="سبيكة", qabd="71.5", qkind="واير", day=9))
step("التحليل", lambda: analysis(day=9))
step("الوارد", lambda: inbound(no="9", w="19.19", day=9))
step("قيد يومي", lambda: journal(day=9))
step("فاتورة ذهب", issue("G9", "ذهب", ("31", dict(gold="28.5", gems="1", stones="2", khayas="0.3", khayas_polish="0.1"))))
step("فاتورة الماس", issue("D9", "الماس", ("91", dict(gold="8.5", diamond="2.25"))))
step("شهرٌ ماضٍ: صف جديد", lambda: (period(PREV), worker("المصنعين")(name="خالد", day=9, set="32", صرف_ذهب="21.21"), period(CUR)))
step("تعديل وزن", lambda: edit(last("صرف ذهب"), الوزن=44.44))
step("تعديل بيان", lambda: edit(last("صرف ذهب"), البيان="بيانٌ جديد"))
step("نقل حركة إلى اسمٍ آخر", lambda: edit(last("صرف ذهب"), الاسم="أحمد" if last("صرف ذهب")["الاسم"] != "أحمد" else "خالد"))
step("تعديل عيار الوارد", lambda: edit(last("وارد ذهب (عيار 18)"), بعد=22.0))
step("تعديل رقم الفاتورة", lambda: [edit(i, **{"رقم الفاتورة اليدوي": "G99"}) for i in list(app.invoices.values()) if i.get("رقم الفاتورة اليدوي") == "G9"])
step("حذف حركة", lambda: (app.delete_invoice_from_db(last("قبض ذهب")["رقم الفاتورة"]), app.recalculate_all()))
step("القالب: ترحيل خانة", lambda: (app.sb_post("12", "p1_before", 57), app.recalculate_all()))
step("القالب: العميل والموديل", lambda: rec("customer", "عميلٌ جديد"))
step("القالب: رقمٌ مكتوب", lambda: rec("weight_before", "12.5"))
step("تتبع: قبل البوليش", lambda: app.set_setting(app.POLISH_BEFORE_PREFIX + "31", "31.5"))
step("نسب الخياس للشهر", lambda: (app.set_allowance_rates(CUR, 0.009, 0.005), app.recalculate_all()))
step("نسبة عاملٍ بعينه", lambda: (app.set_allowance_rates(CUR, 0.01, 0.005, worker="أحمد"), app.recalculate_all()))
step("اسم عمودٍ في جدول", lambda: app.set_column_label("sales_ops", "البيان", "ملاحظة"))
step("اسمٌ جديد", lambda: (app.categories["المصنعين"].append("ياسر"), app.save_name_to_db("ياسر", "المصنعين")))
step("تغيير اسم عامل", lambda: (app.rename_account("ناصر", "ناصر علي"), app.recalculate_all()))
step("إقفال الفترة", lambda: app.set_period_locked(PREV, True)); step("فتح الفترة", lambda: app.set_period_locked(PREV, False))
step("اسم المصنع", lambda: app.save_brand_identity({"name_ar": "مصنع النور", "short_ar": "النور"}, "keep"))
step("شعار المصنع", lambda: app.save_brand_identity({"name_ar": "مصنع النور", "short_ar": "النور"}, "new", mod.Image.new("RGBA", (90, 60), (200, 20, 20, 255))))
ok(not WRONG, f"رصيد الشريط المُرسل هو المرسوم في كل الصفحات {WRONG[:2]}")
