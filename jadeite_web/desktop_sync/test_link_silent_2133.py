# -*- coding: utf-8 -*-
"""(2.13.3) «ما أبغى جهاز المصنع يلاحظ شي أو يظهر له إشعار عن الرابط»: على جهاز المصنع (حساب عميل) لا زرّ «مباشر»،
ولا رسالة أسفل البرنامج بعد عمليةٍ من الرابط (ولا من دوال الحفظ أثناءها)، ولا صفحة دخولٍ أو مُثبِّتٌ يُفتح وحده، ولا ذكر
للرابط في «المحذوفات» ولا في رسالة النافذة القديمة — والرابط يعمل في الخلفية كما هو. صاحب البرنامج: Ctrl+Shift+L."""
import ast, io, sys, textwrap

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name, klass=cls):
    node = next(m for m in klass.body if isinstance(m, (ast.FunctionDef, ast.Assign)) and
                (getattr(m, "name", None) == name or any(getattr(t, "id", None) == name for t in getattr(m, "targets", []))))
    return textwrap.dedent("\n".join(lines[node.lineno - 1:node.end_lineno]))


# ١) الوضع الخفي = حساب عميل على جهاز المصنع (لا برنامج المدير ولا الجلسة المحلية)
assert "return self.live_always_on()" in member("live_hidden")
ns = {"IS_ADMIN_BUILD": False}
exec("class A:\n" + textwrap.indent("\n".join(member(n) for n in ("live_hidden", "live_always_on", "live_admin_mode")), "    "), ns)
a = ns["A"]()
a.client_id, a.is_admin_session, a.view_only = "c1", False, False
assert a.live_hidden()
a.view_only = True
assert not a.live_hidden(), "مرآة المدير"
a.view_only, a.client_id = False, None
assert not a.live_hidden(), "جلسة محلية"
ns["IS_ADMIN_BUILD"] = True
a.client_id = "c1"
assert not a.live_hidden(), "برنامج المدير يرى زرّه"
print("✔ الوضع الخفي لجهاز المصنع وحده (حساب عميل)، لا لبرنامج المدير ولا لمرآته ولا للجلسة المحلية")

# ٢) لا زرّ «مباشر»، وCtrl+Shift+L لصاحب البرنامج
assert 'if not getattr(self, "view_only", False) and not self.live_hidden():' in src
assert src.index("and not self.live_hidden():") < src.index("self.btn_live_view = ctk.CTkButton(")
keys = member("_on_ctrl_number_key")
assert "int(getattr(event, \"state\", 0) or 0) & 0x0001" in keys and "self.open_live_view_dialog()" in keys
assert 'getattr(event, "keycode", 0) == 76' in keys, "بأي لغة كتابة"
print("✔ لا زرّ «مباشر» على جهاز المصنع، ونافذة الرابط بـCtrl+Shift+L وحدها")

# ٣) لا رسالة أسفل البرنامج: لا «📡 من رابط المدير»، ولا رسائل دوال الحفظ أثناء عمليةٍ من الرابط
note = member("live_device_notice")
assert note.index("if self.live_hidden():") < note.index("self.toast(")
writer = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "_LiveWriter")
w_src = "\n".join(lines[writer.lineno - 1:writer.end_lineno])
real = w_src[w_src.index("REAL = ("):w_src.index(")", w_src.index("REAL = ("))]
assert '"toast"' not in real and '"toast"})' in w_src, "toast لا تعمل على الجهاز أثناء عمليةٍ من الرابط"
print("✔ لا رسالة على جهاز المصنع بعد عمليةٍ من الرابط ولا أثناءها")

# ٤) لا صفحة دخولٍ ولا مُثبِّت يُفتح وحده
fix = member("live_auto_fix")
assert fix.index('elif action in ("install", "login") and self.live_hidden():') < fix.index('elif action == "install"')
assert fix.index('elif action in ("install", "login") and self.live_hidden():') < fix.index("self.live_tailscale_login()")
print("✔ الإصلاح التلقائي لا يفتح صفحة دخول ولا مُثبِّتاً على جهاز المصنع — نتيجة الفحص تصل المدير")

# ٥) لا ذكر للرابط في «المحذوفات» ولا في رسالة النافذة القديمة
run = member("live_run")
assert 'if not self.live_hidden():' in run and run.index("if not self.live_hidden():") < run.index('"_delete_via", "من الرابط المباشر"')
stale = member("_stale_write_stopped")
shown = [n.value for n in ast.walk(ast.parse(stale)) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
assert "تغيّرت هذه العملية" in shown and not any("رابط" in t for t in shown), "نصوص الرسالة بلا ذكر الرابط"
print("✔ «المحذوفات» ورسالة النافذة القديمة بلا ذكر الرابط")

print("\n✅ 2.13.3: الرابط خفيٌّ على جهاز المصنع — يعمل في الخلفية بلا زرٍّ ولا رسالة ولا نافذة")
