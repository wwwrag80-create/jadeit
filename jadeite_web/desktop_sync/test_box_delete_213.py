# -*- coding: utf-8 -*-
"""(2.13) حذف صندوق خياس: صندوق «التلميع/البف» المعروض (القسم الداخلي «التلميع») كان يُعدّ عليه — ويُحذف معه —
كل حركات «بوليش 1»، لأن حساب «التلميع» الداخلي اسمه «التلميع/البف» وهو الاسم الذي تُسجَّل به عمليات بوليش 1.
وكانت نافذة الحذف تعرض الأسماء الداخلية فيختار المستخدم «التلميع/البف» وهو في الحقيقة بوليش 1.
والصندوق الأساسي لا يُزال من النظام: حذفه يحذف حركاته ويُخفيه من الشاشات، وأي حركة عليه تُظهره."""
import ast, io, json, sys, textwrap

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    for m in cls.body:
        if isinstance(m, ast.FunctionDef) and m.name == name:
            return textwrap.dedent(ast.get_source_segment(src, m))
    raise AssertionError(name)


WANT = ["get_stage_config", "get_box_account_name", "get_all_stage_categories", "get_display_label",
        "get_account_label", "box_related_invoices", "journal_partner", "journal_partner_index", "count_box_transactions", "box_related_summary",
        "get_deletable_khayas_boxes", "hidden_boxes", "box_hidden", "set_box_hidden"]
body = "\n".join(textwrap.indent(member(n), "    ") for n in WANT)
ns = {"json": json}
exec("class S:\n"
     "    BOX_DISPLAY_OVERRIDES = {\"خياس الطقوم\": \"بوليش 2\"}\n"
     "    ACCOUNT_LABELS = {\"التلميع\": \"التلميع/البف\", \"التلميع/البف\": \"البوليش\"}\n"
     "    JOURNAL_TYPES = (\"قيد يومي مدين\", \"قيد يومي دائن\")\n"
     "    HIDDEN_BOXES_SETTING = \"hidden_boxes_v1\"\n"
     "    def get_setting(self, k, d=None):\n"
     "        return self.settings.get(k, d)\n"
     "    def set_setting(self, k, v):\n"
     "        self.settings[k] = v\n" + body, ns)
app = ns["S"]()
app.settings = {}
app.categories = {"أقسام_خياس_إضافية": ["صب داخلي"], "التلميع": [], "التلميع/البف": []}


def inv(i, t, w, name):
    return {"رقم الفاتورة": i, "النوع": t, "الوزن": w, "الاسم": name, "settled_status": "ACTIVE",
            "التاريخ": "2026-11-05 10:00:00"}


# حركات بوليش 1 الحقيقية: مسجّلة بالاسم «التلميع/البف» ونوعَي «صرف/قبض تلميع بف»
app.invoices = {
    1: inv(1, "صرف تلميع بف", 120.0, "التلميع/البف"),
    2: inv(2, "قبض تلميع بف", 118.5, "التلميع/البف"),
    3: inv(3, "صرف تلميع بف", 40.0, "الليزر"),
    4: inv(4, "وارد ذهب (عيار 18)", 0.7, "مسترجع البوليش"),
}

# ١) الاسمان يتصادمان فعلاً — هذا سبب المشكلة
assert app.get_box_account_name("التلميع") == "التلميع/البف"
assert app.get_display_label("التلميع") == "التلميع/البف"
assert app.get_display_label("التلميع/البف") == "بوليش 1"
print("✔ السبب: حساب صندوق «التلميع/البف» المعروض اسمه «التلميع/البف» — نفس الاسم الذي تُسجَّل به عمليات بوليش 1")

# ٢) الصندوق المعروض «التلميع/البف» (الداخلي «التلميع») بلا حركات — لا تُعدّ عليه حركات بوليش 1
assert app.count_box_transactions("التلميع") == 0, app.count_box_transactions("التلميع")
print("✔ صندوق «التلميع/البف» بلا حركات: حركات بوليش 1 لم تعد تُعدّ عليه (كانت 2)")

# ٣) بوليش 1 يحتفظ بحركاته كاملة (صرف وقبض والليزر والمسترجع)
p1 = {i["رقم الفاتورة"] for i in app.box_related_invoices("التلميع/البف")}
assert p1 == {1, 2, 3, 4}, p1
assert app.box_related_summary("التلميع/البف") == "صرف: 2، قبض: 1، مسترجع: 1", app.box_related_summary("التلميع/البف")
print("✔ بوليش 1: حركاته الأربع له وحده (صرف 2، قبض 1، مسترجع 1)")

