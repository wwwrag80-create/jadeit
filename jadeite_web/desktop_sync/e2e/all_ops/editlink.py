# (2.17.2) تعديل العمليات من رابط المدير: نموذجها فيه خانات نافذتها على الجهاز كلها، وما يُحفظ منه = تسجيلها من البداية
exec(compile(open(os.path.join(DESK, "e2e", "all_ops", "_edits.py"), encoding="utf-8").read(), "_edits", "exec"))
import ast
from html.parser import HTMLParser
for g in ("editbooks", "editrows", "editstages"):        # دوال الإدخال نفسها التي في اختبارات النوافذ
    t = ast.parse(open(os.path.join(DESK, "e2e", "all_ops", g + ".py"), encoding="utf-8").read())
    names = {"base", "rec", "IN", "m0", "c0", "p0", "g0", "one", "four"}          # القيم الأولى وحدها (لا خطوات الاختبار)
    exec(compile(ast.Module([n for n in t.body if isinstance(n, ast.FunctionDef) or (
        isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in names)], []), g, "exec"))


class Form(HTMLParser):
    """أول نموذجٍ في بطاقة العملية: {اسم الخانة: القيمة} و{عنوانها: اسمها} واختيارات القوائم"""
    def __init__(self, html):
        super().__init__(); self.vals, self.titles, self.opts, self.done, self.span, self.sel = {}, {}, {}, False, None, None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.done: return
        if tag == "input" and a.get("name"):
            self.vals[a["name"]] = a.get("value") or ""
            if self.span: self.titles[self.span] = a["name"]; self.span = None
        elif tag == "select":
            self.sel = a["name"]; self.opts[self.sel] = []; self.titles[self.span] = self.sel; self.span = None
        elif tag == "option" and self.sel:
            self.opts[self.sel].append(a.get("value"))
            if "selected" in a: self.vals[self.sel] = a.get("value")

    def handle_endtag(self, tag):
        if tag == "form": self.done = True
        if tag == "select": self.sel = None

    def handle_data(self, data):
        if not self.done and data.strip() and not self.sel: self.span = data.strip()


ACT = {"move_save": "live_do_move", "inb_save": "live_do_inbound", "je_save": "live_do_journal", "rec_save": "live_do_recovery", "mach_save": "live_do_machine"}


def link(which=0):
    def go(posted, change):
        inv = app.invoices[posted[which]["رقم الفاتورة"]]
        f = Form(app.live_move_html({"k": "x", "v": "set"}, inv, app.set_move_label(inv)))
        for label, v in change.items():
            name = f.titles.get(label) or next((n for t, n in f.titles.items() if label in t), None)
            assert name, f"لا خانة «{label}» في نموذج الرابط: {list(f.titles)}"
            if name in f.opts: assert v in f.opts[name], f"«{v}» ليس في قائمة «{label}»: {f.opts[name]}"
            f.vals[name] = v
        assert not app.live_bad_numbers(f.vals)
        res = getattr(app, ACT[f.vals["a"]])(f.vals)
        assert res["ok"], res["lines"]
    return go


L = dict(undo=False)                              # ما يفعله المدير من رابطه ليس خطوة تراجعٍ على الجهاز (1.99)
sweep("الرابط: وارد ذهب", IN, base, {"التاريخ": ("day", DAY(7)), "رقم الفاتورة": ("no", "77"), "الاسم": ("sup", "مورد أ"), "الوزن": ("w", "55.5"),
      "العيار": ("carat", "18"), "البيان": ("note", "بيانٌ آخر"), "إلى حساب": ("acc", rec)}, link(), **L)
same("الرابط: وارد ذهب ← ألماس", IN, base, {"النوع": ("kind", "الماس"), "الوزن": ("w", "3.25")}, link(), **L)
sweep("الرابط: وارد فصوص", IN, dict(base, kind="فصوص وأحجار", w="9"), {"رقم الفاتورة": ("no", "78"), "الوزن": ("w", "8.75"), "البيان": ("note", "")}, link(), **L)
for leg in (0, 1):
    sweep(f"الرابط: قيد يومي ({leg})", day_enter(journal), dict(a="حساب الخزينة", b="مورد أ", v="25.5", note="سداد", day=DAY(5)),
          {"التاريخ": ("day", DAY(9)), "من حساب (مدين)": ("a", "المصنع"), "إلى حساب (دائن)": ("b", rec), "القيمة": ("v", "31"), "البيان": ("note", "تصحيح")}, link(leg), **L)
