# -*- coding: utf-8 -*-
"""(2.15) جهازان وفلاشة، بالبرنامج الحقيقي وشاشاته: أ يعمل وينسخ ← ب (جهازٌ جديد) يستعيد من شاشة الدخول ويعمل ← أ يرجع فيُعرض عليه
عمل ب ويستعيده — وتتطابق البيانات والأرصدة والمسودات. ثم الشريط السفلي بلا تداخل.
التشغيل: xvfb-run python3.12 e2e/usb_roundtrip_e2e.py <مجلد desktop_sync> <مجلد الصور> <البناء> <العرض>x<الارتفاع>"""
import importlib.util, json, os, sqlite3, subprocess, sys, time

DESK, OUT, BUILD, GEO = sys.argv[1:5]
CID = "11111111-2222-3333-4444-555555555555"
if len(sys.argv) == 5:                         # المشغّل: كل جهازٍ عمليةٌ ببيئته
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, f"work_{GEO}_{os.getpid()}")
    fails = 0
    for phase, dev in (("A1", "FACTORY-PC"), ("B1", "HOME-LAPTOP"), ("A2", "FACTORY-PC"), ("A3", "FACTORY-PC")):
        env = dict(os.environ, HOME=os.path.join(base, dev), COMPUTERNAME=dev)
        os.makedirs(env["HOME"], exist_ok=True)
        os.makedirs(os.path.join(base, "USB"), exist_ok=True)
        os.makedirs(os.path.join(base, "DISK"), exist_ok=True)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), DESK, OUT, BUILD, GEO, phase, base], env=env, timeout=170)
        fails += r.returncode != 0
    print("✅ الذهاب والإياب سليم" if not fails else f"✘ {fails} مرحلة فشلت")
    raise SystemExit(1 if fails else 0)

PHASE, BASE = sys.argv[5], sys.argv[6]
USB, DISK, STATE = os.path.join(BASE, "USB"), os.path.join(BASE, "DISK"), os.path.join(BASE, "state.json")
W, H = (int(x) for x in GEO.split("x"))
sys.path.insert(0, DESK)
os.chdir(DESK)
import tkinter as tk
import customtkinter as ctk
from PIL import ImageGrab
spec = importlib.util.spec_from_file_location("app", os.path.join(DESK, BUILD))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for n in dir(mod):
    if n.startswith("cloud_") and callable(getattr(mod, n)):
        setattr(mod, n, lambda *a, **k: None)
mod._read_machine_guid = lambda: "guid-" + os.environ["COMPUTERNAME"]
mod.usb_drive_roots = lambda: [d for d in (USB, DISK) if os.path.isdir(d)]
mod.GoldPriceWatcher = lambda **k: type("W", (), {"start": lambda s: None, "stop": lambda s: None, "refresh_now": lambda s: None,
                                                  "display_text": lambda s: PRICE[0]})()
G = mod.GoldSystemApp
G.schedule_cloud_backup = G.schedule_permission_refresh = G.check_unclosed_previous_periods = lambda self: None
G.run_cloud_sync_cycle = lambda self, *a, **k: None
G.live_auto_tick = lambda self: None
RELAUNCH, INFO, ASK, answers = [], [], [], []
PRICE = ["🥇 سعر الذهب: غير متاح — تحقق من الاتصال بالإنترنت"]
G._relaunch = lambda self: RELAUNCH.append(1)
mod.messagebox.showinfo = lambda t="", m="", **k: INFO.append((t, m))
mod.messagebox.showwarning = mod.messagebox.showerror = lambda t="", m="", **k: INFO.append(("!" + t, m))


def ask(title, message, **k):
    ASK.append((title, message, k.get("default")))
    return answers.pop(0) if answers else True


mod.messagebox.askyesno = ask
bad = []


def ok(c, m):
    print(("✔ " if c else "✘ ") + f"[{PHASE}] {m}", flush=True)
    if not c:
        bad.append(m)


def pump(win, secs=0.3, until=None):
    end = time.time() + secs
    while time.time() < end:
        win.update()
        time.sleep(0.01)
        if until and until():
            return True
    return bool(until and until())


def shot(win, name):
    win.update_idletasks()
    ImageGrab.grab(bbox=(0, 0, W, H)).save(os.path.join(OUT, f"{PHASE}_{name}_{W}.png"))


def walk(w):
    for c in w.winfo_children():
        yield c
        yield from walk(c)


