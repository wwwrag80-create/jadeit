# -*- coding: utf-8 -*-
"""فحص شامل قبل أي تسليم — شغّله بعد أي تعديل"""
import os, subprocess, sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"

PY = sys.executable or "python3"

# نصوص الفحوص عربية وفيها ✔: UTF-8 دائماً — على ويندوز يُقرأ المخرج بترميز الجهاز (cp1256) إن شُغّل
# البناء من نافذة أوامر عادية بدل ملف .bat، فيفشل الفحص عند طباعة ✔ لا لعيب في البرنامج
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
# على لينكس وCI: أقفال ملفات ويندوز محاكاة (حذف ملف مفتوح أو استبداله يُرفض) — فما ينجح هنا ينجح
# عند بناء exe على ويندوز أيضاً
_WINLOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "checks_support", "winlock")
if os.name != "nt" and os.path.isdir("/proc/self/fd") and os.path.isdir(_WINLOCK):
    ENV["PYTHONPATH"] = _WINLOCK + (os.pathsep + ENV["PYTHONPATH"] if ENV.get("PYTHONPATH") else "")

CHECKS = [
    ("الصياغة",            [PY, "-c", f"import ast,io; ast.parse(io.open('{TARGET}',encoding='utf-8').read())"]),
    ("متغيّرات قبل تعريفها", [PY, "check_unbound.py", TARGET]),
    ("أمان الخيوط",         [PY, "check_thread_safety.py"]),
    ("الفحص البنيوي",       [PY, "final_audit.py", TARGET]),
    ("الاسترجاع بعد إعادة التثبيت", [PY, "test_reinstall_restore.py"]),
    ("الرصيد الحالي",       [PY, "test_total_balance.py"]),
    ("الذهب عند القسم",     [PY, "test_gold_at_section.py"]),
    ("سعر الذهب",           [PY, "test_gold_price.py"]),
    ("دورة صندوق الخياس",   [PY, "test_box_lifecycle.py"]),
    ("إصلاح صلاحية المزامنة", [PY, "test_sync_permission_fix.py"]),
    ("صافي الطقوم",         [PY, "test_sales_net.py"]),
    ("محاسبة الدفعة ١٢",     [PY, "test_v12_accounting.py"]),
    ("عزل السطور المعلوماتية", [PY, "test_memo_status.py"]),
    ("ترحيل السطور القديمة", [PY, "test_memo_migration.py"]),
    ("تطابق شريط الخزينة",   [PY, "test_treasury_match.py"]),
    ("ربح/خسارة الطقم",     [PY, "test_sets_profit.py"]),
    ("توافق التحديث",       [PY, "test_upgrade_compat.py"]),
    ("صف الإجمالي الثابت",  [PY, "test_sticky_totals.py"]),
    ("تعديل الصف والجلب",   [PY, "test_row_edit_lookup.py"]),
    ("التحديث الكسول",      [PY, "test_lazy_refresh.py"]),
    ("خياس المركب",         [PY, "test_assembler_khayas.py", TARGET]),
    ("قواعد رقم التشغيل",   [PY, "test_set_number_rules.py"]),
    ("تنقّل نوافذ التعديل", [PY, "test_edit_navigation.py"]),
    ("التاريخ والتراجع",     [PY, "test_live_date_undo.py"]),
    ("الفترة المحاسبية",     [PY, "test_period_field.py"]),
    ("أمان حذف الاسم",      [PY, "test_delete_name_safety.py"]),
    ("ترتيب الأسماء",       [PY, "test_name_order.py"]),
    ("عزل الفترات",         [PY, "test_period_isolation.py"]),
    ("صندوق بوليش 2",       [PY, "test_final_polish_box.py"]),
    ("اتجاه المزامنة",      [PY, "test_one_way_sync.py"]),
    ("ترحيل رصيد الفترة",   [PY, "test_opening_balance.py"]),
    ("خياس كل فترة",        [PY, "test_khayas_per_period.py"]),
    ("ختم فترة الإقفال",    [PY, "test_closing_period_stamp.py"]),
    ("خياس فعلي لكل فترة",  [PY, "test_live_khayas_rows.py"]),
    ("دفتر الفترات الموحّد", [PY, "test_period_ledger.py"]),
    ("معادلة الخياس الفعلي", [PY, "test_khayas_formula.py"]),
    ("قالب الطباعة",        [PY, "test_print_template.py"]),
    ("الشريط الجانبي",      [PY, "test_sidebar_ui.py"]),
    ("البناء الكسول",       [PY, "test_lazy_screens.py"]),
    ("نظام التصميم",        [PY, "test_design_system.py"]),
    ("تحسينات الواجهة",     [PY, "test_ui_polish.py"]),
    ("إعادة استخدام الجداول", [PY, "test_tree_reuse.py"]),
    ("الأداء والمزامنة",     [PY, "test_perf_and_sync.py"]),
    ("بلا اهتزاز",          [PY, "test_no_flicker.py"]),
    ("شاشة الترحيب والدخول", [PY, "test_login_screen.py", TARGET]),
    ("الواجهات والمحاسبة ٣",  [PY, "test_screens_v3.py", TARGET]),
    ("السرعة وملء الشاشة",   [PY, "test_speed_fullscreen.py", TARGET]),
    ("الدفعة الرابعة",       [PY, "test_screens_v4.py", TARGET]),
    ("الفاقد والمسترجع",     [PY, "test_loss_recovery.py", TARGET]),
    ("مرآة المدير الحرفية",   [PY, "test_admin_snapshot.py", TARGET]),
    ("مظهر العميل من لوحة المدير", [PY, "test_admin_look.py", TARGET]),
    ("المدير لا يلمس ملفات العميل", [PY, "test_admin_isolation.py", TARGET]),
    ("لا دمج للصفوف بالتعديل",  [PY, "test_row_move_guard.py", TARGET]),
    ("حذف حساب وعرض العميل",  [PY, "test_account_delete_viewonly.py", TARGET]),
    ("تعديل اسم الحساب",       [PY, "test_account_rename.py", TARGET]),
    ("قبض المصنّعين وشغل 4 والسلاسل والخزينة", [PY, "test_mfg_receipts.py", TARGET]),
    ("تعديل فواتير المبيعات الصادرة", [PY, "test_sale_invoice_edit.py", TARGET]),
    ("تتبع رقم التشغيل والقالب والتحليل", [PY, "test_set_tracking.py", TARGET]),
    ("قالب رقم التشغيل: بناء الطقم", [PY, "test_set_builder.py", TARGET]),
    ("إقفال الفترة وسجل التغييرات وكشف كل عملية", [PY, "test_period_lock.py", TARGET]),
    ("صناديق المصنع وكشف الحساب: من/إلى", [PY, "test_factory_boxes.py", TARGET]),
    ("أزرار أقسام الخياس",   [PY, "test_khayas_buttons.py", TARGET]),
    ("المبيعات: المعلقات والبيان", [PY, "test_sales_suspend.py", TARGET]),
    ("نظام التصميم المحدَّث",  [PY, "test_design_v2.py", TARGET]),
    ("اللوحة الهادئة الموحّدة", [PY, "test_calm_palette.py", TARGET]),
    ("المراجعة الشاملة",      [PY, "test_full_review.py", TARGET]),
    ("التراجع الخفيف",        [PY, "test_undo_log.py", TARGET]),
    ("فحص سلامة الحسابات",    [PY, "test_integrity_check.py", TARGET]),
    ("تذكرة رقم التشغيل",      [PY, "test_job_ticket.py", TARGET]),
    ("أداء العمال",            [PY, "test_worker_performance.py", TARGET]),
    ("النسخة السحابية المضغوطة", [PY, "test_backup_payload.py", TARGET]),
    ("السحابة الخفيفة",          [PY, "test_cloud_light.py", TARGET]),
    ("الميزان الإلكتروني",      [PY, "test_scale_reader.py", TARGET]),
    ("لوحة المؤشرات",           [PY, "test_dashboard.py", TARGET]),
    ("أدوات الجداول والتنبيهات", [PY, "test_ui_tools.py", TARGET]),
    ("تذاكر طقوم المبيعات",     [PY, "test_sale_tickets.py", TARGET]),
    ("قالب فاتورة المبيعات",    [PY, "test_sales_invoice_template.py", TARGET]),
    ("ترقيم فواتير المبيعات",   [PY, "test_sale_invoice_numbering.py", TARGET]),
    ("خانات نوع عملية البيع",   [PY, "test_sale_kind_fields.py", TARGET]),
    ("الحفظ التلقائي لما لم يُرحَّل", [PY, "test_auto_drafts.py", TARGET]),
    ("ألوان القالب الورقي",      [PY, "test_paper_colors.py", TARGET]),
    ("طباعة قسم صناديق الخياس",  [PY, "test_khayas_print.py", TARGET]),
    ("المعاينة في نافذة Edge",   [PY, "test_edge_preview.py", TARGET]),
    ("العرض المباشر للمدير",     [PY, "test_live_view.py", TARGET]),
    ("لا يُحذف شيءٌ نهائياً",      [PY, "test_recycle_bin.py", TARGET]),
    ("لا يُحذف سطرٌ بتعديل الصف — مراجعة 1.97", [PY, "test_audit_197.py", TARGET]),
    ("هوية المصنع: الشعار والترويسة — 1.98", [PY, "test_brand_identity_198.py", TARGET]),
    ("رابط المدير ← جهاز المصنع — 1.99", [PY, "test_link_device_199.py", TARGET]),
    ("الرابط تلقائياً بالكامل — 2.00", [PY, "test_link_auto_200.py", TARGET]),
    ("الرابط والشاشة مطفأة (السكون الحديث) — 2.00.1", [PY, "test_link_awake_2001.py", TARGET]),
    ("النسبة الثابتة وكم التعديل والرابط في الخلفية والبحث عن الطقم — 2.02", [PY, "test_sales_ratio_202.py", TARGET]),
    ("نقل العامل إلى فترة أخرى والسنوات بفتراتها — 2.03", [PY, "test_worker_period_203.py", TARGET]),
    ("لا زرّ يُقصّ في الشريط العلوي وصناديق الخياس — 2.03.1", [PY, "test_layout_204.py", TARGET]),
    ("الجهاز طبيعي بلا «السماح» والجوال يحفظ كل شيء مضغوطاً — 2.04/2.06", [PY, "test_link_background_204.py", TARGET]),
    ("الرابط والجهاز مطفأ: الجوال يحفظ ويحسب ويسجّل — 2.05", [PY, "test_link_offline_205.py", TARGET]),
    ("رابط المدير الكامل: الأمان والأقفال والترحيل الذرّي والحارس — 2.07", [PY, "test_link_207.py", TARGET]),
    ("استبعاد صف المصنعين/المركبين والبحث بالحالة — 2.08", [PY, "test_row_exclusion_208.py", TARGET]),
    ("الرابط بلا إشعارات (أُلغيت إشارة الإيقاظ) — 2.09/2.13.2", [PY, "test_link_push_209.py", TARGET]),
    ("الرابط المفتوح يتحدث وحده (اللابتوب) — 2.09.1", [PY, "test_link_live_2091.py", TARGET]),
    ("نشر تحديث العملاء من برنامج المدير — 2.10", [PY, "test_publish_update_210.py", TARGET]),
    ("نسبة الخياس لكل فترة ولكل عامل، بالألف أو بالمئة — 2.11/2.13", [PY, "test_allowance_rates_211.py", TARGET]),
    ("البرنامج يُترجَم على كل إصدارات بايثون المثبّتة — 2.11", [PY, "test_py_compat.py", TARGET]),
    ("النسخ التلقائي للفلاشة والاستعادة على جهازٍ آخر — 2.12", [PY, "test_usb_backup_212.py", TARGET]),
    ("أكثر من فلاشة، والاستعادة على أي جهاز ذهاباً وإياباً، والرابط بلا لوحة تحكم — 2.15", [PY, "test_usb_restore_215.py", TARGET]),
    ("رابط المدير: الفترة والقسم المطلوبان هما المعروضان، ولكل سنةٍ فتراتها — 2.15", [PY, "test_link_period_215.py", TARGET]),
    ("حذف صندوق خياس: حركاته وحده بلا بوليش 1، والأساسي يُخفى — 2.13", [PY, "test_box_delete_213.py", TARGET]),
    ("زرّ «مباشر» بحاله، والرابط بلا رسائل ولا إشعارات — 2.13.3 / 2.14.0", [PY, "test_link_silent_2133.py", TARGET]),
    ("لا صفّ يُحذف من شهرٍ آخر، ولا حفظٌ يفشل بصمت، والاستعادة — 2.14.0", [PY, "test_row_loss_2140.py", TARGET]),
    ("تعديل الفاتورة المرحّلة يُعتمد في كل خانة وكل مكان، والماس بلا فصوص — 2.16", [PY, "test_sale_edit_216.py", TARGET]),
    ("لا نصوص توضيحية في النظام — 2.16", [PY, "test_no_help_texts_216.py", TARGET]),
    ("شاشاتٌ جاهزة، وتعديلٌ بلا نسخة، وقيمةٌ خطأ لا تضيع — 2.17", [PY, "test_ops_2170.py", TARGET]),
    ("كل نافذة تعديل بخانات إدخالها كلها — 2.17.2", [PY, "test_edit_windows_2172.py", TARGET]),
    ("الصف يبقى في فترته، وما غاب يعود — 2.17.3", [PY, "test_periods_2173.py", TARGET]),
    ("ما أظهره الفحص الشامل — 2.17.5", [PY, "test_audit_2175.py", TARGET]),
    ("نسخة الرابط السحابية وصورة الفاتورة — 2.18", [PY, "test_link_copy_218.py", TARGET]),
    ("فتح الشاشات فوراً",        [PY, "test_instant_screens.py", TARGET]),
    ("زر تحديث البرنامج",        [PY, "test_app_update.py", TARGET]),
    ("التحديث السريع .jup",      [PY, "test_hot_update.py", TARGET]),
    ("مدة الاشتراك والأجهزة",    [PY, "test_access_control.py", TARGET]),
    ("البحث الشامل والطباعة",   [PY, "test_ui_extras.py", TARGET]),
]

failed = []
for name, cmd in CHECKS:
    r = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", env=ENV)
    ok = r.returncode == 0
    print(f"{'✔' if ok else '✘'} {name}")
    if not ok:
        failed.append(name)
        print((r.stdout + r.stderr).strip()[-600:])

print()
if failed:
    print(f"✘ فشل: {'، '.join(failed)}")
    sys.exit(1)
print(f"✅ كل الفحوص نجحت — {TARGET} جاهز")
