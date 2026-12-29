# -*- coding: utf-8 -*-
"""انقطاعٌ مفاجئ (كهرباء، إغلاق بالقوة) في وسط الترحيل: القاعدة سليمة، وكل ما قيل إنه رُحِّل موجود، ولا عملية بنصفها.
  ١) ستة انقطاعات في لحظاتٍ عشوائية والبرنامج يرحّل قيوداً بلا توقف
  ٢) انقطاعٌ بعد الحركة الأولى (والثانية…) بالضبط في كل نوع عملية، ثم يُفتح البرنامج: القاعدة كما كانت قبلها حرفياً ويُقال لصاحبها
    python e2e/crash_e2e.py <desktop_sync> <build>      (HOME نظيف، تحت xvfb)"""
import json, os, random, sqlite3, subprocess, sys, time
DESK, BUILD = os.path.abspath(sys.argv[1]), sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else ""
if MODE:
    head = open(os.path.join(DESK, "e2e", "all_ops_e2e.py"), encoding="utf-8").read().split('if GROUP == "--profile":')[0]
    exec(compile(head.replace("GROUP = sys.argv[1], sys.argv[2], sys.argv[3]", "GROUP = sys.argv[1], sys.argv[2], 'x'"), "head", "exec"))
    ROWS = lambda: sorted([list(r) for r in db(f"SELECT {app.INVOICE_COLUMNS} FROM invoices")])
    out = sys.argv[4]
if MODE == "loop":                                                     # يرحّل قيوداً بلا توقف ويكتب ما تمّ منها
    app.navigate_to_screen("القيود اليومية"); app.update(); f = open(out, "a"); print("DB", app.db_path, flush=True); k = int(sys.argv[5])
    while True:
        k += 1; app.je_from_name.set("مورد أ"); app.je_to_name.set("حساب الخزينة"); app.je_amount.delete(0, "end"); app.je_amount.insert(0, str(k)); app.submit_journal_entry(); app.update()
        f.write(f"{k}\n"); f.flush()
if MODE in ("cut", "fill"):                                             # عمليةٌ واحدة تنقطع بعد الحركة رقم N
    past = open(os.path.join(DESK, "e2e", "all_ops", "_past.py"), encoding="utf-8").read()
    exec(compile(past.split("period(PREV); fill_month()")[0] + "\n" + past[past.index("def ledger("):], "_past", "exec"))
    if MODE == "fill": fill_month(); app.on_app_closing(); os._exit(0)
    OPS = {
        "قيدٌ يومي": lambda: journal(day=9, v="77"),
        "صفّ مصنّع بأربع خانات": lambda: worker("المصنعين")(name="خالد", day=9, set="66", صرف_ذهب="90", قبض_ذهب="40", قبض_سلاسل="5", صرف_لحام="2"),
        "فاتورة مبيعات بسطرين": issue("G7", "ذهب", ("66", dict(gold="37", gems="1", stones="3", khayas="0.4")), ("67", dict(gold="50"))),
        "كاستنج صرف وقبض ومسترجع": lambda: cast(row="9", sarf="500", kind="كسر", qabd="490", rec="6", trees="4", note="ك", day=9),
        "تعديل صفّ مصنّع": lambda: edit_row("المصنعين", "أحمد", "1", صرف="99", رقم_التشغيل="21"),
        "حذف صفّ مصنّع بحركاته": lambda: (ledger("المصنعين", "أحمد", "1"), press("🗑️ حذف")),
        "إقفال خياس": lambda: app.close_khayas_box("الكاستنج"),
    }
    name, n = sys.argv[5], int(sys.argv[6]); do = OPS[name]; seen_n = [0]; before = ROWS()
    with open(out, "w", encoding="utf-8") as f: json.dump({"rows": before, "db": app.db_path}, f, ensure_ascii=False)

    def counted(real):
        def run(self, *a, **k):
            r = real(self, *a, **k); seen_n[0] += 1
            if seen_n[0] == n: sys.stdout.flush(); os._exit(9)               # كأن الكهرباء انقطعت هنا
            return r
        return run
    G.save_invoice_to_db = counted(G.save_invoice_to_db); G.delete_invoice_from_db = counted(G.delete_invoice_from_db)
    do(); pump(0.2); print("DONE", seen_n[0], flush=True); os._exit(0)