def button(win, text):
    return next(w for w in walk(win) if isinstance(w, ctk.CTkButton) and text in str(w.cget("text")))


def add(app, name, typ, w, row, sn=""):
    app.invoice_counter += 1
    i, p = app.invoice_counter, app.current_display_month
    rec = {"رقم الفاتورة": i, "التاريخ": f"{p}-03 09:00:{int(row):02d}", "الاسم": name, "النوع": typ, "الوزن": w, "البيان": "",
           "settled_status": "ACTIVE", "trees_count": 0.0, "قبل": 0.0, "بعد": 0.0, "set_number": sn, "row_number": str(row), "period": p}
    app.invoices[i] = rec
    app.save_invoice_to_db(i, rec)
    return i


def facts(app):
    app.recalculate_all()
    app.update()
    with sqlite3.connect(app.db_path) as c:
        inv = c.execute("SELECT invoice_id,name,op_type,weight,row_number,period FROM invoices ORDER BY 1").fetchall()
        names = c.execute("SELECT name,category FROM names ORDER BY 1").fetchall()
        binned = c.execute("SELECT COUNT(*) FROM deleted_invoices").fetchone()[0]
        notes = c.execute("SELECT key,value FROM settings WHERE key IN ('brand_identity','stage_order') ORDER BY 1").fetchall()
    return json.loads(json.dumps([inv, names, binned, notes, app.lbl_live_treasury.cget("text"), app.lbl_total_gold.cget("text"),
                                  app.load_drafts()], ensure_ascii=False))


def save_state(**k):
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    st.update(k)
    json.dump(st, open(STATE, "w"), ensure_ascii=False)


def state(k):
    return json.load(open(STATE))[k]


def bar_ok(app, why):
    """كل خانات الشريط السفلي ظاهرة كاملة، بلا تداخل ولا قصّ"""
    pump(app, 0.8)
    boxes = []
    for b in app._bar_blocks:
        if getattr(b, "_flow_hidden", False):
            continue
        boxes.append((b.winfo_rootx(), b.winfo_rooty(), b.winfo_width(), b.winfo_height(), b.winfo_reqwidth()))
    cut = [x for x in boxes if x[2] < x[4] - 1 or x[0] < 0 or x[0] + x[2] > W + 1 or x[1] + x[3] > H + 1]
    hit = [(a, b) for i, a in enumerate(boxes) for b in boxes[i + 1:]
           if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]]
    said = " ".join(str(b.cget("text")) for b in app._bar_blocks[1:])
    ok("رابط" not in said and "الميزان" not in said, f"لا خانة للرابط ولا للميزان أسفل الشاشة:{said}")
    ok(len(boxes) >= 4 and not cut and not hit, f"الشريط السفلي ({why}): {len(boxes)} خانات كاملة بلا تداخل {cut or hit or ''}")


def finish():
    os._exit(1 if bad else 0)


def open_app():
    app = G(client_id=CID, client_name="مصنع الأمل", initial_can_edit=True)
    app.geometry(f"{W}x{H}+0+0")
    pump(app, 2.5)
    return app


if PHASE == "A1":
    app = open_app()
    for cat, nm in (("المصنعين", "أحمد الصائغ"), ("المركبين", "سالم المركب")):
        app.categories[cat].append(nm)
        app.save_name_to_db(nm, cat)
    for n in range(1, 6):
        add(app, "أحمد الصائغ", "صرف", 10.5 * n, n, f"90{n}")
    add(app, "سالم المركب", "صرف", 33, 1, "901")
    app.write_drafts({"journal": {"je_note": "لم يُرحَّل بعد"}})
    win = app.open_usb_backup_window()
    pump(app, 1.2)
    ok("USB" in " ".join(str(w.cget("text")) for w in walk(win) if isinstance(w, ctk.CTkLabel)), "الفلاشة الموصولة تظهر وحدها للإضافة")
    win._add(USB)
    pump(app, 6, lambda: "✅" in win._note.cget("text"))
    win._add(DISK)
    pump(app, 6, lambda: "مكانين" in win._note.cget("text"))
    ok("مكانين" in win._note.cget("text"), f"النسخ إلى مكانين معاً: {win._note.cget('text')}")
    shot(app, "copy")
    win.destroy()
    pump(app, 0.4)
    ok("منسوخ 2/2 ✔" in app.lbl_usb.cget("text"), f"المؤشر: {app.lbl_usb.cget('text')}")
    for d in (USB, DISK):
        ok(any(n.endswith(".db") for n in os.listdir(os.path.join(d, "Factory-Backups"))), f"نسخةٌ في {os.path.basename(d)}")
    import datetime
    app._access_until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=44)
    app.update_access_ui()
    bar_ok(app, "كل الخانات")
    PRICE[0] = ("🥇 الأونصة: 4,132.55 $   |   عيار 24: 498.12   |   عيار 22: 456.61   |   عيار 21: 435.86   |   عيار 18: 373.59   |   "
                "⏱ 10:22:31")
    app._on_gold_price({"ounce": 4132.55})
    bar_ok(app, "وصل السعر")
    keep, PRICE[0] = PRICE[0], PRICE[0] + "   (آخر سعر معروف — تعذّر التحديث)"
    app._on_gold_price({"ounce": 4132.55})
    bar_ok(app, "أطول نص للسعر")
    PRICE[0] = keep
    app._on_gold_price({"ounce": 4132.55})
    pump(app, 0.5)
    shot(app, "bar")
    save_state(a1=facts(app))
    app.on_app_closing()
    finish()

