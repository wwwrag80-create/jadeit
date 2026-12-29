# خمس سنواتٍ من العمل (نحو 100 ألف حركة): زمن الفتح والشاشات والترحيل والنسخ — ثم ساعاتٌ من التنقّل: هل تكبر الذاكرة؟
import random, gc
R = random.Random(5); YEARS, PERM = int(os.environ.get("YEARS", "5")), int(os.environ.get("PERM", "1700"))
MFG, ASM = [f"مصنّع {i}" for i in range(1, 13)], [f"مركّب {i}" for i in range(1, 7)]
for c, ns in (("المصنعين", MFG), ("المركبين", ASM), ("الموردين", ["مورد أ", "مورد ب"]), ("العملاء", ["زبون أ"])):
    for nm in ns: app.categories.setdefault(c, []).append(nm); app.save_name_to_db(nm, c)
Y, M = int(CUR[:4]), int(CUR[5:]); PER = [f"{t // 12}-{t % 12 + 1:02d}" for t in range(Y * 12 + M - YEARS * 12, Y * 12 + M)]
rows, n = [], app.invoice_counter
for p in PER:
    for k in range(PERM // 5):
        nm = R.choice(MFG + ASM); s = round(R.uniform(20, 300), 2); d = f"{p}-{R.randint(1, 28):02d} 10:{k % 60:02d}:00"; sn = str(10000 + (n // 2) % 80000); rn = str(k // 18 + 1)
        for typ, w_, nn, x in (("صرف ذهب", s, nm, sn), ("قبض ذهب", round(s * .97, 2), nm, sn), ("صرف كاستنج", s * 2, app.get_box_account_name("الكاستنج"), ""), ("قبض كاستنج", s * 1.98, app.get_box_account_name("الكاستنج"), ""), ("مبيعات ذهب", s, "زبون أ", sn)):
            n += 1; rows.append((n, d, nn, typ, round(w_, 2), 0.0, 0.0, "", "ACTIVE", 0.0, x, rn, f"S{n // 40}" if typ.startswith("مب") else "", p, ""))
with sqlite3.connect(app.db_path) as c: c.executemany(f"INSERT INTO invoices (invoice_id,date_time,name,op_type,weight,before_w,after_w,note,settled_status,trees_count,set_number,row_number,manual_no,period,sale_kind) VALUES ({','.join('?' * 15)})", rows)
app.invoice_counter = n; T = {}


def timed(k, fn, *a):
    t = time.time(); r = fn(*a); app.update(); T[k] = round(time.time() - t, 2); return r


timed("قراءة القاعدة", app.load_data_from_db); timed("حساب كل شيء", app.recalculate_all)
print(f"   {len(app.invoices)} حركة، القاعدة {os.path.getsize(app.db_path) / 1e6:.0f} ميجا، {T}", flush=True)
ok(T["قراءة القاعدة"] < 12 and T["حساب كل شيء"] < 12, f"الفتح والحساب مع {YEARS} سنوات: {T}")
slow = {}
for k in range(2):
    for s in SCREENS:
        t = time.time(); app.navigate_to_screen(s); app.update(); slow[s] = round(time.time() - t, 2)
        app.show_home_screen(); app.update()
ok(max(slow.values()) < 4, f"فتح الشاشات ثاني مرة: {dict(sorted(slow.items(), key=lambda x: -x[1])[:5])}")
goto("القيود اليومية")
def je(): app.je_from_name.set("مورد أ"); app.je_to_name.set("حساب الخزينة"); app.je_amount.delete(0, "end"); app.je_amount.insert(0, "5"); app.submit_journal_entry()
timed("ترحيل قيد", je); timed("ترحيل قيد ثانٍ", je); ok(T["ترحيل قيد ثانٍ"] < 4, f"الترحيل: {T['ترحيل قيد']} ثم {T['ترحيل قيد ثانٍ']} ث")
timed("تغيير الفترة", lambda: (app.combo_active_period.set(PER[-2]), app.on_period_changed(PER[-2]))); app.on_period_changed(CUR); ok(T["تغيير الفترة"] < 5, f"تغيير الفترة {T['تغيير الفترة']} ث")
out = os.path.join(os.path.dirname(app.db_path), "snap.db")
if hasattr(mod, "make_backup_snapshot"):
    import inspect
    try: timed("نسخة كاملة", mod.make_backup_snapshot, app.db_path, out); print(f"   النسخة {T['نسخة كاملة']} ث، {os.path.getsize(out) / 1e6:.0f} ميجا")
    except TypeError as e: print("   نسخة:", inspect.signature(mod.make_backup_snapshot))
timed("فحص السلامة", integrity); print("  ", T, flush=True)
rss = lambda: int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e6 if os.path.exists("/proc/self/statm") else 0
widgets = lambda: len(app.tk.call("info", "commands", ".*"))
gc.collect(); a, wa = rss(), widgets(); END = time.time() + 40; k = 0
marks = []
while time.time() < END:
    for s in SCREENS: app.navigate_to_screen(s); app.update()
    for p in (PER[-2], CUR): app.on_period_changed(p); app.update()
    je(); k += 1; gc.collect(); marks.append(round(rss()))
grow = (marks[-1] - marks[len(marks) // 3]) / max(1, len(marks) - len(marks) // 3 - 1)
print(f"   {k} دورة على كل الشاشات: الذاكرة {a:.0f} ← {marks[::max(1, len(marks) // 8)]} ميجا، العناصر {wa} ← {widgets()}", flush=True)
ok(widgets() - wa < 60, f"عدد عناصر الواجهة لا يكبر ({wa} ← {widgets()})"); ok(grow < 3, f"الذاكرة لا تكبر مع التنقّل ({grow:.2f} ميجا لكل دورة)")
