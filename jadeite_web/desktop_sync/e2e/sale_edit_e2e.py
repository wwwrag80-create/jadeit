# -*- coding: utf-8 -*-
"""e2e 2.16 — تعديل فاتورة المبيعات في البرنامج الحقيقي بلوحة المفاتيح والأزرار (HOME نظيف):
    HOME=<مجلد فارغ> xvfb-run -a -s "-screen 0 1366x768x24" python e2e/sale_edit_e2e.py <desktop_sync> <out> <build> 1366x768+0+0"""
import importlib.util, os, sys, time, sqlite3
DESK, OUT, BUILD = sys.argv[1], sys.argv[2], sys.argv[3]
CID = "11111111-2222-3333-4444-555555555555"
GEO = sys.argv[4] if len(sys.argv) > 4 else "1366x768+0+0"
W, H = (int(x) for x in GEO.split("+")[0].split("x"))
sys.path.insert(0, DESK); os.chdir(DESK)
os.makedirs(OUT, exist_ok=True)
import tkinter as tk
import tkinter.messagebox as mb
real_askyesno = mb.askyesno
shown = []
mb.showinfo = mb.showwarning = mb.showerror = lambda *a, **k: shown.append((a[0] if a else "", a[1] if len(a) > 1 else ""))
spec = importlib.util.spec_from_file_location("app", os.path.join(DESK, BUILD))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
import customtkinter as ctk
G = mod.GoldSystemApp
G.schedule_cloud_backup = lambda self: None
G.run_cloud_sync_cycle = lambda self, *a, **k: None
G.check_unclosed_previous_periods = lambda self: None
G.schedule_permission_refresh = lambda self: None
OPENED = []
G._open_file = lambda self, p: OPENED.append(p)
G._print_file = lambda self, p: None
from PIL import ImageGrab
results = []


def ok(c, m):
    results.append(bool(c)); print(("✔ " if c else "✘ ") + m, flush=True)


os.makedirs(os.path.dirname(mod.client_db_path(CID)), exist_ok=True)
app = G(client_id=CID, client_name="مصنع الأمل", initial_can_edit=True)
app.geometry(GEO)


def pump(secs=0.3):
    end = time.time() + secs
    while time.time() < end:
        app.update(); time.sleep(0.02)


def shot(name):
    app.update_idletasks()
    ImageGrab.grab(bbox=(0, 0, W, H)).save(os.path.join(OUT, name))


def fill(e, v):
    e.delete(0, "end"); e.insert(0, v)


def db(sql, *a):
    with sqlite3.connect(app.db_path) as c:
        return c.execute(sql, a).fetchall()


dialogs, plan = [], []


def answer(path, how, tries=0):
    try:
        exists = int(app.tk.call("winfo", "exists", path)) and int(app.tk.call("winfo", "ismapped", path))
    except tk.TclError:
        exists = 0
    if not exists:
        if tries < 100:
            app.after(50, answer, path, how, tries + 1)
        return
    app.update_idletasks()
    focus = str(app.tk.call("focus"))
    if how == "enter":
        app.tk.call("event", "generate", focus, "<Return>")
    else:
        app.tk.call(path + ".no", "invoke")


def spy_askyesno(title, message, **kw):
    how = plan.pop(0) if plan else "enter"
    dialogs.append({"title": title, "message": message})
    parent = kw.get("parent")
    base = str(parent) if parent is not None and str(parent) != "." else ""
    app.after(150, answer, base + ".__tk__messagebox", how)
    return real_askyesno(title, message, **kw)


mb.askyesno = spy_askyesno
mod.messagebox.askyesno = spy_askyesno

import json
def descendants(w):
    out, stack = [], [w]
    while stack:
        x = stack.pop(0); out.append(x); stack.extend(x.winfo_children())
    return out
mod.log_cloud_error = lambda *a, **k: print("LOG", a, flush=True)
def inner(w): return getattr(w, "_entry", w)
def press(w, seq="<Return>"):
    t = inner(w); t.focus_force(); pump(0.08); t.event_generate(seq); pump(0.25)
