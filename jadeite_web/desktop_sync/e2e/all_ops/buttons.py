# كل زرٍّ ظاهر في كل شاشة وقسم وفي النوافذ التي تفتحها: يُضغط (وكل تأكيدٍ جوابه «لا») — لا خطأ، ولا يتغيّر شيء في القاعدة
import tkinter.filedialog as fd
for n in ("asksaveasfilename", "askopenfilename", "askdirectory"):
    setattr(fd, n, lambda *a, **k: "")
tk.Menu.post = tk.Menu.tk_popup = lambda self, *a, **k: None
ctk.CTkInputDialog = type("D", (), {"__init__": lambda s, *a, **k: None, "get_input": lambda s: None})
import webbrowser, subprocess
webbrowser.open = lambda *a, **k: True
for n in ("open_in_edge_window", "open_folder", "_open_file", "_print_file", "restart_app", "open_app_update", "open_restore"):
    if hasattr(G, n): setattr(G, n, lambda self, *a, **k: None)
for cat, nm in (("المصنعين", "أحمد"), ("المركبين", "سالم"), ("الموردين", "زبون")):
    with sqlite3.connect(app.db_path) as c: c.execute("INSERT OR IGNORE INTO names (name, category) VALUES (?, ?)", (nm, cat))


def mv(name, typ, w, row="", sn="", **k):
    app.invoice_counter += 1; i = app.invoice_counter
    r = {"رقم الفاتورة": i, "التاريخ": f"{CUR}-05 10:{i % 60:02d}:00", "الاسم": name, "النوع": typ, "الوزن": w, "البيان": "", "settled_status": "ACTIVE",
         "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0, "set_number": sn, "row_number": row}
    r.update(k)              # في القاعدة مباشرة: برنامج المدير يعرض حساب العميل ولا يكتب فيه
    with sqlite3.connect(app.db_path) as c:
        c.execute("INSERT INTO invoices (invoice_id, date_time, name, op_type, weight, before_w, after_w, note, settled_status, trees_count, set_number, "
                  "row_number, manual_no, period, sale_kind) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (i, r["التاريخ"], name, typ, w, r["قبل"], r["بعد"], "", "ACTIVE", 0.0, sn, row, r.get("رقم الفاتورة اليدوي", ""), CUR, r.get("sale_kind", "")))


mv("المصنع", "وارد ذهب (عيار 18)", 1000.0, sn="1", قبل=1000.0, بعد=18.0)
mv("أحمد", "صرف ذهب", 100.0, "1", "51"); mv("أحمد", "المفنش ٨ بالالف", 95.0, "1", "51"); mv("سالم", "صرف ذهب", 94.0, "1", "51"); mv("سالم", "قبض ذهب", 93.0, "1", "51")
mv(app.CAST_NAME, "صرف كاستنج", 50.0, "1"); mv(app.CAST_NAME, "قبض كاستنج", 49.0, "1")
mv("التلميع", "صرف تلميع", 30.0, "1"); mv("التلميع/البف", "صرف تلميع بف", 20.0, "1"); mv("صب داخلي", app.get_stage_config("صب داخلي")[0], 10.0, "1")
mv("حساب الخزينة", "قيد يومي مدين", 5.0, sn="JE-90"); mv("زبون", "قيد يومي دائن", 5.0, sn="JE-90")
mv("زبون", "مبيعات ذهب", 40.0, sn="51", **{"رقم الفاتورة اليدوي": "7", "sale_kind": "ذهب"})
app.load_data_from_db(); app.recalculate_all(); pump(1.5)
assert len(app.invoices) == 13, len(app.invoices)
NEVER = ("القائمة الرئيسية", "تثبيت", "نشر", "خروج", "العملاء")          # تنقّلٌ، أو يخرج من البرنامج
mb.askyesno = lambda title="", message="", **k: (asked.append(title), False)[1]
mb.askyesnocancel = mb.askokcancel = lambda *a, **k: None
pressed, failed, wins = 0, [], set()


def buttons(root):
    return [w for w in walk(root) if isinstance(w, ctk.CTkButton) and w.winfo_ismapped() and str(w.cget("state")) != "disabled"
            and not any(x in str(w.cget("text")) for x in NEVER)]


def close_new(before):
    for w in list(app.winfo_children()):
        if w not in before and isinstance(w, (ctk.CTkToplevel, tk.Toplevel)) and w.winfo_exists():
            try: w.grab_release()
            except tk.TclError: pass
            w.destroy()


def press_all(tag, root, prepare, deep=True):
    """يضغط كل زر؛ ومع كل نافذةٍ تُفتح: أزرارها كذلك (مرةً لكل عنوان نافذة)"""
    global pressed
    n = len(buttons(root))
    for i in range(n):
        prepare(); bs = buttons(root)
        if i >= len(bs): break
        b, label = bs[i], str(bs[i].cget("text")).replace("\n", " ")
        before, state, stage = set(app.winfo_children()), dbstate(), getattr(app, "current_op_stage", None)
        errors.clear(); pressed += 1
        try:
            b.invoke(); pump(0.03)
        except Exception as e:
            errors.append(f"{type(e).__name__}: {e}")
        for w in [x for x in app.winfo_children() if x not in before and isinstance(x, ctk.CTkToplevel) and x.winfo_exists()]:
            title = re.sub(r"\d+", "", str(w.title()))
            if deep and title not in wins:
                wins.add(title)
                for k in range(len(buttons(w))):
                    if not w.winfo_exists(): break
                    inner = buttons(w)
                    if k >= len(inner): break
                    txt = str(inner[k].cget("text")); pressed += 1; inside = set(app.winfo_children())
                    try:
                        inner[k].invoke(); pump(0.02)
                    except Exception as e:
                        errors.append(f"{type(e).__name__}: {e}")
                    if errors: failed.append(f"{tag} ← «{label}» ← «{txt}»: {errors[0][-300:]}"); errors.clear()
                    close_new(inside)
        if errors: failed.append(f"{tag} ← «{label}»: {errors[0][-300:]}")
        close_new(before); after = dbstate()
        if (after[0], after[1]) != (state[0], state[1]):
            failed.append(f"{tag} ← «{label}»: تغيّرت القاعدة بلا تأكيد")
        if app.current_display_month != CUR: app.current_display_month = CUR; app.update_period_selector(); app.on_period_changed(CUR)


def select_first(root):
    for t in walk(root):
        if isinstance(t, ttk.Treeview) and t.winfo_ismapped() and t.get_children(""):
            t.selection_set(t.get_children("")[0]); app.update()


W = app.tabview._wrappers
for n in SCREENS:
    subs = [("", lambda: None)]
    if n == "مراحل التصنيع":
        subs = [(st, lambda st=st: app.switch_op_stage(st)) for st in ["المصنعين", "المركبين", app.SET_TRACK_KEY] + [c for c in app.get_all_stage_categories() if not app.box_hidden(c)]]
    elif n == "صناديق الخياس":
        subs = [(c, lambda c=c: app.switch_category_view(c)) for c in ["المصنعين", "المركبين", "الكاستنج"]]
    elif n == "المبيعات":
        subs = [(c, lambda c=c: app.switch_sales_subtab(c)) for c in SUBTABS]
    for sub, go in subs:
        def prep(n=n, go=go):
            if not (app.tabview.visible and app.tabview.current_screen == n): app.navigate_to_screen(n)
            go(); app.update(); select_first(W[n])
        prep(); t0, p0, f0 = time.time(), pressed, len(failed)
        press_all(f"{n}/{sub}" if sub else n, W[n], prep)
        ok(len(failed) == f0, f"{n}{'/' + sub if sub else ''}: {pressed - p0} زراً ({time.time() - t0:.0f} ث)" + "".join("\n    " + f for f in failed[f0:][:6]))
f0, p0 = len(failed), pressed
app.show_home_screen(); app.update()
press_all("الرئيسية", app.content_area, lambda: (app.show_home_screen(), app.update()))
ok(len(failed) == f0, f"الرئيسية: {pressed - p0} زراً" + "".join("\n    " + f for f in failed[f0:][:6]))
bad = mem_equals_db() + numbers_ok(CUR) + integrity()
ok(not bad, f"وبعد {pressed} ضغطة في {len(wins)} نافذة: البيانات كما هي {bad[:2]}")