sweep("الرابط: حركة مصنّع", worker("المصنعين"), one, {"الاسم": ("name", "خالد"), "رقم التشغيل": ("set", "12"), "الوزن": ("قبض_ذهب", "59"),
      "نوع القبض": ("kind", "ايطالي"), "التاريخ": ("day", DAY(9)), "البيان": ("note", "بيانٌ آخر")}, link(), **L)
same("الرابط: الصف كله ينتقل إلى عاملٍ آخر", worker("المصنعين"), m0, {"الاسم": ("name", "خالد")}, link(1), **L)
sweep("الرابط: كاستنج", day_enter(cast), dict(row="1", sarf="500", kind="كسر", note="ب", day=DAY(5)), {"رقم الصف": ("row", "4"), "الوزن": ("sarf", "501"),
      "نوع الصرف": ("kind", "سبيكة"), "البيان": ("note", "آخر")}, link(), **L)
sweep("الرابط: صب وتحليل", day_enter(analysis), dict(op_="صب وتحليل / أبيض", dir="صرف", w="10", carat="21", note="", day=DAY(5)),
      {"العملية": ("op_", "صب وتحليل / أصفر"), "صرف / قبض": ("dir", "قبض"), "الوزن": ("w", "12"), "العيار": ("carat", "18"), "البيان": ("note", "عينة")}, link(), **L)
sweep("الرابط: قسم مضاف", day_enter(generic), dict(g0, qabd=""), {"رقم الصف": ("row", "3"), "الوزن": ("sarf", "41"), "نوع الصرف": ("kind", "سبيكة"),
      "البيان": ("note", "آخر")}, link(), **L)
# صفحةٌ حُفظت على الجوال قبل التحديث (بلا الخانات الجديدة): الاسم والحساب والنوع كما هي
b4 = set(app.invoices); IN(**dict(base, acc=rec)); i = added(b4)[0]
res = app.live_do_inbound({"mid": str(i["رقم الفاتورة"]), "date": DAY(6), "raw": "50", "carat": "18", "voucher": "1", "note": i["البيان"]})
j = app.invoices[i["رقم الفاتورة"]]
ok(res["ok"] and (j["الاسم"], j["البيان"], j["الوزن"], j["النوع"]) == (rec, i["البيان"], 50.0, i["النوع"]), f"الرابط: نموذجٌ قديم محفوظ يعدّل خاناته وحدها {res['lines'][:1]}")
clean(b4)
# مكينة: الخياس من قبل وبعد وعدد الشجر
app.categories["الآلة/المكائن"].append("الكاستينج"); b4 = set(app.invoices); app.invoice_counter += 1
m = {"رقم الفاتورة": app.invoice_counter, "التاريخ": DAY(5) + " 10:00:00", "الاسم": "الكاستينج", "النوع": "خياس الاله/المكائن", "البيان": "", "settled_status": "ACTIVE",
     "trees_count": 4.0, "قبل": 100.0, "بعد": 99.0, "الوزن": 1.0, "set_number": ""}
app.invoices[app.invoice_counter] = m; app.save_invoice_to_db(app.invoice_counter, m)
link()([m], {"قبل": "120", "عدد الشجر": "6"}); j = app.invoices[m["رقم الفاتورة"]]
ok((j["قبل"], j["بعد"], j["الوزن"], j["trees_count"]) == (120.0, 99.0, 21.0, 6.0), "الرابط: مكينة — قبل وعدد الشجر، والخياس = قبل − بعد")
window(lambda p: app.open_edit_invoice_ui(p[0]["رقم الفاتورة"]))([m], {"بعد": "110", "عدد الشجر": "7"}); j = app.invoices[m["رقم الفاتورة"]]
ok((j["قبل"], j["بعد"], j["الوزن"], j["trees_count"]) == (120.0, 110.0, 10.0, 7.0), "نافذة المكينة على الجهاز: كذلك")
clean(b4)
