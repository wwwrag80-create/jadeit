# -*- coding: utf-8 -*-
"""2.16: «لا تظهر أي نصوص توضيحية» — لا في التعديل ولا أسفل الخانات ولا في شاشات النظام. الشرح كله HelpLabel (لا يُرصّ أبداً)
والتلميحات لا تظهر؛ والأرقام والعناوين والحالات والتنبيهات تبقى."""
import ast, io, sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
cls = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}


# ═══ ١) عنوان الشرح لا يظهر ولا يحجز مكاناً ═══
class Label:
    placed = 0

    def pack(self, *a, **k):
        Label.placed += 1
    grid = place = pack

    def grid_remove(self):
        pass


ns = {"ctk": type("ctk", (), {"CTkLabel": Label})}
exec(ast.get_source_segment(src, cls["HelpLabel"]), ns)
h = ns["HelpLabel"]()
h.pack(side="top", pady=3); h.grid(row=0); h.place(x=1); h.grid_remove()
assert Label.placed == 0
tip = ast.get_source_segment(src, cls["HoverTip"])
assert "SHOW = False" in tip and "if not self.SHOW:" in tip
print("✔ عنوان الشرح لا يظهر ولا يحجز مكاناً، والتلميحات لا تظهر عند المرور")


# ═══ ٢) لا شرح في عنوانٍ ظاهر ═══
def text(v):
    if isinstance(v, ast.Constant):
        return str(v.value)
    if isinstance(v, ast.JoinedStr):
        return "".join(x.value if isinstance(x, ast.Constant) else "{}" for x in v.values)
    if isinstance(v, ast.BinOp):
        return text(v.left) + text(v.right)
    if isinstance(v, ast.IfExp):
        return text(v.body) + text(v.orelse)
    return ""


WORDS = ("اضغط مرتين", "اضغط ضغطاً", "Enter:", "يمين الفأرة", "لا يؤثر على الخزينة", "تلقائياً، و", "قم بتعديل", "ملاحظة:", "ℹ️")
n_help = 0
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "HelpLabel":
        n_help += 1
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "CTkLabel":
        tx = next((text(k.value) for k in node.keywords if k.arg == "text"), "")
        assert not any(w in tx for w in WORDS), (node.lineno, tx)
assert n_help >= 50, n_help
print(f"✔ {n_help} نصّ شرحٍ في الشاشات والنوافذ كلها لا يظهر، ولا شرح في عنوانٍ ظاهر")

# ═══ ٣) التعديل وأسفل الخانات ═══
app = cls["GoldSystemApp"]


def member(name):
    return ast.get_source_segment(src, next(m for m in app.body if isinstance(m, ast.FunctionDef) and m.name == name))


ed = member("open_sale_invoice_editor")
for gone in ("lbl_state", "lbl_asm", "lbl_disc", "سيتم إعادة تسجيل الفاتورة", "نسبة خصم هذا السطر"):
    assert gone not in ed, gone
hint = member("attach_before_after_hint")
assert "warn = HelpLabel(" in hint and "all(v is None for v in values)" in hint, "أسفل الخانة أرقام «قبل/بعد» وحدها"
assert "self.lbl_assembler_source = HelpLabel(" in member("build_sales_tab")
router = ast.get_source_segment(src, cls["ScreenRouter"])
assert "HelpLabel(texts, text=subtitle" in router, "رأس الشاشة: عنوانها بلا وصف"
print("✔ نافذة التعديل وأسفل الخانات ورؤوس الشاشات بلا نصوص شرح — والأرقام باقية")

print("\n✅ لا نصوص توضيحية في النظام")
