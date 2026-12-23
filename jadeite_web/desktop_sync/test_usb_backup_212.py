# -*- coding: utf-8 -*-
"""2.12 النسخ التلقائي للفلاشة والاستعادة على جهازٍ آخر: الفلاشة تُعرف بعلامتها ولو تغيّر حرفها، والنسخ سليمٌ بواجهة sqlite
ومعه وصفه، وآخر 30 يوماً، ويُنسخ ما تغيّر وحده، وجهازٌ جديد يجد نسخ حسابه فيعرض استعادتها، والاستعادة من أي ملف."""
import ast, contextlib, io, json, os, re, sqlite3, sys, tempfile, textwrap

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
lines = src.splitlines()


def module_src(name):
    node = next(n for n in tree.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
                or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets)))
    return ast.get_source_segment(src, node)


env = {"os": os, "json": json, "re": re, "sqlite3": sqlite3, "contextlib": contextlib}
for n in ("USB_BACKUP_PREF", "USB_FOLDER", "USB_MARKER", "USB_KEEP_DAYS", "BACKUP_INFO_TABLE", "usb_drive_roots", "usb_split_root",
          "usb_read_marker", "usb_find_target", "sqlite_ro_uri", "usb_scan_backups", "usb_backup_meta"):
    exec(module_src(n), env)

# ═══ ١) الفلاشة بعلامتها ولو تغيّر حرفها ═══
t = tempfile.mkdtemp()
E, F = os.path.join(t, "E"), os.path.join(t, "F")
os.makedirs(E); os.makedirs(F)
root, rel = env["usb_split_root"](os.path.join(E, "شغل", "Factory-Backups"), roots=[E])
assert root == E and rel == os.path.join("شغل", "Factory-Backups")
folder = os.path.join(E, "شغل", "Factory-Backups")
os.makedirs(folder)
open(os.path.join(folder, ".factory_backup_target"), "w").write(json.dumps({"id": "abc"}))
pref = {"id": "abc", "rel": rel, "path": folder}
assert env["usb_find_target"](pref, roots=[E]) == folder
os.rename(os.path.join(E, "شغل"), os.path.join(F, "شغل"))
assert env["usb_find_target"](pref, roots=[E, F]) == os.path.join(F, "شغل", "Factory-Backups"), "حرفٌ آخر: بعلامتها"
assert env["usb_find_target"]({"id": "zzz", "rel": rel, "path": folder}, roots=[E, F]) is None, "فلاشةٌ أخرى لا"
assert env["usb_find_target"](None, roots=[F]) is None
print("✔ الفلاشة تُعرف بعلامتها (رقمٌ عشوائي) ولو تغيّر حرفها، وفلاشةٌ أخرى لا تُقبل")

# ═══ ٢) جهازٌ جديد يجد نسخ حسابه ═══
nf = os.path.join(F, "شغل", "Factory-Backups")
for name, cid, tm in (("أ_2026-12-09", "c1", "2026-12-09 10:00:00"), ("أ_2026-12-10", "c1", "2026-12-10 09:00:00"),
                      ("ب_2026-12-10", "c2", "2026-12-10 11:00:00")):
    sqlite3.connect(os.path.join(nf, name + ".db")).close()
    json.dump({"client_id": cid, "time": tm, "rows": 5}, open(os.path.join(nf, name + ".json"), "w"))
found = env["usb_scan_backups"]("c1", roots=[E, F])
assert [os.path.basename(p) for p, _m in found] == ["أ_2026-12-10.db", "أ_2026-12-09.db"], "حسابه وحده، الأحدث أولاً"
assert len(env["usb_scan_backups"](None, roots=[F])) == 3 and env["usb_scan_backups"]("c1", roots=[E]) == []
print("✔ جهازٌ جديد يجد نسخ حسابه على أي فلاشة موصولة (في جذرها أو مجلدٍ فيه)، الأحدث أولاً")

# ═══ ٣) البرنامج ═══
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    node = next(m for m in cls.body if isinstance(m, ast.FunctionDef) and m.name == name)
    return "\n".join(lines[node.lineno - 1:node.end_lineno])


tick = member("usb_tick")
assert "threading.Thread(target=work" in tick and "self.after(self.USB_TICK_MS, self.usb_tick)" in tick, "في الخلفية كل دقيقة"
assert 'sigs.get(t["id"]) != sig' in member("usb_sync_round"), "وما تغيّر وحده"
assert "self.usb_backup_now_blocking()" in member("on_app_closing"), "وعند الإغلاق"
assert "self.view_only_blocked()" in member("restore_from_file_dialog")
offer = member("offer_usb_restore_if_new")
assert "usb_scan_backups(self.client_id or None)" in offer and 'f[1].get("client_id") == str(self.client_id or "")' in offer
assert "self.open_restore_window()" in member("open_backup_restore_window"), "لا نسخ على الجهاز ← من الفلاشة أو ملف"
assert "self.build_usb_indicator()" in src and '"open_usb_backup_window"' in src
assert "not IS_ADMIN_BUILD" in member("usb_enabled") and 'getattr(self, "view_only", False)' in member("usb_enabled")
# (2.13) المستخدم لم يجد زرّ الفلاشة: ظاهرٌ في الشريط العلوي، وأول نافذة النسخ، والمؤشر السفلي قبل الإعداد
assert "اختر فلاشة" in member("usb_status_text"), "المؤشر السفلي ظاهرٌ قبل الإعداد"
bm = member("open_backup_manager")
assert bm.index("نسخ واستعادة — فلاشة أو قرص") < bm.index("مجلد ملفات النظام:"), "زر الفلاشة أول النافذة"
assert '(self.usb_enabled(), "💾 نسخ واستعادة", 118, self.open_usb_backup_window,' in src, "زرٌّ مباشر بجانب النسخ الاحتياطي"
ow = member("open_usb_backup_window")
assert ow.index("if not self.usb_enabled():") < ow.index("ctk.CTkToplevel(self)"), "نسخة المدير: تشرح أين تعمل الفلاشة"
print("✔ البرنامج: في الخلفية لما تغيّر وحده (وعند الإغلاق)، وجهازٌ جديد يعرض نسخته وحده، والزر ظاهرٌ في الشريطين")

print("\n✅ 2.12: الفلاشة تُعرف بعلامتها، والنسخ التلقائي سليم (التفصيل والذهاب والإياب: test_usb_restore_215)")
