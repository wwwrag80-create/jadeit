# -*- coding: utf-8 -*-
"""2.15 رابط المدير: الفترة والقسم المطلوبان هما المعروضان دائماً (المتصفح الحقيقي في e2e/link_period_e2e.py).
السبب القديم: صفحةٌ لم تُحفظ بعينها والجهاز بطيء أو مطفأ ← أي صفحةٍ من الشاشة نفسها بأعلى فترةٍ محفوظة، بلا تنبيه؛ والفترة بلا اختيارٍ
كانت ما تعرضه شاشة الجهاز لحظتها."""
import ast, datetime, io, os, re, shutil, subprocess, sys, tempfile, textwrap

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "GoldSystemApp")


def member(name):
    node = next(m for m in cls.body if (isinstance(m, ast.FunctionDef) and m.name == name)
                or (isinstance(m, ast.Assign) and getattr(m.targets[0], "id", "") == name))
    seg = "\n".join(src.splitlines()[(node.decorator_list[0].lineno if getattr(node, "decorator_list", None) else node.lineno) - 1:node.end_lineno])
    return textwrap.dedent(seg)


# ═══ ١) فترة الرابط: آخر شهر عملٍ — لا ما يتصفّحه جهاز المصنع ═══
class Day(datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 20)


ns = {"re": re, "datetime": type("D", (), {"datetime": Day})}
exec("class A:\n" + "\n".join(textwrap.indent(member(m), "    ") for m in ("_LIVE_MONTH", "live_periods", "live_home_period", "live_month")), ns)
a = ns["A"]()


def world(device, **months):
    a.current_display_month = device
    a.invoices_by_period = lambda: {k.strip("m").replace("_", "-"): [{"settled_status": s}] for k, s in months.items()}


DATA = dict(m2025_11="ACTIVE", m2026_02="ACTIVE", m2026_11="ACTIVE", m2026_10="SETTLED", m2027_02="ACTIVE")
for device, want in (("2026-02", "2026-11"), ("2027-02", "2026-11"), ("2026-11", "2026-11"), ("2026-12", "2026-12"), ("2025-11", "2026-11")):
    world(device, **DATA)
    assert a.live_home_period() == want, (device, a.live_home_period())
assert a.live_periods() == ["2027-02", "2026-11", "2026-10", "2026-02", "2025-11"], "كل فترةٍ فيها حركة ولو أُقفلت، وبسنواتها"
assert a.live_month("2026-02") == "2026-02" and a.live_month("2024-05") == "2024-05", "المطلوبة لا تُستبدل أبداً"
assert a.live_month("") == a.live_month("الكل") == a.live_month("2026-13") == a.live_month("x") == "2026-11"
world("2026-12")
assert a.live_home_period() == "2026-12", "بلا أي حركة"
print("✔ فترة الرابط آخر شهر عمل: لا تتبدّل إن رجع جهاز المصنع لشهرٍ قديم أو فتح شهراً قادماً، والمطلوبة لا تُستبدل")

# ═══ ٢) الصفحات: كل رابطٍ بفترته وقسمه، والسنة ثم فتراتها، والفارغ يُقال ═══
html, page = member("live_html"), member("live_page")
assert "period = self.live_month(p)" in page
assert html.count("esc(go(key))") == 4 and 'base = {"k": params.get("k"), "p": month}' in html
assert '<select class="yr"' in html and "years.get(year, periods)" in html, "لكل سنةٍ فتراتها"
assert "params = dict(params, **{key: selected})" in html, "العامل والعملية يحملان قسمهما"
assert "self.live_month(period)" in member("live_do_add"), "عمليةٌ من الرابط تُسجَّل في فترة نموذجها لا فترة الجهاز"
for name in ("live_data_sig", "live_manifest", "live_offline_list", "live_data_bundle", "live_page_period", "live_page"):
    assert "current_display_month" not in member(name), f"{name}: لا يتأثر بما يتصفّحه جهاز المصنع"
