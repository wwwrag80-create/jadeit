# -*- coding: utf-8 -*-
"""2.09.1 الرابط مفتوح (لابتوب أو جوال) وجهاز المصنع يعمل: كل تغييرٍ يظهر وحده خلال ثوانٍ — لا يوقفه بقاء القائمة أو خانة
البحث محدّدةً بعد النقر (كان يوقفه نهائياً)؛ ولا تتجدّد الصفحة وأنت تكتب أو وفي نموذج التسجيل ما لم يُحفظ، وما كُتب في البحث
يبقى بعد التجدّد؛ ويُسأل الجهاز فوراً حين يصحو اللابتوب أو تعود للتبويب أو يرجع النت؛ وبصمات الصفحات القديمة لا تُعرض بعد تغيير."""
import ast, io, os, re, shutil, subprocess, sys, tempfile

TARGET = sys.argv[1] if len(sys.argv) > 1 else "rageh-1-34-14-cloud.py"
src = io.open(TARGET, encoding="utf-8").read()
tree = ast.parse(src)
ns = {}
for n in tree.body:
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("APP_VERSION", "LIVE_OFFLINE_LAYOUT", "LIVE_SW_JS",
                                                                         "LIVE_CLIENT_JS"):
        exec(ast.get_source_segment(src, n), ns)
CL, SW = ns["LIVE_CLIENT_JS"], ns["LIVE_SW_JS"]

# ═══ ١) «وأنت تكتب» وحدها ═══
assert "function typing(){return dirty||(txt(document.activeElement)&&Date.now()-typedAt<15000)}" in CL
assert "/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)" not in CL, "قائمةٌ أو خانةٌ محدّدة وحدها لا توقف التحديث"
assert "if(postForm(a))dirty=true" in CL and "if(txt(a))typedAt=Date.now()" in CL and "if(!e.isTrusted)return" in CL, \
    "نموذج التسجيل (POST) الذي بدأت تعبئته وحده يوقفه حتى يُحفظ؛ والكتابة 15 ثانية"
assert "document.addEventListener('input',function(){dirty=true},true)" not in CL, "أي كتابة (البحث) كانت توقفه نهائياً"
assert "button|submit|reset|checkbox|radio|hidden|range|color|file|image" in CL, "القوائم والأزرار ليست كتابة"
print("✔ لا تتجدّد الصفحة وأنت تكتب فقط (نموذج تسجيلٍ بدأت تعبئته، أو كتابةٌ في آخر 15 ثانية) — لا لقائمةٍ أو خانةٍ بقيت محدّدة")

# ═══ ٢) ما كُتب في البحث يبقى، ولا تجدّد متلاحق ═══
assert "function refresh(){" in CL and "keepVals();location.reload()" in CL
assert "if(txt(a)&&!postForm(a)&&a.value)v[a.id]=a.value" in CL and "if(a&&!a.value){a.value=kv[id];" in CL
assert "a.dispatchEvent(new Event('input',{bubbles:true}))" in CL, "ويُطبَّق البحث من جديد"
assert "return Date.now()-t<4000" in CL and "if(j.v!==SIG&&idle()&&!soon()){refresh();return}" in CL
assert "if(j.v!==SIG&&!pend){pend=1;" in CL, "مؤقّتٌ واحد ينتظر انتهاء الكتابة"
print("✔ ما كُتب في البحث يبقى بعد التجدّد ويُطبَّق، ولا تجدّد متلاحق (4 ثوانٍ بين اثنين)")

# ═══ ٣) يصحو اللابتوب / تعود للتبويب / يرجع النت: سؤالٌ فوري ═══
assert "function now2(){wait=0;if(nap){nap();return}if(pc&&Date.now()-pAt>2000){kick=true;try{pc.abort()}catch(e){}}}" in CL
assert "if(n-beat>15000)now2()" in CL, "قفزة الوقت = اللابتوب كان نائماً"
assert "addEventListener('focus',now2)" in CL and "addEventListener('online',now2)" in CL
assert "if(!document.hidden){now2();bar()}" in CL
assert "addEventListener('offline',function(){if(pc)try{pc.abort()}catch(e){}})" in CL, "انقطع النت: «آخر تحديث» فوراً"
assert "if(!j&&hold){if(!kick)cut++;kick=false;j=await ask(false)}" in CL, "السؤال من جديد لا يُظهر «منقطع» لحظة"
assert "nap=z;setTimeout(z,miss>1?wait:300)" in CL
# (2.18) بعد انقطاعٍ يُسأل الجهاز سؤالاً فورياً لا معلّقاً (كان «مباشر» يعود بعد 25 ثانية أو لا يعود)، ومن يقطع الطلب المعلّق يُسأل كل ثانيتين
assert "var hold=asked&&online&&cut<2" in CL and "if(cut>=2)" in CL and "if(online&&(miss>1||navigator.onLine===false))" in CL
print("✔ اللابتوب صحا من النوم أو عدت للتبويب أو رجع النت: يُسأل الجهاز فوراً (بلا انتظار طلبٍ معلّقٍ قديم)")

# ═══ ٤) «عامل الخدمة»: بصمات الصفحات تسقط مع كل نسخةٍ جديدة ═══
assert "if(cur[d.k].v!==d.v)cur[d.k].f=null;cur[d.k].v=d.v" in SW, "لا تُعرض صفحةٌ محفوظة قديمة بعد تغييرٍ على الجهاز"
if shutil.which("node"):
    d = tempfile.mkdtemp()
    for name, js in (("cl.js", CL), ("sw.js", SW)):
        open(os.path.join(d, name), "w", encoding="utf-8").write(js)
        r = subprocess.run(["node", "--check", os.path.join(d, name)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
print("✔ «عامل الخدمة»: بعد أي تغييرٍ على الجهاز لا تُعرض الصفحة المحفوظة القديمة بدل الجديدة")
assert os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "e2e", "link_live_e2e.py"))
print("\n✅ 2.09.1: الرابط المفتوح يتحدث وحده لحظةً بلحظة (والتجربة الحقيقية: e2e/link_live_e2e.py)")
