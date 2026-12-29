# -*- coding: utf-8 -*-
"""انقطاعٌ مفاجئ (كهرباء، إغلاق بالقوة) في وسط الترحيل: القاعدة سليمة، وكل ما قيل إنه رُحِّل موجود، ولا قيدٌ بنصفه.
    python e2e/crash_e2e.py <desktop_sync> <build>      (HOME نظيف، تحت xvfb)"""
import os, random, signal, sqlite3, subprocess, sys, time
DESK, BUILD = os.path.abspath(sys.argv[1]), sys.argv[2]
if len(sys.argv) > 3:                                                   # البرنامج يرحّل قيوداً بلا توقف ويكتب ما تمّ منها
    exec(compile(open(os.path.join(DESK, "e2e", "all_ops_e2e.py"), encoding="utf-8").read().split("CUR = app.current_display_month")[0].replace("GROUP = sys.argv[1], sys.argv[2], sys.argv[3]", "GROUP = sys.argv[1], sys.argv[2], 'x'"), "head", "exec"))
    app.navigate_to_screen("القيود اليومية"); app.update(); out = open(sys.argv[3], "a"); print("DB", app.db_path, flush=True); k = int(sys.argv[4])
    while True:
        k += 1; app.je_from_name.set("مورد أ"); app.je_to_name.set("حساب الخزينة"); app.je_amount.delete(0, "end"); app.je_amount.insert(0, str(k)); app.submit_journal_entry(); app.update()
        out.write(f"{k}\n"); out.flush()
log = os.path.join(os.environ["HOME"], "done.txt"); open(log, "w").close(); bad, total, R = [], 0, random.Random(4)
for r in range(6):
    p = subprocess.Popen([sys.executable, __file__, DESK, BUILD, log, str(r * 100000)], stdout=subprocess.PIPE, text=True)
    path = next(l for l in p.stdout if l.startswith("DB")).split(" ", 1)[1].strip()
    time.sleep(1.5 + R.random() * 1.5); p.send_signal(signal.SIGKILL); p.wait()
    c = sqlite3.connect(path); done = {int(x) for x in open(log).read().split()}; total = len(done)
    chk = c.execute("PRAGMA integrity_check").fetchone()[0]
    have = {}
    for w, ref in c.execute("SELECT weight, set_number FROM invoices WHERE op_type LIKE 'قيد يومي%'"): have.setdefault(int(w), []).append(ref)
    c.close(); lost = sorted(done - set(have)); half = [w for w, x in have.items() if len(x) != 2]
    print(f"  انقطاع {r + 1}: {chk}، رُحِّل {len(done)}، ضاع {len(lost)}، بنصفه {half}", flush=True)
    if chk != "ok" or lost: bad.append((r, chk, lost[:3]))
    if half: bad.append((r, "نصف قيد", half))
print(f"{'✔' if not bad else '✘'} ستة انقطاعات مفاجئة أثناء الترحيل: {total} قيداً، القاعدة سليمة ولا شيء ضاع {bad}")
sys.exit(1 if bad else 0)