if PHASE == "B1":
    info = {"client_id": CID, "business_name": "مصنع الأمل", "can_edit": True, "status": "ok", "via": "v2"}
    mod.cloud_client_login = lambda u, p: info if p == "صح" else None
    ran = {}

    def scripted(app):
        """مكان mainloop: النظام فُتح بعد الدخول"""
        app.geometry(f"{W}x{H}+0+0")
        pump(app, 5)
        got = facts(app)
        ok(got == state("a1"), "بعد الدخول: كل بيانات أ وأرصدته ومسوداته هنا" if got == state("a1") else f"اختلف:\n{got}\n{state('a1')}")
        ok(any("استُعيدت البيانات" in m for _t, m in INFO), "رسالة نجاح الاستعادة")
        shot(app, "opened")
        ok(len(mod.usb_load_targets()) == 1, "الفلاشة صارت مكان النسخ لهذا الجهاز وحدها")
        # عملٌ على الجهاز الجديد: إضافة، وتعديل، وحذف، واسمٌ جديد، ومسودةٌ رُحّلت
        app.categories["المصنعين"].append("خالد")
        app.save_name_to_db("خالد", "المصنعين")
        add(app, "خالد", "صرف", 71.25, 1, "950")
        rec = next(i for i in app.invoices.values() if i["row_number"] == "2" and i["الاسم"] == "أحمد الصائغ")
        rec["الوزن"] = 99.99
        app.save_invoice_to_db(rec["رقم الفاتورة"], rec)
        gone = next(k for k, i in app.invoices.items() if i["row_number"] == "3" and i["الاسم"] == "أحمد الصائغ")
        app.delete_invoice_from_db(gone, reason="تجربة")
        app.write_drafts({})
        pump(app, 1)
        save_state(b1=facts(app))
        app.on_app_closing()                    # الإغلاق ينسخ آخر عملٍ إلى الفلاشة
        ran["ok"] = 1

    G.mainloop = scripted
    login = mod.LoginWindow()
    pump(login, 0.6)
    login._skip_splash()
    pump(login, 2.2)
    box = login.cv.bbox(login._restore_items[0])
    foot = max(login.cv.bbox(i)[3] for i in login.cv.find_all() if login.cv.type(i) == "text" and "الإصدار" in login.cv.itemcget(i, "text"))
    ok(login.cv.itemcget(login._restore_items[0], "state") == "normal" and box[1] > 0 and foot <= H,
       "زر الاستعادة ظاهرٌ كاملاً في شاشة الدخول")
    shot(login, "login")
    login.cv.event_generate("<Motion>", x=(box[0] + box[2]) // 2, y=(box[1] + box[3]) // 2)
    login.cv.event_generate("<Button-1>", x=(box[0] + box[2]) // 2, y=(box[1] + box[3]) // 2)
    pump(login, 0.4)
    win = next(w for w in login.winfo_children() if isinstance(w, mod.RestoreWindow))
    pump(login, 5, lambda: win.selected)
    ok(win.selected and len(win.cards) == 1, "النسخة تظهر وحدها ومحدّدة")
    pump(login, 0.5)
    shot(login, "restore")
    win.btn_go.invoke()
    pump(login, 8, lambda: getattr(login, "_pending_restore", None))
    ok("النسخة سليمة وجاهزة" in login.lbl_status.cget("text"), f"شاشة الدخول: {login.lbl_status.cget('text')}")
    pump(login, 0.3)
    shot(login, "ready")
    login.ent_user.insert(0, "amal")
    login.ent_pass.insert(0, "خطأ")
    login.try_login()
    ok(not os.path.exists(mod.client_db_path(CID)) and login._pending_restore, "كلمة مرور خاطئة: لا يُستعاد شيء، والنسخة تنتظر")
    login.ent_pass.delete(0, "end")
    login.ent_pass.insert(0, "صح")
    login.try_login()
    ok(ran.get("ok"), "فُتح النظام")
    finish()

if PHASE == "A2":
    before = facts(open_app_ := open_app())
    app = open_app_
    ok(before == state("a1"), "أ قبل الاستعادة: كما تركناه")
    pump(app, 12, lambda: ASK)
    ok(ASK and "HOME-LAPTOP" in ASK[0][1] and "أكملته" in ASK[0][1], f"الفلاشة رجعت: يُعرض عمل الجهاز الآخر — {ASK[:1]}")
    pump(app, 15, lambda: RELAUNCH)
    ok(len(ASK) == 2 and "لا شيء يُفقد" in ASK[1][1] and ASK[1][2] == "yes", f"التأكيد يقول إن النسخة تكملة: {ASK[1:]}")
    ok(RELAUNCH and any("استُعيدت البيانات كاملة" in m for _t, m in INFO), f"استُعيدت ويُعاد الفتح {INFO}")
    app.on_app_closing()                        # كإعادة الفتح: لا تُكتب مسودات الذاكرة القديمة فوق المستعادة
    finish()

if PHASE == "A3":
    app = open_app()
    got = facts(app)
    ok(got == state("b1"), "أ بعد إعادة الفتح = ب تماماً: الإضافة والتعديل والحذف والأسماء والأرصدة والمسودات"
       if got == state("b1") else f"اختلف:\n{got}\n{state('b1')}")
    pump(app, 9)
    ok(not ASK, f"لا يُعرض شيءٌ ثانيةً {ASK}")
    ok(any(n.startswith("before_restore_") for n in os.listdir(app.backup_dir)), "نسخة الأمان محفوظة")
    # الجهازان عملا كلٌّ وحده: تحذيرٌ واضح والجواب الافتراضي «لا»
    add(app, "أحمد الصائغ", "صرف", 5, 9, "999")
    path = next(os.path.join(USB, "Factory-Backups", n) for n in os.listdir(os.path.join(USB, "Factory-Backups"))
                if "HOME" in n and n.endswith(".db"))
    answers.append(False)
    rw = app.open_restore_window()
    pump(app, 5, lambda: rw.cards)
    ok(not rw.selected and "فيه آخر عمل" in rw.status.cget("text"), "هذا الجهاز هو الأحدث: لا تُقترح نسخةٌ أقدم")
    shot(app, "window")
    rw.destroy()
    app.start_restore(path)
    pump(app, 10, lambda: ASK)
    ok(ASK and ASK[0][2] == "no" and "999" not in ASK[0][1] and "⚠️" in ASK[0][1] and "أحمد الصائغ" in ASK[0][1],
       "استعادة نسخةٍ أقدم مما هنا: يحذّر ويسمّي ما سيُفقد")
    n = len(app.invoices)
    pump(app, 1)
    ok(len(app.invoices) == n and not RELAUNCH, "«لا» ← لم يتغيّر شيء")
    bar_ok(app, "بلا اشتراك")
    # «🗄️ استعادة نسخة من جهازي»: الطريق الآمن نفسه (فحصٌ ومقارنةٌ وسؤال)
    del ASK[:]
    answers.append(False)
    app.open_backup_restore_window()
    pump(app, 0.8)
    lw = next(w for w in app.winfo_children() if isinstance(w, ctk.CTkToplevel) and w.title() == "استعادة نسخة احتياطية")
    tree = next(w for w in walk(lw) if w.winfo_class() == "Treeview")
    tree.selection_set(tree.get_children()[-1])
    button(lw, "استعادة النسخة المحددة").invoke()
    pump(app, 10, lambda: ASK)
    ok(ASK and "نسخة أمان" in ASK[0][1] and len(app.invoices) == n, "نسخ الجهاز نفسه: تُفحص وتُقارن ويُسأل قبل أي تغيير")
    lw.destroy()
    app.on_app_closing()
    finish()
