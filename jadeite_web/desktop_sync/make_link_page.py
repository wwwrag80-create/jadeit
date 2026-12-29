# -*- coding: utf-8 -*-
"""(2.18) يولّد صفحة «الرابط الدائم» في docs/ (GitHub Pages): صفحةٌ ثابتة بلا أي بيانات تعمل ولو كان جهاز المصنع مطفأ.

    python3 make_link_page.py          # يولّد docs/
    python3 make_link_page.py --check  # يفشل إن كانت docs/ غير مطابقة للبرنامج (للاختبارات)

الرابط: https://…github.io/jadeit/#<عنوان الجهاز>/<المفتاح> — ما بعد # لا يُرسل إلى أي خادم. الصفحة تسأل جهاز المصنع: يردّ ← تفتحه
مباشرةً؛ لا يردّ ← «عامل الخدمة» (sw.js — نفسه الذي في الرابط) ينزّل النسخة السحابية ويفكّها على الجوال."""
import ast
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs")
SOURCE = os.path.join(HERE, "rageh-1-34-14-cloud.py")
NAMES = ("APP_VERSION", "LIVE_OFFLINE_LAYOUT", "LIVE_SW_JS", "SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "LINK_PAGE_MARK")

PAGE = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#13213F"><meta name="generator" content="@MARK@">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="رابط المدير"><title>رابط المدير</title>
<link rel="icon" href="icon-512.png"><link rel="apple-touch-icon" href="icon-512.png">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#EEF1F6;color:#13213F;font:700 18px Tahoma,Arial,sans-serif;text-align:center}
i{display:block;width:44px;height:44px;margin:0 auto 18px;border:4px solid #D4AF37;border-top-color:transparent;border-radius:50%;animation:r 1s linear infinite}
.stop i{display:none}@keyframes r{to{transform:rotate(360deg)}}</style></head><body><div id="b"><i></i><p id="s">رابط المدير</p></div>
<script>(function(){'use strict';
var P=location.pathname.replace(/\\/m\\/.*$/,'').replace(/\\/(index\\.html|404\\.html)?$/,''),B=document.getElementById('b'),S=document.getElementById('s'),h=location.hash.slice(1),gone=false;
[].forEach.call(document.querySelectorAll('link'),function(l){l.href=P+'/icon-512.png'});
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}function put(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var tag=(location.pathname.match(/\\/m\\/([0-9a-f]{12})\\//)||[])[1];if(!h)h=(tag&&get('jd_link:'+tag))||get('jd_link')||'';
var m=h.match(/^([A-Za-z0-9.:-]{4,253})\\/([A-Za-z0-9_-]{16,100})$/);
function stop(t){B.className='stop';S.textContent=t}
if(!m){stop('افتح الرابط كاملاً كما نُسخ من برنامج المدير');return}
put('jd_link',h);var O=(/^(127\\.0\\.0\\.1|localhost)(:|$)/.test(m[1])?'http://':'https://')+m[1]+'/jadeite/m/'+m[2]+'/';
var Q=/\\/m\\//.test(location.pathname)?location.search:'';
function go(u){if(gone)return;gone=true;location.replace(u)}
var down=new Promise(function(no){var c=window.AbortController?new AbortController():null,t=setTimeout(function(){if(c)c.abort();no()},@WAIT@);
fetch(O+'ver',{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:c&&c.signal}).then(function(r){return r.ok?r.json():null}).then(function(j){
clearTimeout(t);if(j&&j.v)go(O+Q);else no()}).catch(function(){clearTimeout(t);no()})});
if(!('serviceWorker' in navigator)){down.then(function(){stop('جهاز المصنع لا يردّ — افتح الرابط في Safari أو Chrome لترى آخر نسخة')});return}
var ready=navigator.serviceWorker.register(P+'/sw.js',{scope:P+'/'}).then(function(){return navigator.serviceWorker.ready}).then(function(r){
return new Promise(function(ok){var w=r.active;if(w.state==='activated')return ok(w);w.addEventListener('statechange',function(){if(w.state==='activated')ok(w)})})})
.then(function(w){return new Promise(function(ok){var ch=new MessageChannel();ch.port1.onmessage=function(e){ok(e.data)};w.postMessage({t:'mk',h:m[1],key:m[2]},[ch.port2])})});
// العامل يتسلّم الصفحة قبل الانتقال إليها (سفاري يتأخر أحياناً): ينتظر، وإن فُتحت قبله يعيد المحاولة حتى ٦ مرات
function held(){return new Promise(function(ok){var n=0;(function w(){if(navigator.serviceWorker.controller||++n>30)return ok();setTimeout(w,100)})()})}
Promise.all([ready.then(function(x){return held().then(function(){return x})}),down]).then(function(a){var t=a[0].tag;put('jd_link:'+t,h);var u=P+'/m/'+t+'/'+Q;
if(gone)return;if(location.pathname===P+'/m/'+t+'/'){var k=(get('jd_again')||'').split('|'),n=Date.now()-(+k[1]||0)<30000?+k[0]+1:1;
if(n>6)return stop('أعد فتح الرابط');put('jd_again',n+'|'+Date.now());gone=true;setTimeout(function(){location.reload()},n*300);return}
go(u+'#'+h)}).catch(function(){stop('أعد فتح الرابط')});
addEventListener('pageshow',function(e){if(e.persisted)location.reload()});
})();</script></body></html>
"""


def program():
    with io.open(SOURCE, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    env = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in NAMES:
            exec(compile(ast.Module([node], []), SOURCE, "exec"), env)
        if isinstance(node, ast.FunctionDef) and node.name == "live_sw_text":
            exec(compile(ast.Module([node], []), SOURCE, "exec"), env)
    return env


def files():
    env = program()
    page = PAGE.replace("@MARK@", env["LINK_PAGE_MARK"]).replace("@WAIT@", "3500").encode("utf-8")
    sw = env["live_sw_text"](env["LIVE_SW_JS"], (env["SUPABASE_URL"], env["SUPABASE_PUBLISHABLE_KEY"]),
                             "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; font-src 'self'; "
                             "worker-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'none'", mirror=True)
    out = {"index.html": page, "404.html": page, "sw.js": sw, ".nojekyll": b"", "robots.txt": b"User-agent: *\nDisallow: /\n"}
    for n, name in ((400, "Regular"), (600, "SemiBold"), (700, "Bold")):
        with open(os.path.join(HERE, "fonts", f"IBMPlexSansArabic-{name}.ttf"), "rb") as f:
            out[f"font-{n}.ttf"] = f.read()
    with open(os.path.join(HERE, "fonts", "OFL.txt"), "rb") as f:
        out["OFL.txt"] = f.read().replace(b"\r\n", b"\n")          # ويندوز يبدّل نهايات الأسطر عند تنزيل المستودع
    return out


def icon():
    from PIL import Image
    img = Image.new("RGB", (512, 512), (19, 33, 63))
    logo = Image.open(os.path.join(HERE, "jadeite_logo.png")).convert("RGBA")
    logo.thumbnail((400, 400))
    img.paste(logo, ((512 - logo.width) // 2, (512 - logo.height) // 2), logo)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def main():
    want = files()
    if "--check" in sys.argv:
        bad = [n for n, data in want.items() if not os.path.exists(os.path.join(DOCS, n))
               or open(os.path.join(DOCS, n), "rb").read() != data]
        print("✘ docs/ غير محدّثة: " + "، ".join(bad) if bad else "✔ docs/ مطابقة للبرنامج")
        return 1 if bad else 0
    os.makedirs(DOCS, exist_ok=True)
    for name, data in want.items():
        with open(os.path.join(DOCS, name), "wb") as f:
            f.write(data)
    if not os.path.exists(os.path.join(DOCS, "icon-512.png")):
        with open(os.path.join(DOCS, "icon-512.png"), "wb") as f:
            f.write(icon())
    print("✔ docs/:", ", ".join(sorted(os.listdir(DOCS))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
