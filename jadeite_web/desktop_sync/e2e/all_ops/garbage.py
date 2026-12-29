# كل خانةٍ في كل شاشة بما لا يُتوقَّع (نص، سالب، ضخم، أرقام هندية، رموز، تاريخ مستحيل…) ثم كل أزرارها: لا عطل، ولا رقمٌ تالف في القاعدة، والحسابات سليمة
import random
R = random.Random(int(os.environ.get("SEED", "3")))
import traceback
seen_err, SAFE = {}, ("تصفير", "خروج", "إغلاق", "استعادة", "النسخ", "نسخ", "تحديث", "مباشر", "تصدير", "مجلد", "القائمة الرئيسية", "ترتيب", "فاتح", "داكن")
mb.askokcancel = mb.askretrycancel = mb.askyesnocancel = lambda *a, **k: True


def press_all(why):
    """كل زرٍّ ظاهر في كل شاشةٍ وقسم، بلا اختيار شيء ولا كتابة شيء"""
    count = 0
    for name, stage in [(n, None) for n in SCREENS] + [("مراحل التصنيع", s) for s in ["المصنعين", "المركبين"] + list(app.get_all_stage_categories())]:
        goto(name, stage); root = app.tabview._wrappers[name]
        for i, b in enumerate([b for b in walk(root) if isinstance(b, ctk.CTkButton) and b.winfo_ismapped()]):
            try: txt = str(b.cget("text"))
            except tk.TclError: continue
            if any(x in txt for x in SAFE) or str(b.cget("state")) == "disabled": continue
            try: b.invoke(); app.update(); count += 1
            except tk.TclError: pass
            except Exception as e: seen_err.setdefault(f"{type(e).__name__}: {e}"[:160], f"{why}: {name}/{stage} «{txt}»: {traceback.format_exc()[-600:]}")
            for w in list(app.winfo_children()):
                if isinstance(w, (tk.Toplevel, ctk.CTkToplevel)):
                    try: w.destroy()
                    except tk.TclError: pass
            for e in errors: seen_err.setdefault(e.strip().splitlines()[-1][:160], f"{why}: {name}/{stage} «{txt}»: {e[-600:]}")
            errors.clear()
        if app.current_display_month != CUR: app.current_display_month = CUR; app.update_period_selector(); app.on_period_changed(CUR)
    return count


mod.ctk.CTkInputDialog.get_input = lambda self: (self.destroy(), None)[1]
n0 = press_all("برنامجٌ جديد بلا أسماء")
for c, ns in (("المصنعين", ["أحمد", "خالد"]), ("المركبين", ["سالم"]), ("الموردين", ["مورد أ"]), ("العملاء", ["زبون أ"])):
    for nm in ns: app.categories.setdefault(c, []).append(nm); app.save_name_to_db(nm, c)
BAD = ["abc", "-5", "nan", "inf", "1e400", "1e9", "١٢٫٥", "١٢", "12,5", "1,000", "5.", ".5", "0", "0.001", "", " ", "'; DROP TABLE invoices;--", "%s%n", "{x}", "<b>1</b>", "أ" * 400, "9" * 60, "2026-13-45", "2026-02-30", "31/12/2026",
       "\u200f7", "7\n8", "\\", "NULL", "😀", "0x10", "1_000", "+3", "3 جم"]
SKIP = ("حذف", "تصفير", "خروج", "إغلاق", "طباعة", "معاينة", "PDF", "Excel", "تصدير", "استعادة", "النسخ", "نسخ", "تحديث", "مباشر", "فاتح", "داكن", "ترتيب", "هوية", "القائمة الرئيسية", "تسجيل", "بحث", "دليل", "مجلد")
clicks, bad_rows = 0, []
n1 = press_all("أسماءٌ بلا حركات"); print(f"   {n0} + {n1} زرّاً ضُغط بلا اختيار شيء", flush=True)


