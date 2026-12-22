# -*- coding: utf-8 -*-
"""2.03.1: الشريط العلوي وأزرار صناديق الخياس تلتفّ — لا زرّ يُقصّ أو يختفي على شاشة اللابتوب:
ما لا يتسع في السطر ينزل لسطرٍ ثانٍ، وخانة الحالة شريطٌ أفقيٌّ رفيع إن كانت وحدها في سطرها."""
import ast, io, os, sys, textwrap

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    node = next(m for m in cls.body if isinstance(m, ast.FunctionDef) and m.name == name)
    return textwrap.dedent("\n".join(lines[node.lineno - 1:node.end_lineno]))


build = src[src.index("top_frame = ctk.CTkFrame(self.content_area"):src.index("self.main_shell = ctk.CTkFrame(self.content_area")]
assert "self.flow_wrap(top_frame, [treasury_display_frame, tools_col, getattr(self, \"_btn_global_undo\", None)," in build
assert "period_column, status_box if mirror else None], padx=6, pady=3)" in build and 'status_box._flow_side = "left"' in build
assert "status_box._flow_alone, status_box._flow_need = status_layout, status_need" in build
assert 'self.flow_wrap(header_bar, list(header_bar.winfo_children()), side="left", padx=5, pady=4)' in \
    member("build_inquiries_tab")
print("✔ الشريط العلوي (الرصيدان، الأدوات، التراجع، الفترة، خانة الحالة) وأزرار صناديق الخياس بالصفّ الملتفّ")

if not os.environ.get("DISPLAY") and not sys.platform.startswith("win"):
    print("(بلا شاشة: تُفحص البنية وحدها)")
    print("\n✅ 2.03.1: لا زرّ يُقصّ في الشريط العلوي ولا في صناديق الخياس")
    sys.exit(0)

import tkinter as tk
import customtkinter as ctk

ns = {"ctk": ctk, "tk": tk}
exec("class A:\n" + textwrap.indent(member("flow_wrap"), "    "), ns)
root = ctk.CTk()
root.geometry("520x300")
bar = ctk.CTkFrame(root, fg_color="transparent")
bar.pack(fill="x")
btns = [ctk.CTkButton(bar, text=f"زر {i}", width=140) for i in range(6)]
for b in btns:
    b.pack(side="left")
reflow = ns["A"]().flow_wrap(bar, btns, side="left", padx=4, pady=2)


def settle():
    for _ in range(6):
        root.update()


settle()
rows = reflow(force=True)
settle()
assert rows >= 2, rows
masters = [str(b.pack_info()["in"]) for b in btns]
assert len(set(masters)) == rows and all(b.winfo_ismapped() for b in btns), "كلها ظاهرة على أكثر من سطر"
assert all(b.winfo_x() >= 0 and b.winfo_x() + b.winfo_width() <= bar.winfo_width() + 2 for b in btns), "لا شيء خارج العرض"
first = [b for b in btns if str(b.pack_info()["in"]) == masters[0]]
assert first == btns[:len(first)], "بالترتيب"
root.geometry("1200x300")
settle()
assert reflow(force=True) == 1
settle()
assert len({str(b.pack_info()["in"]) for b in btns}) == 1, "العرض يتسع: سطرٌ واحد"
print(f"✔ الصفّ الملتفّ: ستة أزرار في {rows} أسطر على ٥٢٠ (كلها ظاهرة بترتيبها داخل العرض)، وسطرٌ واحد على ١٢٠٠")

# كتلةٌ وحدها في سطرها: تُخبَر (لتصير شريطاً أفقياً)، وعرضها للرصف من _flow_need
CALLS = []
box = ctk.CTkFrame(bar, width=600, height=40)
box._flow_alone = lambda alone: CALLS.append(alone)
box._flow_need = lambda: 600
bar2 = [*btns[:2], box]
reflow2 = ns["A"]().flow_wrap(bar, bar2, side="left")
root.geometry("700x300")
settle()
reflow2(force=True)
assert CALLS and CALLS[-1] is True, "وحدها في سطرها"
root.geometry("1400x300")
settle()
reflow2(force=True)
assert CALLS[-1] is False, "مع غيرها"
root.destroy()
print("✔ الكتلة وحدها في سطرها تُخبَر فتصير شريطاً رفيعاً، وعرضها للرصف ثابت (لا يتأرجح الرصف)")
print("\n✅ 2.03.1: لا زرّ يُقصّ في الشريط العلوي ولا في صناديق الخياس")