if MODE == "open":                                                     # البرنامج يُفتح بعد الانقطاع
    pump(3.0); print("SAID", json.dumps([m for m in shown if m[1] == "عملية لم تكتمل"], ensure_ascii=False)); print("LEFT", db("SELECT COUNT(*) FROM open_step")[0][0], integrity()[:2])
    with open(out, "w", encoding="utf-8") as f: json.dump(ROWS(), f, ensure_ascii=False)
    sys.stdout.flush(); os._exit(0)                                     # os._exit لا يُفرغ ما طُبع

HOME = os.environ["HOME"]; log = os.path.join(HOME, "done.txt"); open(log, "w").close(); bad, total, R = [], 0, random.Random(4); fails = 0


def child(*a, **k): return subprocess.run([sys.executable, __file__, DESK, BUILD, *map(str, a)], capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace", **k)


PART = os.environ.get("CRASH_PART", "")                                # «random» أو «ops»: جزءٌ واحد
for r in range(0 if PART == "ops" else 6):
    p = subprocess.Popen([sys.executable, __file__, DESK, BUILD, "loop", log, str(r * 100000)], stdout=subprocess.PIPE, text=True, encoding="utf-8")
    path = next(l for l in p.stdout if l.startswith("DB")).split(" ", 1)[1].strip()
    time.sleep(1.5 + R.random() * 1.5); p.kill(); p.wait()
    c = sqlite3.connect(path); done = {int(x) for x in open(log).read().split()}; total = len(done); chk = c.execute("PRAGMA integrity_check").fetchone()[0]
    pend = c.execute("SELECT COUNT(*) FROM open_step").fetchone()[0]; c.close()
    if pend: child("open", os.path.join(HOME, "x.json"))                 # انقطع في وسط قيد: البرنامج يُفتح فيلغي نصفه
    c = sqlite3.connect(path); have = {}
    for w, ref in c.execute("SELECT weight, set_number FROM invoices WHERE op_type LIKE 'قيد يومي%'"): have.setdefault(int(w), []).append(ref)
    c.close(); lost = sorted(done - set(have)); half = [w for w, x in have.items() if len(x) != 2]
    print(f"  انقطاع {r + 1}: {chk}، رُحِّل {len(done)}، ضاع {len(lost)}، بنصفه {half}" + ("، وكانت عمليةٌ في وسطها" if pend else ""), flush=True)
    if chk != "ok" or lost or half: bad.append((r, chk, lost[:3], half))
if PART != "ops": print(f"{'✔' if not bad else '✘'} ستة انقطاعات مفاجئة أثناء الترحيل: {total} قيداً، القاعدة سليمة ولا شيء ضاع ولا قيد بنصفه {bad}"); fails += bool(bad)
if PART == "random": sys.exit(1 if fails else 0)
r = child("fill", "-"); assert r.returncode == 0, r.stdout[-900:] + r.stderr[-900:]
j, k = os.path.join(HOME, "before.json"), os.path.join(HOME, "after.json")
for name, cuts in (("قيدٌ يومي", (1,)), ("صفّ مصنّع بأربع خانات", (1, 3)), ("فاتورة مبيعات بسطرين", (1, 3)), ("كاستنج صرف وقبض ومسترجع", (1, 2)), ("تعديل صفّ مصنّع", (1, 2)), ("حذف صفّ مصنّع بحركاته", (1, 2)), ("إقفال خياس", (1,))):
    for n in cuts:
        a = child("cut", j, name, n)
        if a.returncode != 9: print(f"✘ {name}: لم تنقطع عند الحركة {n} — {a.stdout[-300:]} {a.stderr[-500:]}"); fails += 1; continue
        want = json.load(open(j)); c = sqlite3.connect(want["db"]); mid = c.execute("SELECT COUNT(*) FROM open_step").fetchone()[0]; c.close()
        b = child("open", k); got = json.load(open(k)); said = b.stdout.split("SAID ", 1)[-1].splitlines()[0]
        good = got == want["rows"] and "LEFT 0 []" in b.stdout and "أُلغيت" in said and mid >= n; fails += not good
        print(f"{'✔' if good else '✘'} {name}: انقطع بعد الحركة {n} ({mid} محفوظة) ← عند الفتح القاعدة كما كانت قبلها، وقيل لصاحبها" + ("" if good else f": الفرق {[x for x in got if x not in want['rows']][:3]} ⇄ {[x for x in want['rows'] if x not in got][:3]} | {b.stdout[-400:]}"), flush=True)
sys.exit(1 if fails else 0)