def good_db():
    q = db("SELECT invoice_id, date_time, name, op_type, weight, period FROM invoices")
    return [r for r in q if not isinstance(r[4], (int, float)) or r[4] != r[4] or abs(r[4]) > 1e8 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", str(r[5] or "")) or not re.match(r"\d{4}-\d{2}-\d{2}", str(r[1])) or not str(r[2]).strip()]


def close_all():
    for w in list(app.winfo_children()):
        if isinstance(w, (tk.Toplevel, ctk.CTkToplevel)):
            try: w.destroy()
            except tk.TclError: pass


def note(where):
    for e in errors:
        k = e.strip().splitlines()[-1][:160]
        if k not in seen_err: seen_err[k] = f"{where}: {e[-700:]}"
    errors.clear()


END = time.time() + float(os.environ.get("SECS", "70"))
places = [(n, None) for n in SCREENS] + [("مراحل التصنيع", s) for s in ["المصنعين", "المركبين"] + list(app.get_all_stage_categories())] * 2
rounds = 0
while time.time() < END:
    name, stage = places[rounds % len(places)]; rounds += 1
    try: goto(name, stage)
    except Exception as e: seen_err.setdefault(f"goto {name}/{stage} {type(e).__name__}", str(e)); continue
    root = app.tabview._wrappers[name]
    for _ in range(3):
        fields = [w for w in walk(root) if isinstance(w, (ctk.CTkEntry, ctk.CTkComboBox)) and w.winfo_ismapped()]
        for e in fields:
            if R.random() < .75:
                v = R.choice(BAD) if R.random() < .6 else R.choice(["5", "12.5", CUR + "-05", "أحمد", "سالم", "مورد أ", "1", "777"])
                try: fill(e, v)
                except tk.TclError: pass
        btns = [b for b in walk(root) if isinstance(b, ctk.CTkButton) and b.winfo_ismapped() and not any(x in str(b.cget("text")) for x in SKIP) and str(b.cget("state")) != "disabled"]
        for b in R.sample(btns, min(3, len(btns))):
            try: txt = str(b.cget("text")); b.invoke(); clicks += 1; app.update()
            except tk.TclError: continue
            except Exception as e:
                import traceback
                seen_err.setdefault(f"{type(e).__name__}: {e}"[:160], f"{name}/{stage} «{txt}»: {traceback.format_exc()[-700:]}")
            tops = [w for w in app.winfo_children() if isinstance(w, ctk.CTkToplevel) and w.winfo_exists()]
            for t in tops[-1:]:                                     # النافذة التي فُتحت: كذلك
                app.update()
                for e in [w for w in walk(t) if isinstance(w, (ctk.CTkEntry, ctk.CTkComboBox))]:
                    try: fill(e, R.choice(BAD))
                    except tk.TclError: pass
                tb = [b for b in walk(t) if isinstance(b, ctk.CTkButton) and not any(x in str(b.cget("text")) for x in SKIP)]
                for q in R.sample(tb, min(2, len(tb))):
                    try: tx = str(q.cget("text")); q.invoke(); clicks += 1; app.update()
                    except tk.TclError: pass
                    except Exception as e:
                        import traceback
                        seen_err.setdefault(f"{type(e).__name__}: {e}"[:160], f"نافذة من {name} «{txt}» ← «{tx}»: {traceback.format_exc()[-700:]}")
            close_all(); note(f"{name}/{stage} «{txt}»")
    b = good_db()
    if b and b[0] not in bad_rows: bad_rows += b[:3]; print("   BAD ROW", name, stage, b[:2], flush=True)
    if app.current_display_month != CUR: period_now = app.current_display_month; app.current_display_month = CUR; app.update_period_selector(); app.on_period_changed(CUR); app.update()
print(f"   {rounds} شاشة، {clicks} نقرة، {len(app.invoices)} حركة سُجّلت، {len(shown)} رسالة", flush=True)
ok(not seen_err, f"لا عطل مع أي قيمةٍ في أي خانة" + ("" if not seen_err else f": {len(seen_err)}\n" + "\n---\n".join(f"{k}\n   {v}" for k, v in list(seen_err.items())[:12])))
ok(not bad_rows, f"لا رقم ولا تاريخ ولا اسم تالف في القاعدة {bad_rows[:3]}")
app.load_data_from_db(); app.current_display_month = CUR; app.recalculate_all()
ok(not mem_equals_db() and not numbers_ok(CUR), f"والحسابات = الحساب المستقل {(mem_equals_db() + numbers_ok(CUR))[:3]}")
print("   INTEGRITY", integrity()[:4])