def new_wins(before):
    return [w for w in app.winfo_children() if w not in before and isinstance(w, ctk.CTkToplevel) and w.winfo_exists()]
pump(2.0)
SUP = "زبون التعديل"
app.categories["الموردين"].append(SUP); app.save_name_to_db(SUP, "الموردين")
app.categories["المركبين"].append("مركب واحد"); app.save_name_to_db("مركب واحد", "المركبين")
def mv(typ, w, name, sn="", row="", **k):
    app.invoice_counter += 1
    r = {"رقم الفاتورة": app.invoice_counter, "التاريخ": app.current_display_month + "-05 10:00:00", "الاسم": name, "النوع": typ,
         "الوزن": w, "البيان": "-", "settled_status": "ACTIVE", "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0,
         "set_number": sn, "row_number": row}
    r.update(k); app.invoices[app.invoice_counter] = r
    assert app.save_invoice_to_db(app.invoice_counter, r) is not False

KN = ("ذهب", "فصوص", "أحجار", "أحجار بعد الخصم", "الماس", "خياس", "خياس البوليش", "خياس المركب")
mv("صرف ذهب", 40, "مركب واحد", "501", "1"); mv("قبض ذهب", 39, "مركب واحد", "501", "1")
app.set_setting(app.POLISH_BEFORE_PREFIX + "501", "40.70")
# 502: طقمٌ مبنيٌّ في القالب: فصوص وأحجار، بوليش 2 قبل 21 بعد 20.6
rec = app.sb_new_record("502"); rec.update(gems=0.5, stones=2.0, stones_pct=30.0); app.sb_save(rec)
mv(app.SB_P2_IN, 21, app.SB_NAME, "502"); mv(app.SB_P2_OUT, 20.6, app.SB_NAME, "502")
app.recalculate_all()
rec = app.sb_load("502"); rec["status"] = app.SB_READY; app.sb_save(rec)
app.navigate_to_screen("المبيعات"); pump(1.0)
def key_of(no): return next(k for k in app.sales_ops_map.values() if k[0] == no)
def rows_of(no):
    k = key_of(no); return {r["set_number"]: r for r in app.sale_rows_for_edit(app.get_sale_invoice_records(k), k[3])}
def pr(no): return {g[0]: app.get_invoice_group_data(*g) for g in app.sale_invoice_groups(key_of(no))}
def ops(no): 
    tr = app.sales_ops_tree; return next({c: tr.set(i, c) for c in tr["columns"]} for i in tr.get_children() if tr.set(i, "رقم الفاتورة") == no)
def nums(r): return tuple(round(float(r.get(k) or 0), 2) for k in KN)
def add(sn, **kw):
    fill(app.sale_set_number, sn); app.autofill_assembler_khayas()
    for a, v in kw.items(): fill(getattr(app, "sale_" + a), v)
    app._auto_compute_stones_discount(); app.stage_sale_row(); pump(0.05)
def issue(no, kind, rows):
    app.request_sale_kind(kind); pump(0.1); app.sale_name.set(SUP); fill(app.sale_invoice_num, no)
    for sn, kw in rows: add(sn, **kw)
    plan[:] = ["enter", "no"]; app.commit_sale_invoice(); pump(0.4)
    app.switch_sales_subtab("العمليات"); app.switch_sales_ops_kind(kind); pump(0.2)
