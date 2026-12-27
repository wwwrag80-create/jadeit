# (2.17.2) لا زر ولا خانة تُدفع خارج شاشتها (جدولٌ يأخذ مكانها) — بحجم الشاشة المعطى: GEO=1093x582 وxvfb بالحجم نفسه
KIND = (ctk.CTkButton, ctk.CTkEntry, ctk.CTkComboBox, ctk.CTkOptionMenu, ctk.CTkSegmentedButton)


def label(w):
    for a in ("text", "placeholder_text"):
        try: return str(w.cget(a))[:40]
        except Exception: pass
    return type(w).__name__


def parents(w, root):
    out, p = [], w.master
    while p is not None and p is not root: out.append(p); p = p.master
    return out


def hidden(root):
    """المرصوص في شاشته ولا يظهر، أو خارج النافذة، أو مضغوط (وما داخل تمريرٍ يُمرَّر إليه)"""
    right, bottom, out = app.winfo_rootx() + app.winfo_width(), app.winfo_rooty() + app.winfo_height(), []
    for w in walk(root):
        if not isinstance(w, KIND) or not w.winfo_manager() or any("canvas" in str(p).split(".")[-1] for p in parents(w, root)): continue
        why = None
        if not w.winfo_viewable():
            q = w
            while q is not root and not q.master.winfo_viewable(): q = q.master
            if q is not root and q.winfo_manager() and all(c.winfo_manager() for c in parents(w, q)): why = "لا يظهر"
        elif w.winfo_rooty() + w.winfo_height() > bottom + 2 or w.winfo_rootx() + w.winfo_width() > right + 2 or w.winfo_rootx() < app.winfo_rootx() - 2:
            why = "خارج النافذة"
        elif w.winfo_height() < w.winfo_reqheight() * 0.7 or w.winfo_width() < w.winfo_reqwidth() * 0.45: why = "مضغوط"
        if why: out.append(f"«{label(w)}» {why}")
    return sorted(set(out))


def check(screen, part=""):
    name = f"{screen}/{part}" if part else screen
    pump(0.15); bad = hidden(app.tabview._wrappers[screen]); ok(not bad, f"{name}: كل الأزرار والخانات ظاهرة" if not bad else f"{name}: {bad}")


for n in SCREENS:
    app.navigate_to_screen(n)
    if n == "مراحل التصنيع":
        for st in ["المصنعين", "المركبين"] + [c for c in app.get_all_stage_categories() if not app.box_hidden(c)]:
            app.switch_op_stage(st); check(n, st)
    elif n == "المبيعات":
        for sub in SUBTABS: app.switch_sales_subtab(sub); check(n, sub)
    else: check(n)

# (2.17.3) صف «الفترة» أعلى الرئيسية: كل أزراره ظاهرة كاملة ولا شيء تحت مختار الفترة — في الشهر الحالي، وفي شهرٍ مضى له صفوفٌ ناقصة
def period_bar(what):
    pump(0.3); bar = [w for w in walk(app.period_column) if isinstance(w, KIND + (ctk.CTkLabel,)) and w.winfo_manager()]
    left, right = app.top_frame.winfo_rootx(), app.top_frame.winfo_rootx() + app.top_frame.winfo_width()
    cut = [label(w) for w in bar if not w.winfo_viewable() or w.winfo_width() < w.winfo_reqwidth() - 1 or w.winfo_rootx() < left or w.winfo_rootx() + w.winfo_width() > right]
    under = [label(w) for w in bar if w.winfo_rooty() >= app.combo_active_period.winfo_rooty() + app.combo_active_period.winfo_height()]
    ok(not cut and not under, f"صف الفترة ({what}): كله ظاهر ولا شيء تحتها" if not cut and not under else f"صف الفترة ({what}): مقصوص {cut} — تحتها {under}")


app.show_home_screen(); period_bar("الشهر الحالي"); shown = app.current_display_month
G.missing_rows = lambda self, month=None: [] if self.current_display_month == shown else [{}] * 12
app.combo_active_period.set("2025-01"); app.on_period_changed("2025-01"); period_bar("شهرٌ مضى له صفوفٌ ناقصة")
x = lambda w: w.winfo_rootx(); clear = [w for w in walk(app.period_column) if isinstance(w, ctk.CTkButton) and w.winfo_manager() and "تصفير" in label(w)]
ok(app.btn_missing_rows.winfo_manager() and (not clear or 0 < x(clear[0]) - x(app.btn_missing_rows) - app.btn_missing_rows.winfo_width() < 20), "و«صفوف ناقصة» يسار «تصفير البيانات» مباشرة")