# ٤) ما يخصّ صندوق «التلميع/البف» فعلاً يُعدّ عليه: صرفه وقبضه، وقيدٌ يومي على حسابه، ومسترجعه
app.invoices.update({
    10: inv(10, "صرف تلميع", 30.0, "عامل أ"),
    11: inv(11, "قبض تلميع", 29.0, "عامل أ"),
    12: inv(12, "قيد يومي مدين", 0.4, "التلميع/البف"),
    13: inv(13, "وارد ذهب (عيار 18)", 0.2, "مسترجع التلميع/البف"),
})
own = {i["رقم الفاتورة"] for i in app.box_related_invoices("التلميع")}
assert own == {10, 11, 12, 13}, own
assert 1 not in own and 2 not in own
print("✔ صندوق «التلميع/البف»: صرفه وقبضه وقيده اليومي ومسترجعه — ولا شيء من بوليش 1")
for k in (10, 11, 12, 13):
    del app.invoices[k]

# ٤ب) (2.17) صندوقٌ أُقفل خياسه: قيد الإقفال يُحذف بطرفيه — كان يبقى طرف حساب الفاقد وحده (قيدٌ غير متوازن)
app.invoices.update({
    20: dict(inv(20, "قيد يومي دائن", 1.0, "التلميع/البف"), set_number="JE-20"),
    21: dict(inv(21, "قيد يومي مدين", 1.0, "فاقد التلميع/البف"), set_number="JE-20"),
    22: dict(inv(22, "قيد يومي مدين", 9.0, "مورد"), set_number="JE-22"),
})
app._inv_version = getattr(app, "_inv_version", 0) + 1
assert {i["رقم الفاتورة"] for i in app.box_related_invoices("التلميع")} == {20, 21}
print("✔ قيد الإقفال يُحذف مع صندوقه بطرفيه، ولا يُمسّ قيدٌ لا يخصه")
for k in (20, 21, 22):
    del app.invoices[k]
app._inv_version += 1

# ٥) الحذف يستعمل الدالة نفسها (لا شرطٌ مكرّر قد يختلف)
dele = member("perform_khayas_box_deletion")
assert "related = self.box_related_invoices(stage_name)" in dele
assert 'inv.get("الاسم") in (mustarja, box_account, stage_name)' not in dele
print("✔ الحذف الفعلي يحذف الحركات نفسها التي تعرضها النافذة فقط")

# ٦) نافذة الحذف بأسماء العرض لا بالأسماء الداخلية
dlg = member("delete_khayas_box_dialog")
assert "self.get_display_label(b)" in dlg and "values=labels" in dlg and "values=boxes" not in dlg
assert "box = chosen()" in dlg
print("✔ نافذة الحذف تعرض «التلميع/البف» و«بوليش 1» كما في الشاشات (كانت الأسماء الداخلية)")

# ٧) الصندوق الأساسي: حذفه يُخفيه، والحركة عليه تُظهره
assert "التلميع" in app.get_deletable_khayas_boxes()
app.set_box_hidden("التلميع", True)
assert json.loads(app.settings["hidden_boxes_v1"]) == ["التلميع"]
assert app.box_hidden("التلميع")
assert "التلميع" not in app.get_deletable_khayas_boxes()
assert not app.box_hidden("التلميع/البف")
app.invoices[20] = inv(20, "قيد يومي دائن", 0.1, "التلميع/البف")
assert not app.box_hidden("التلميع"), "قيد على حسابه يُظهره"
del app.invoices[20]
assert app.box_hidden("التلميع")
# حركات بوليش 1 لا تُظهره (ليست له)
assert app.invoices and app.box_hidden("التلميع")
step = {}
app.set_box_hidden("التلميع", False, step)
assert not app.box_hidden("التلميع") and step["settings"]["hidden_boxes_v1"] == '["التلميع"]'
print("✔ الصندوق الأساسي يُخفى بعد حذفه ويعود بحركة أو بـ«إظهار صندوق مخفي» — والتراجع يحفظ القيمة السابقة")

assert "self.set_box_hidden(stage_name, True, step)" in dele and "self.categories[stage_name] = [n for n in" in dele and "if n in kept]" in dele
for fn in ("refresh_stage_buttons", "refresh_khayas_category_buttons", "refresh_losses_cards"):
    assert "self.box_hidden(" in member(fn), fn
assert "self._hidden_boxes = None" in member("load_data_from_db")
print("✔ الإخفاء عرضٌ فقط في أزرار الشاشات الثلاث — لا يمسّ أي حساب أو معادلة")

print("\n✅ حذف صناديق الخياس سليم (2.13)")