ALL = ["رقم الصف", "رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "الماس", "الأحجار بعد الخصم", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"]
class Ed:
    def __init__(s, no):
        before = set(app.winfo_children()); app.open_sale_invoice_editor(key_of(no)); pump(0.6)
        s.win = new_wins(before)[-1]; ds = descendants(s.win)
        lab = next(w for w in ds if isinstance(w, ctk.CTkLabel) and w.cget("text") == "رقم التشغيل")
        kids = lab.master.winfo_children(); s.e = {}
        for i, w in enumerate(kids):
            if isinstance(w, ctk.CTkLabel) and w.cget("text") in ALL: s.e[w.cget("text")] = kids[i + 1]
        s.tree = next(t for t in ds if isinstance(t, mod.ttk.Treeview))
    def btn(s, x): return next(b for b in descendants(s.win) if isinstance(b, ctk.CTkButton) and x in b.cget("text"))
    def load(s, sn):
        it = next(i for i in s.tree.get_children() if s.tree.set(i, "رقم التشغيل") == sn)
        s.tree.selection_set(it); s.btn("تحميل السطر").invoke(); pump(0.15)
    def put(s, **kw):
        for k, v in kw.items(): fill(s.e[k.replace("_", " ")], v)
        s.e["الأحجار"]._entry.event_generate("<KeyRelease>"); pump(0.05)
    def vals(s): return {k: e.get() for k, e in s.e.items()}
    def shown(s): return [k for k in ALL if s.e[k].winfo_ismapped()]
    def focus(s):
        f = str(app.tk.call("focus"))
        return next((k for k, e in s.e.items() if f == str(e) or f.startswith(str(e) + ".")), f)
    def save(s):
        plan[:] = ["enter"]; n = len(shown); s.btn("حفظ تعديلات").invoke(); pump(0.4)
        return shown[n:][-1] if shown[n:] else None
    def enter(s):
        app.nametowidget(str(app.tk.call("focus"))).event_generate("<Return>"); pump(0.06); return s.focus()

issue("G-1", "ذهب", [("501", dict(gold="38", gems="1", stones="3", khayas="0.4")), ("502", {}), ("503", dict(gold="10", gems="0.2", stones="1", khayas="0.1", khayas_polish="0.2", khayas_assembler="0.08"))])
R = rows_of("G-1")
ok(nums(R["502"]) == (18.1, .5, 2, .6, 0, .4, 0, 0), f"502 من قالبه: {nums(R['502'])}")
ok(ops("G-1")["خياس بوليش 2"] == "0.90" and ops("G-1")["خياس البوليش"] == "0.90" and ops("G-1")["خياس المركب"] == "0.39", f"المبيعات الصادرة: الخياسات كلها {ops('G-1')}")
# ═══ ١) كل عمود في 501 ═══
e = Ed("G-1"); e.load("501")
ok(e.vals()["خياس بوليش 2"] == "0.4" and e.vals()["خياس البوليش"] == "0.7", "الخانات كما سُجّلت")
e.put(الذهب="37", الفصوص="1.5", الأحجار="4", خياس_بوليش_2="0.9", خياس_البوليش="0.55", خياس_المركب="0.33", البيان="بيان معدل")
shot("s1.png"); m = e.save()
ok(m and m[0] == "تم", f"رسالة الحفظ: {m}")
want501 = (37, 1.5, 4, 1.2, 0, .9, .55, .33)
R = rows_of("G-1"); ok(nums(R["501"]) == want501 and R["501"]["البيان"] == "بيان معدل", f"كل عمود اعتُمد: {nums(R['501'])}")
d = pr("G-1")["501"]; ok((d["gold"], d["gems"], d["stones"], d["stones_discount"], d["khayas"], d["khayas_polish"], d["khayas_assembler"]) == (37, 1.5, 4, "1.20", .9, .55, .33), "وبيانات الطباعة")
sel = app.sales_ops_tree.selection(); ok(sel and app.sales_ops_tree.set(sel[0], "رقم الفاتورة") == "G-1" and ops("G-1")["خياس البوليش"] == "0.75", f"والجدول: {ops('G-1')}")
sec = app.set_voucher_sections(d); ok(sec["polish"][2] == .55 and sec["net"] == 37 and sec["polish2"] == (43.4, 42.5, .9) and sec["bound"] == 39.7, f"والسند: {sec['polish']} {sec['polish2']} {sec['net']} {sec['bound']}")
# ═══ ٢) فتحٌ ثانٍ: لا يرجع القديم ═══
e = Ed("G-1"); e.load("501"); v = e.vals()
ok((v["خياس البوليش"], v["خياس المركب"], v["خياس بوليش 2"]) == ("0.55", "0.33", "0.9"), f"عند الفتح مرة ثانية يبقى التعديل: {v}")
shot("s2.png")
e.load("503"); e.put(الذهب="10.5"); m = e.save()
R = rows_of("G-1"); ok(nums(R["501"]) == want501 and nums(R["503"])[0] == 10.5, f"وتعديل سطرٍ آخر لا يعيد القديم: {nums(R['501'])}")
# ═══ ٣) خياس بوليش 2 من القالب + الذهب ═══
tre0 = app.current_treasury_balance
e = Ed("G-1"); e.load("502"); ok(e.vals()["خياس بوليش 2"] == "0.4", "خياس بوليش 2 من القالب ظاهر في خانته")
e.put(خياس_بوليش_2="0.75"); m = e.save(); print("   ", dialogs[-1]["message"][:420].replace("\n", " | "))
R = rows_of("G-1"); mvs = app.sb_moves_index()["502"]
ok(nums(R["502"])[5] == .75 and pr("G-1")["502"]["khayas"] == .75 and app.sb_polish2_khayas("502") == .75, "اعتُمد في الفاتورة والطباعة والقالب")
ok([i["الوزن"] for i in mvs["p2_before"] + mvs["p2_after"]] == [21.35, 20.6], f"قبل {mvs['p2_before'][0]['الوزن']} بعد {mvs['p2_after'][0]['الوزن']}")
ok(abs((app.current_treasury_balance - tre0) + .35) < .006, f"والخزينة: {tre0} ← {app.current_treasury_balance}")
ok(round(app.get_invoice_group_data(*app.sale_invoice_groups(key_of("G-1"))[1])["net"], 2) == round(.5 + .6 - .75, 2), "وصافي الطقم")
e = Ed("G-1"); e.load("502"); e.put(الذهب="19.5", الفصوص="0.7"); e.save()
v = app.sb_values("502"); ok(v["net"] == 19.5 and v["gems"] == .7 and v["p2_after"] == 22.2 and v["p2_khayas"] == .75, f"وصافي القالب = الذهب المبيع: {v['net']} {v['p2_after']} {v['p2_before']}")
# ═══ ٤) إضافة سطر: ذهب ثم ماس ═══
e = Ed("G-1"); ok(e.focus() == "رقم التشغيل", f"التركيز على رقم التشغيل: {e.focus()}")
ok(e.shown() == ["رقم الصف", "رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "الأحجار بعد الخصم", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"], f"ذهب: {e.shown()}")
seq = [e.focus()]
fill(e.e["رقم التشغيل"], "601")
for val in ("12", "0.3", "1", None, None, None, None):
    seq.append(e.enter())
    if val and seq[-1] in e.e: fill(e.e[seq[-1]], val)
