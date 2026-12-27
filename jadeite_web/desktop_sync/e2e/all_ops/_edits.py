# (2.17.2) كل نافذة تعديل فيها خانات شاشة إدخالها كلها، وما يُعدَّل فيها = ما يُسجَّل به من البداية حرفياً
# لكل خانة: عمليةٌ تُسجَّل بقيمة ثم تُعدَّل الخانة من نافذتها، وتُقارن حركاتها بعمليةٍ سُجّلت بالقيمة الجديدة من البداية
for cat, nm in (("المصنعين", "أحمد"), ("المصنعين", "خالد"), ("المركبين", "سالم"), ("المركبين", "ناصر"), ("الموردين", "مورد أ")):
    app.categories[cat].append(nm); app.save_name_to_db(nm, cat)
app.recalculate_all()
CB = ctk.CTkComboBox
STAGE = "صب داخلي"


def shape(inv):
    return (str(inv["التاريخ"])[:10], inv["الاسم"], inv["النوع"], round(float(inv["الوزن"] or 0), 2), float(inv.get("قبل") or 0),
            float(inv.get("بعد") or 0), inv["البيان"] or "", inv["settled_status"], float(inv.get("trees_count") or 0),
            re.sub(r"^JE-\d+$", "JE", str(inv.get("set_number") or "")), str(inv.get("row_number") or ""), inv["period"])


def added(before):
    return sorted((i for i in app.invoices.values() if i["رقم الفاتورة"] not in before), key=lambda i: i["رقم الفاتورة"])


def clean(before):
    for i in added(before): app.delete_invoice_from_db(i["رقم الفاتورة"], any_period=True)
    app.recalculate_all(); shown.clear(); errors.clear()


def by_title(win, title):
    e = entries(win)
    hit = [v for k, v in e.items() if isinstance(k, str) and k.replace(":", "").strip() == title] or \
          [v for k, v in e.items() if isinstance(k, str) and title in k]
    assert hit, f"لا خانة «{title}» في نافذة التعديل: {[k for k in e if isinstance(k, str)]}"
    return hit[0]


def window(open_edit):
    """التعديل من نافذته: تُفتح وتُكتب خاناتها بعناوينها ويُضغط الحفظ"""
    def go(posted, change):
        w = dialog(open_edit, posted)
        for label, v in change.items():
            box = by_title(w, label)
            if isinstance(box, CB) and box.cget("state") == "readonly": assert v in box.cget("values"), f"«{v}» ليس في قائمة «{label}»: {box.cget('values')}"
            fill(box, v)
        click(w, "حفظ"); pump(0.05)
        assert not w.winfo_exists(), f"النافذة لم تُغلق: {[x[1:] for x in shown if x[0] in ('warn', 'error')]}"
    return go


def same(title, enter, first, change, open_edit, undo=True):
    """enter(**first) ثم تعديل الخانات change={عنوانها في النافذة: (اسمها في الإدخال، القيمة الجديدة)} = enter(**الجديد)"""
    before = set(app.invoices)
    try:
        shown.clear(); errors.clear(); enter(**first); pump(0.02)
        posted = added(before)
        assert posted, f"لم تُسجَّل: {shown[-1:]}"
        was = [shape(i) for i in posted]
        open_edit(posted, {label: v for label, (_k, v) in change.items()})
        said = [x[1:] for x in shown if x[0] in ("warn", "error")]
        assert not said and not errors, f"تنبيه: {said} {errors[:1]}"
        got = [shape(i) for i in added(before)]
        bad = mem_equals_db()[:2] + numbers_ok(app.current_display_month) + integrity()
        if undo: app.undo_last_action(); pump(0.05)             # خطوةٌ واحدة تعيد الحركات كلها كما سُجّلت
        back = [shape(i) for i in added(before)] if undo else was
        clean(before)
        enter(**{**first, **{k: v for k, v in change.values()}}); pump(0.02)
        want = [shape(i) for i in added(before)]
        clean(before)
        why = []
        if sorted(got) != sorted(want): why.append(f"بالتعديل {sorted(set(got) - set(want))} وبالإدخال {sorted(set(want) - set(got))}")
        if back != was: why.append(f"التراجع: {back} والأصل {was}")
        ok(not why and not bad, title + ("" if not (why or bad) else f": {why} {bad}"))
    except Exception as e:
        import traceback
        ok(False, f"{title}: {type(e).__name__} {e} | {traceback.format_exc()[-300:]}")
        for x in list(app.winfo_children()):
            if isinstance(x, ctk.CTkToplevel): x.destroy()
        clean(before)


def sweep(name, enter, first, fields, open_edit, undo=True):
    """كل خانة وحدها، ثم الخانات كلها معاً. fields: {عنوان النافذة: (اسم الإدخال، القيمة الجديدة)}"""
    for label, kv in fields.items():
        same(f"{name}: {label} ← {kv[1] or '(تُمسح)'}", enter, first, {label: kv}, open_edit, undo)
    same(f"{name}: الخانات كلها معاً", enter, first, fields, open_edit, undo)


def day_enter(fn):
    """day يُكتب تاريخاً كاملاً في النافذة، ورقم يومٍ في الإدخال"""
    return lambda **k: fn(**{a: (int(b[-2:]) if a == "day" and isinstance(b, str) else b) for a, b in k.items()})
