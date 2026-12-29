# القرص امتلأ في وسط العمل: لا قيد يُقال إنه رُحِّل ولم يُحفظ، والذاكرة = القاعدة، وبعد إفراغ مساحة يعود كل شيء
# HOME على قرصٍ صغير:  mount -t tmpfs -o size=30m tmpfs /mnt/tiny && HOME=/mnt/tiny TMPDIR=/tmp xvfb-run -a python e2e/all_ops_e2e.py "$PWD" rageh-CLIENT.py diskfull
import shutil
app.categories.setdefault("الموردين", []).append("مورد أ"); app.save_name_to_db("مورد أ", "الموردين"); goto("القيود اليومية")
def je(v): app.je_from_name.set("مورد أ"); app.je_to_name.set("حساب الخزينة"); app.je_amount.delete(0, "end"); app.je_amount.insert(0, str(v)); app.submit_journal_entry(); pump(.05)
je(1); n0 = len(app.invoices); d = os.path.dirname(app.db_path); print("FREE", shutil.disk_usage(d).free // 1024, "KB", len(app.invoices), flush=True)
f = open(os.path.join(d, "filler"), "wb", buffering=0)
try:
    while f.write(b"0" * 4096): pass
except OSError as e: print("FULL", e)
shown.clear(); errors.clear()
for k in range(2, 60): je(k)
good = [m for m in shown if m[0] in ("error", "warn")]
print("SAID", len(good), good[:2]); print("ERR", errors[:2]); inmem = len(app.invoices); indb = db("select count(*) from invoices")[0][0]
ok(not mem_equals_db(), f"القرص ممتلئ: الذاكرة = القاعدة (ذاكرة {inmem}، قاعدة {indb})"); ok(bool(good) or inmem == n0 + 116, "ومن لم يُحفظ قيده قيل له ذلك")
f.close(); os.remove(os.path.join(d, "filler")); shown.clear(); before = len(app.invoices); je(77); ok(len(app.invoices) == before + 2 and not mem_equals_db(), "وبعد إفراغ مساحة يعود الترحيل"); ok(db("PRAGMA integrity_check")[0][0] == "ok" and not integrity(), f"والقاعدة سليمة {integrity()[:2]}")