ok(seq == ["رقم التشغيل", "الذهب", "الفصوص", "الأحجار", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"], f"Enter: {seq}")
e.enter(); ok(e.focus() == "رقم التشغيل" and any(e.tree.set(i, "رقم التشغيل") == "601" for i in e.tree.get_children()), "Enter في البيان يضيف السطر ويعود لرقم التشغيل")
e.win.row_kind_buttons["الماس"].invoke(); pump(0.2)
ok(e.shown() == ["رقم الصف", "رقم التشغيل", "الذهب", "الأحجار", "الماس", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"], f"ماس بلا فصوص: {e.shown()}")
shot("s3.png")
seq = [e.focus()]; fill(e.e["رقم التشغيل"], "602")
for val in ("8", "2", "0.6", None, None, None, None):
    seq.append(e.enter())
    if val and seq[-1] in e.e: fill(e.e[seq[-1]], val)
ok(seq == ["رقم التشغيل", "الذهب", "الأحجار", "الماس", "خياس بوليش 2", "خياس البوليش", "خياس المركب", "البيان"], f"Enter الماس: {seq}")
e.enter(); shot("s4.png")
ok([e.tree.set(i, "النوع") for i in e.tree.get_children()][:5] == ["ذهب"] * 4 + ["الماس"], "عمود النوع")
m = e.save(); R = rows_of("G-1")
ok(nums(R["601"]) == (12, .3, 1, .3, 0, 0, 0, 0) and nums(R["602"]) == (8, 0, 2, 2, .6, 0, 0, 0) and R["602"]["_kind"] == "الماس", f"السطران: {nums(R['601'])} {nums(R['602'])} {m}")
ok(len(app.sales_ops_map) == 1 and ops("G-1")["عدد الأسطر"] == "5", "والفاتورة واحدة بخمسة أسطر")
# ═══ ٥) تصحيح رقم تشغيل، والتراجع ═══
snap = lambda: (sorted(tuple(x) for x in db("SELECT set_number, op_type, weight, before_w, trees_count, period, row_number, note FROM invoices")), dict(db("SELECT key, value FROM settings WHERE key LIKE 'set_build:%'")))
s0 = snap(); e = Ed("G-1"); e.load("503"); e.put(رقم_التشغيل="510", الفصوص="0"); 
e.e["رقم التشغيل"]._entry.event_generate("<FocusOut>"); pump(0.1); m = e.save()
print("   ", dialogs[-1]["message"][:260].replace("\n", " | "))
ok(app.sb_load("503") is None and app.sb_load("510") and app.sb_load("510")["gems"] is None and "503" not in rows_of("G-1"), "الرقم القديم لا يبقى قالبه")
_a = mod.messagebox.askyesno; mod.messagebox.askyesno = lambda *a, **k: True; app.undo_last_action(); mod.messagebox.askyesno = _a; pump(0.4)
s1 = snap()
ok(s0[0] == s1[0], "التراجع أعاد الحركات"); ok({k: json.loads(v).get("gems") for k, v in s0[1].items()} == {k: json.loads(v).get("gems") for k, v in s1[1].items()}, "وأعاد القوالب")


closing = []
mod.messagebox.askyesnocancel = lambda title, msg, **k: (closing.append(title), answers.pop(0))[1]
answers = []
# ═══ أ) إصدار الماس: لا خانة للفصوص، وEnter ═══
app.switch_sales_subtab("المبيعات"); app.request_sale_kind("الماس"); pump(0.2)
cells = [(k, e) for k, _l, e in app._sale_field_cells]
ok([k for k, e in cells if e.winfo_ismapped()] == ["set_number", "ذهب", "أحجار", "الماس", "خياس", "خياس البوليش", "خياس المركب", "البيان"], f"إصدار الماس بلا فصوص: {[k for k, e in cells if e.winfo_ismapped()]}")
ok(not any("فصوص" in app.pending_sales_tree.heading(c, "text") for c in app.pending_sales_tree["displaycolumns"]), "ولا عمود للفصوص في جدول السطور")
def f_issue():
    f = str(app.tk.call("focus")); return next((k for k, e in cells if f == str(e) or f.startswith(str(e) + ".")), f)
app.sale_name.set(SUP); fill(app.sale_invoice_num, "D-1")
def walk(vals):
    app.sale_set_number.focus_force(); pump(0.1); seq = [f_issue()]
    for v in vals:
        w = dict(cells).get(seq[-1]); 
        if v: fill(w, v); w._entry.event_generate("<KeyRelease>")
        app.nametowidget(str(app.tk.call("focus"))).event_generate("<Return>"); pump(0.08); seq.append(f_issue())
    return seq
sq = walk(["701", "9", "1.5", "0.4", None, None, None, None])
ok(sq == ["set_number", "ذهب", "أحجار", "الماس", "خياس", "خياس البوليش", "خياس المركب", "البيان", "set_number"], f"Enter في الماس: {sq}")
ok(len(app.pending_sale_rows) == 1 and nums(app.pending_sale_rows[0]) == (9, 0, 1.5, 1.5, .4, 0, 0, 0), f"{app.pending_sale_rows}")
shot("d1.png")
plan[:] = ["enter", "no"]; app.commit_sale_invoice(); pump(0.4)
app.request_sale_kind("ذهب"); pump(0.2); sq = walk(["702", "9", "1", "2", None, None, None, None])
ok(sq == ["set_number", "ذهب", "فصوص", "أحجار", "خياس", "خياس البوليش", "خياس المركب", "البيان", "set_number"], f"Enter في الذهب: {sq}")
n = len(shown); app.request_sale_kind("الماس"); pump(0.1)
ok(app.current_sale_kind() == "ذهب" and "الفصوص" in shown[-1][1], "لا يتحوّل للماس وفي سطوره فصوص (برسالة)")
app.pending_sale_rows = []; app.refresh_pending_sales_table()
app.switch_sales_subtab("العمليات"); app.switch_sales_ops_kind("الماس"); pump(0.2)
heads = [app.sales_ops_tree.heading(c, "text") for c in app.sales_ops_tree["displaycolumns"]]
ok(not any("فصوص" in h for h in heads), f"المبيعات الصادرة/الماس بلا فصوص: {heads}")
# ═══ ب) سطر ذهبٍ بخصم في فاتورة ماس يبقى بخصمه بعد فتحٍ ثانٍ وحفظ ═══
e = Ed("D-1"); ok("الفصوص" not in e.shown() and "الماس" in e.shown(), f"نافذة فاتورة الماس: {e.shown()}")
e.win.row_kind_buttons["ذهب"].invoke(); pump(0.15)
ok("الفصوص" in e.shown() and "الماس" not in e.shown(), "سطر ذهب في فاتورة ماس بخانات الذهب")
e.put(رقم_التشغيل="703", الذهب="5", الفصوص="0.3", الأحجار="2"); e.save()
e = Ed("D-1"); e.load("701"); e.put(الماس="0.7"); m = e.save(); R = rows_of("D-1")
ok(nums(R["703"]) == (5, .3, 2, .6, 0, 0, 0, 0) and nums(R["701"]) == (9, 0, 1.5, 1.5, .7, 0, 0, 0), f"{nums(R['703'])} {nums(R['701'])}")
cols = app.sales_summary_columns("الماس", app.sales_summary_rows(list(pr("D-1").values()))[0])[0]
ok("الفصوص" in cols and "الأحجار بعد الخصم" in cols and "الفصوص" not in app.sales_summary_columns("الماس")[0], "طباعة الماس بلا فصوص إلا وفيها فصوص")
# ═══ ج) الإغلاق بلا حفظ ═══
e = Ed("D-1"); e.load("701"); e.put(الذهب="9.9"); answers[:] = [None]; e.win.event_generate("<Escape>"); pump(0.2)
ok(closing and e.win.winfo_exists(), "إغلاق وفيها تعديل: يُسأل، و«إلغاء» يعود للتعديل")
answers[:] = [True]; plan[:] = ["enter"]; e.win.event_generate("<Escape>"); pump(0.5)
ok(not e.win.winfo_exists() and nums(rows_of("D-1")["701"])[0] == 9.9, "و«نعم» يحفظ")
e = Ed("D-1"); k = len(closing); e.win.event_generate("<Escape>"); pump(0.2); ok(not e.win.winfo_exists() and len(closing) == k, "وبلا تعديل: يُغلق مباشرة")
# ═══ د) فاتورة ماسٍ أقدم فيها فصوص وخياس مركب سالب ═══
g = app.post_sale_rows([dict(set_number="710", row_number="1", ذهب=7.0, فصوص=0.8, أحجار=1.0, الماس=0.2, **{"أحجار بعد الخصم": 1.0, "خياس المركب": -0.05})], SUP, app.current_display_month + "-07 09:00:00", "D-0", kind="الماس")
app.recalculate_all(); app.refresh_sales_ops_table()
e = Ed("D-0"); e.load("710"); ok("الفصوص" in e.shown() and e.vals()["الفصوص"] == "0.8", "فاتورة ماسٍ أقدم: فصوصها ظاهرة")
e.put(الذهب="7.5"); m = e.save(); ok(nums(rows_of("D-0")["710"]) == (7.5, .8, 1, 1, .2, 0, 0, -.05), f"وتبقى، والمركب السالب يُحفظ: {nums(rows_of('D-0')['710'])} {m}")
# ═══ هـ) بوليش 2 في فترة مقفلة: يُرفض ولا يتغيّر شيء ═══
issue("G-2", "ذهب", [("502", {})])
for f in ("p2_before", "p2_after"):
    for i in app.sb_moves_index()["502"][f]: i["period"] = "2026-01"; app.save_invoice_to_db(i["رقم الفاتورة"], i)
app.set_period_locked("2026-01", True); s0 = db("SELECT * FROM invoices ORDER BY 1")
e = Ed("G-2"); e.load("502"); e.put(خياس_بوليش_2="0.9"); m = e.save()
ok(m and "مقفلة" in m[1] and db("SELECT * FROM invoices ORDER BY 1") == s0 and e.win.winfo_exists(), f"فترة مقفلة: {m}")
e.load("502") if False else None
answers[:] = [False]; e.win.event_generate("<Escape>"); pump(0.2); app.set_period_locked("2026-01", False)
# ═══ و) المكافأة: فاتورةٌ عُدّلت = فاتورةٌ أُصدرت بالقيم الجديدة ═══
def state():
    m = app.current_display_month; app.recalculate_all(); pump(0.3); T = app.treasury_kind_breakdown(m)
    return {"rows": sorted(tuple(x) for x in db("SELECT set_number, op_type, weight, before_w, trees_count, settled_status, period, row_number, name, note, sale_kind, manual_no FROM invoices WHERE manual_no='E-1'")),
            "tre": round(app.current_treasury_balance, 2), "gems": app.get_material_balance("فصوص وأحجار"), "dia": app.get_material_balance("الماس"),
            "kinds": {k: (d["in"], d["out"], d["balance"]) for k, d in T.items()}, "net": sorted(app.get_sets_net_rows(m)), "kh": app.get_set_khayas_breakdown(m),
            "ops": [{k: v for k, v in g.items() if k not in ("ids", "first_id", "date", "key", "types", "p2_own")} for g in app.get_sale_invoice_groups(m) if g["manual_no"] == "E-1"],
            "sb": {s: {k: v for k, v in app.sb_values(s).items() if k not in ("sale",)} for s in ("801", "802", "803", "804") if app.sb_load(s)},
            "sup": round(app.statement_balance(SUP), 2), "track": {s: app.set_track_sale_status(app.set_tracking_values(s), app.sale_polish_by_set().get(s)) for s in ("801", "802", "803")},
            "box": app.statement_balance("المبيعات"), "tick": [{k: v for k, v in x.items() if k != "date"} for x in app.sale_ticket_data(app.sale_invoice_groups(key_of("E-1")))],
            "vou": [{k: v for k, v in app.set_voucher_sections(d).items()} for d in pr("E-1").values()], "sold": sorted(x for x in ("801", "802", "803", "804") if app.sb_is_sold(x))}
issue("E-1", "ذهب", [("801", dict(gold="20", gems="1", stones="2", khayas="0.3", khayas_polish="0.2", khayas_assembler="0.1")), ("802", dict(gold="11", khayas="0.2")), ("803", dict(gold="3", gems="0.4"))])
e = Ed("E-1"); e.load("801"); e.put(الذهب="21", الفصوص="0", الأحجار="3", خياس_بوليش_2="0.5", خياس_البوليش="0.25", خياس_المركب="0", البيان="ب"); e.load("802"); e.put(رقم_التشغيل="804", الذهب="12")
e.tree.selection_set(next(i for i in e.tree.get_children() if e.tree.set(i, "رقم التشغيل") == "803")); plan[:] = ["enter"]
_a = mod.messagebox.askyesno; mod.messagebox.askyesno = lambda *a, **k: True; e.btn("حذف السطر").invoke(); mod.messagebox.askyesno = _a; pump(0.1)
e.win.row_kind_buttons["الماس"].invoke(); pump(0.1); e.put(رقم_التشغيل="805", الذهب="4", الأحجار="1", الماس="0.3"); m = e.save()
A = state()
_a = mod.messagebox.askyesno; mod.messagebox.askyesno = lambda *a, **k: True
app.sales_ops_tree.selection_set(next(i for i, k in app.sales_ops_map.items() if k[0] == "E-1")); app.delete_selected_sale_invoice(); mod.messagebox.askyesno = _a; pump(0.3)
import sqlite3 as sq3
with sq3.connect(app.db_path) as c: c.execute("DELETE FROM settings WHERE key IN ('set_build:801','set_build:802','set_build:803','set_build:804','set_build:805')"); c.commit()
app._sb_all_cache = None
app.post_sale_rows([dict(set_number="801", row_number="1", ذهب=21, فصوص=0, أحجار=3, الماس=0, خياس=.5, البيان="ب", **{"أحجار بعد الخصم": .9, "خياس البوليش": .25}), dict(set_number="804", row_number="2", ذهب=12, خياس=.2), dict(set_number="805", row_number="3", ذهب=4, أحجار=1, الماس=.3, **{"أحجار بعد الخصم": 1, "_kind": "الماس"})], SUP, app.current_display_month + "-24 10:00:00", "E-1", kind="ذهب")
app.recalculate_all(); app.refresh_sales_ops_table(); B = state()
for k in A: ok(A[k] == B[k], f"المعدّلة = الجديدة: {k}" + ("" if A[k] == B[k] else f"\n      {A[k]}\n      {B[k]}"))
I = app.run_integrity_checks()[0]; ok(all(not v[1] for v in I.values()), f"فحص سلامة النظام بعد كل التعديلات: { {k: v[1] for k, v in I.items() if v[1]} }")
# ═══ ز) الرابط ═══
inv = app.sb_sale_index  # noqa
app.switch_sales_ops_kind("الماس"); pump(0.1); k = key_of("D-0"); recs = app.get_sale_invoice_records(k); page = app.live_view_sedit(None, {"id": str(recs[0]["رقم الفاتورة"]), "k": "x"})
html = page["blocks"][0][1]; import re as _re
form = dict(_re.findall(r'name="([^"]+)"[^>]*? value="([^"]*)"', html)); print("cols", form.get("cols"))
ok("فصوص" in form["cols"].split(","), "الرابط يعرض فصوص الفاتورة الأقدم")
P = {x: v for x, v in form.items() if _re.fullmatch(r"r\d+_\d+", x)}; j = form["cols"].split(",").index("ذهب"); P[f"r0_{j}"] = "7.9"
res = app.live_do_sale_edit(dict(P, mid=form["mid"], cols=form["cols"], name=SUP, invoice="D-0", date=str(k[1])[:10], note=""))
app.refresh_sales_ops_table(); ok(res["ok"] and nums(rows_of("D-0")["710"]) == (7.9, .8, 1, 1, .2, 0, 0, -.05), f"والحفظ من الرابط يُبقي كل عمود: {res} {nums(rows_of('D-0')['710'])}")
app.switch_sales_ops_kind("ذهب"); pump(0.1); recs = app.get_sale_invoice_records(key_of("G-2")); html = app.live_view_sedit(None, {"id": str(recs[0]["رقم الفاتورة"]), "k": "x"})["blocks"][0][1]
form = dict(_re.findall(r'name="([^"]+)"[^>]*? value="([^"]*)"', html)); P = {x: v for x, v in form.items() if _re.fullmatch(r"r\d+_\d+", x)}; cs = form["cols"].split(",")
ok(float(P[f"r0_{cs.index('خياس')}"]) == app.sb_polish2_khayas("502"), "خياس بوليش 2 من القالب ظاهر في الرابط"); P[f"r0_{cs.index('خياس')}"] = "0.6"
res = app.live_do_sale_edit(dict(P, mid=form["mid"], cols=form["cols"], name=SUP, invoice="G-2", date=str(key_of("G-2")[1])[:10], note=""))
ok(res["ok"] and app.sb_polish2_khayas("502") == .6, f"ويُعتمد منه: {res['lines'][:2]} {app.sb_polish2_khayas('502')}")


print("RESULT", sum(results), "/", len(results))
sys.exit(0 if all(results) else 1)