stages = member("live_view_stages")
assert "self.live_stage_subs(" in stages and "live_table_blocks(" in stages
blocks = {}
exec("from html import escape as live_escape\n" + member("live_table_blocks").replace("@staticmethod\n", ""), blocks)
full, empty = {"heads": [], "rows": [(["1"], False), (["2"], True)]}, {"heads": [], "rows": [(["-"], True)]}
assert len(blocks["live_table_blocks"]([full], "س", "2026-11")) == 1
assert "لا حركة في «الكاستنج» في فترة 2026-11" in blocks["live_table_blocks"]([empty], "الكاستنج", "2026-11")[-1][1]
print("✔ كل رابطٍ يحمل فترته وقسمه، والسنة أولاً ثم فتراتها، والقسم يفتح على ما فيه حركة، والفارغ يُسمّى")

# ═══ ٣) «عامل الخدمة»: البحث في المحفوظ (بالمحرّك نفسه على node) ═══
node = next(x for x in tree.body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "LIVE_SW_JS").value
while not isinstance(node, ast.Constant):
    node = node.func.value
SW = node.value
assert "nearest(" not in SW and "async function loose" not in SW
if shutil.which("node"):
    tmp = tempfile.mkdtemp()
    js = os.path.join(tmp, "t.js")
    find = SW[SW.index("var SUB="):SW.index("function page(title")]
    label = SW[SW.index("var NAMES="):SW.index("async function staticFetch(req){")]
    helpers = SW[SW.index("function tokOf(u)"):SW.index("function late(p,ms)")]
    io.open(js, "w", encoding="utf-8").write("""
var self={location:{origin:'http://x'}},PRE='/j',DROP=['m','n','qd','miss','_','k','_direct'],cur={K:{p:'2026-12'}};
async function kvGet(){return ''}
""" + helpers + find + label + """
const B='http://x/j/m/K/';
const c={list:[],keys(){return Promise.resolve(this.list.map(u=>({url:norm(B+(u?'?'+u:''))})))},match(k){return k?decodeURIComponent(new URL(k.url).search):null}};
c.list=['p=2027-02','p=2026-12','p=2026-11','v=stages&p=2027-02','v=stages&p=2026-11','v=stages&p=2026-12',
 'v=stages&p=2027-02&c=المصنعين&w=أحمد','v=stages&p=2026-11&c=المصنعين&w=أحمد','v=stages&p=2026-11&c=الكاستنج&w=فاقد','v=recent&id=5'];
(async()=>{const F=async(q,m)=>{const r=await find(c,B+(q?'?'+q:''),m);return r?r.slice(1).split('&').sort().join('&'):null};
console.log(JSON.stringify([await F('',false),await F('v=stages&p=2026-11&c=الكاستنج',false),await F('v=stages&p=2026-11&c=الكاستنج',true),
 await F('v=stages&p=2026-02&c=الكاستنج',true),await F('v=stages',true),await F('v=khayas&p=2026-11',true),await F('v=recent',true),
 label(B+'?v=stages&p=2026-02&c=الكاستنج'),(await others(c,B+'?v=stages&p=2026-02&c=الكاستنج')).length]))})()
""")
    out = subprocess.run(["node", js], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr[-600:]
    got = __import__("json").loads(out.stdout)
    assert got == ["p=2026-12", None, "c=الكاستنج&p=2026-11&v=stages&w=فاقد", None, "p=2026-12&v=stages", None, None,
                   "مراحل التصنيع — الكاستنج — 2026-02", 4], got
    shutil.rmtree(tmp, ignore_errors=True)
    print("✔ الجوال: الفترة والقسم المطلوبان بعينهما أو يُسمّى ما لم يُحفظ — لا قسم آخر ولا أعلى فترةٍ محفوظة")
print("\n✅ 2.15: رابط المدير لا يبدّل الفترة ولا القسم، ولكل سنةٍ فتراتها")
