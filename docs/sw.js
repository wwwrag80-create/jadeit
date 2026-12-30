'use strict';
var APP='2.18.1',LAYOUT='L2181',PC='jd-pages-v1',SC='jd-static-v2',DB='jadeite',ST='outbox',KV='kv',CU='https://ttpqksvtnhoulghgovob.supabase.co',CP='sb_publishable_ymRG7rKUf-704V3j1bNwgg_b1IvlMlX',MIR='1',
PRE=self.location.pathname.replace(/\/sw\.js$/,''),MINE=/^(jd-|jadeite-)/,
DROP=['m','n','qd','miss','_','k','_direct'],downAt=0,cur={};
self.addEventListener('install',function(){self.skipWaiting()});
self.addEventListener('activate',function(e){e.waitUntil((async function(){
var pc=await caches.open(PC),old=await pc.keys();await Promise.all(old.map(async function(q){if(/[?&]v=(control|backup|locks)(&|$)/.test(q.url))return pc.delete(q);
if(!/[?&]v=/.test(q.url)){var z=await pc.match(q);if(!isPage(z))return pc.delete(q)}}));
if(MIR)try{await (await caches.open(SC)).add(new Request(PRE+'/',{cache:'reload'}))}catch(e){}
var ks=await caches.keys();await Promise.all(ks.filter(function(k){return k!==PC&&k!==SC&&MINE.test(k)}).map(function(k){return caches.delete(k)}));
await self.clients.claim();(await self.clients.matchAll()).forEach(function(c){c.postMessage({t:'app',a:APP})})})())});
function idb(){return new Promise(function(res,rej){var r=indexedDB.open(DB,2);
r.onupgradeneeded=function(){var d=r.result;if(!d.objectStoreNames.contains(ST))d.createObjectStore(ST,{keyPath:'seq',autoIncrement:true});
if(!d.objectStoreNames.contains(KV))d.createObjectStore(KV)};
r.onsuccess=function(){res(r.result)};r.onerror=function(){rej(r.error)}})}
function tx(store,mode,fn){return idb().then(function(db){return new Promise(function(res,rej){
var t=db.transaction(store,mode),q=fn(t.objectStore(store));t.oncomplete=function(){res(q?q.result:null)};
t.onerror=function(){rej(t.error)}})})}
function qAdd(it){return tx(ST,'readwrite',function(s){return s.add(it)})}
function qAll(){return tx(ST,'readonly',function(s){return s.getAll()})}
function qPut(it){return tx(ST,'readwrite',function(s){return s.put(it)})}
function qDel(seq){return tx(ST,'readwrite',function(s){return s.delete(seq)})}
function kvGet(k){return tx(KV,'readonly',function(s){return s.get(k)})}
function kvSet(k,v){return tx(KV,'readwrite',function(s){return s.put(v,k)})}
function tokOf(u){var x=new URL(u,self.location.origin),m=x.pathname.match(/\/m\/([^\/]+)\//);
return m?decodeURIComponent(m[1]):(x.searchParams.get('k')||'')}
function base(t){return PRE+'/m/'+encodeURIComponent(t)+'/'}
function norm(u){var x=new URL(u,self.location.origin),t=tokOf(u),y=new URL(base(t),x.origin);
x.searchParams.forEach(function(v,k){if(DROP.indexOf(k)<0&&v!=='')y.searchParams.append(k,v)});y.searchParams.sort();return y.toString()}
function isPage(r){return !!r&&/^text\/html/.test(r.headers.get('Content-Type')||'')}
function late(p,ms){return new Promise(function(res,rej){var t=setTimeout(function(){rej('timeout')},ms);
p.then(function(r){clearTimeout(t);res(r)},function(e){clearTimeout(t);rej(e)})})}
function mw(r){return !!(r&&r.headers&&r.headers.get('X-MW'))}
function isDown(){return downAt&&Date.now()-downAt<120000}
async function tell(m){(await self.clients.matchAll({includeUncontrolled:true})).forEach(function(c){c.postMessage(m)})}
async function save(key,r,extra){try{var h=new Headers(r.headers);h.delete('Content-Encoding');h.delete('Content-Length');
h.set('X-MW-Saved',String(Date.now()));if(extra)for(var k in extra)h.set(k,extra[k]);
var body=await r.clone().arrayBuffer(),c=await caches.open(PC);
try{await c.put(key,new Response(body,{status:200,headers:h}))}catch(e){
var ks=await c.keys(),docs=ks.filter(function(q){return /[?&](id|d|q)=/.test(q.url)});
for(var i=0;i<docs.length;i++)await c.delete(docs[i]);await c.put(key,new Response(body,{status:200,headers:h}))}}catch(e){}}
// (2.15) صفحةٌ محفوظة تطابق المطلوب: كل خيارٍ طُلب موجودٌ فيها بقيمته (الشاشة والقسم والفترة…). بلا فترةٍ مطلوبة: فترة الجهاز،
// وإلا أحدث شهرٍ لا يتجاوز اليوم — لا أعلى شهرٍ محفوظ. more: وقد تزيد بتفصيلها الافتراضي (عاملٌ أو عمليةٌ من القسم نفسه)
var SUB={c:1,w:1,kind:1,f:1};
async function find(c,u,more){var x=new URL(norm(u)),want={},t=tokOf(u);x.searchParams.forEach(function(v,k){want[k]=v});
var dev=(cur[t]&&cur[t].p)||(await kvGet('cur:'+t).catch(function(){return ''}))||'',now=new Date().toISOString().slice(0,7);
var keys=await c.keys(),best=null,bs=null;
for(var i=0;i<keys.length;i++){var y=new URL(keys[i].url),ys={},ok=y.pathname===x.pathname,extra=0;if(!ok)continue;
y.searchParams.forEach(function(v,k){ys[k]=v});
for(var k in want)if(ys[k]!==want[k]){ok=false;break}
if(ok)for(var k2 in ys)if(!(k2 in want)&&k2!=='p'){if(!more||!SUB[k2]){ok=false;break}extra++}
if(!ok||(ys.p&&!want.p&&!/^\d{4}-\d\d$/.test(ys.p)))continue;
var pr=want.p||!ys.p?0:ys.p===dev?0:ys.p<=now?1:2,sc=[extra,pr,ys.p||''];
if(!best||sc[0]<bs[0]||(sc[0]===bs[0]&&(sc[1]<bs[1]||(sc[1]===bs[1]&&(sc[1]===2?sc[2]<bs[2]:sc[2]>bs[2])))))
{best=keys[i];bs=sc}}
return best?c.match(best):null}
function page(title,body,script){return new Response('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
+'<meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title></head>'
+'<body style="font-family:Tahoma,Arial,sans-serif;text-align:center;padding:40px 16px;background:#EEF1F6;color:#13213F">'
+body+(script?'<script>'+script+'</script>':'')+'</body></html>',{status:200,headers:{'Content-Type':'text/html; charset=utf-8',
'X-MW-From':'sw'}})}
var WHY={none:'لا نسخة في السحابة لهذا الرابط، وجهاز المصنع لا يردّ — إن تغيّر الرابط فافتح الجديد',wait:'جهاز المصنع يردّ، والبرنامج يجهّز الرابط الآن — يُعاد وحده',gone:'هذا الرابط أُوقف أو تغيّر — افتح الرابط الجديد',
proxy:'الوسيط (Tailscale) يردّ بدل جهاز المصنع — البرنامج يُصلح الطريق وحده خلال دقيقتين',
net:'الجوال لا يصل إلى جهاز المصنع (مطفأ أو نائم، أو لا إنترنت)'};
function waitPage(u,why,code,near){var t=tokOf(u),b=base(t);
return page('جارٍ الاتصال','<h2>⏳ جارٍ الاتصال بجهاز المصنع</h2><p style="font-size:18px"><b>«'+esc(label(u))+'»</b> لم تُحفظ على هذا الجوال بعد</p>'
+'<p id="w" style="font-weight:700">'+(WHY[why]||WHY.net)+(code?' (رمز الرد '+code+')':'')+'</p>'
+(near&&near.length?'<div style="margin:16px 0"><p>المحفوظ على الجوال:</p>'+near.map(function(n){
return '<p><a href="'+esc(n)+'" style="font-size:17px">'+esc(label(n))+'</a></p>'}).join('')+'</div>':'')+'<p><button id="r" style="font-size:17px;padding:9px 20px">↻ إعادة المحاولة الآن</button> '
+'<a id="d" href="#" style="font-size:16px">فتح مباشرةً من الجهاز</a></p>',
"var B='"+b+"',U=location.href;function go(){location.reload()}"
+"function d(){var x=new URL(U);x.searchParams.set('_direct','1');location.href=x.toString()}"
+"document.getElementById('r').onclick=go;document.getElementById('d').onclick=function(e){e.preventDefault();d()};"
+"var pn=0;function ping(){if(++pn%6===0)return go();fetch(B+'ver',{cache:'no-store'}).then(function(r){if(r.headers.get('X-MW')&&r.ok){"
+(MIR?"r.json().then(function(j){if(j.go)location.replace(j.go+location.search)});return;":"")
+"var n=+(sessionStorage.getItem('jd_wt')||0)+1;sessionStorage.setItem('jd_wt',n);"
+"if(n>2&&navigator.serviceWorker){navigator.serviceWorker.getRegistrations().then(function(a){a.forEach(function(g){g.unregister()});"
+"sessionStorage.removeItem('jd_wt');d()})}else go()}else if(r.headers.get('X-MW-Gone')){document.getElementById('w').textContent='"+WHY.gone+"'}"
+"}).catch(function(){})}setInterval(ping,3000);addEventListener('online',ping);")}
function lockedPage(u){var b=base(tokOf(u));return page('لوحة مقفلة','<h2>🔒 هذه اللوحة مقفلة، يرجى إدخال الرمز</h2>'
+'<p>يُدخل الرمز حين يتصل جهاز المصنع</p><p><a href="'+b+'">🏠 الرئيسية</a></p>')}
async function wipe(){mm={};var ks=await caches.keys();await Promise.all(ks.filter(function(k){return MINE.test(k)}).map(function(k){return caches.delete(k)}));
try{await tx(ST,'readwrite',function(s){return s.clear()});await tx(KV,'readwrite',function(s){return s.clear()})}catch(e){}
tell({t:'wiped'})}
function locked(hit){var u=+(hit.headers.get('X-MW-Until')||0);return hit.headers.get('X-MW-Lock')&&u&&u*1000<Date.now()}
// (2.18.1) وقت الصفحة المحفوظة وقتُ آخر مرةٍ طابقت فيها الجهاز لا وقت رسمها، وبصمتها بصمتها حينها (كانت تبقى على القديم فتعيد التحميل كل
// ٤ ثوانٍ وتعرض وقتاً قديماً). وكل الصفحات التي طابقت آخر بصمةٍ للجهاز وقتها واحد: وقت آخر جوابٍ منه (lv). ولا تقول «مباشر» حتى يردّ الجهاز
var mm={};
async function mapOf(t){return mm[t]||(mm[t]=(await kvGet('map:'+t))||{})}
function mapSave(t,m){mm[t]=m;return kvSet('map:'+t,m)}
async function fromCache(hit,t,key,ok){var h=new Headers(hit.headers),b=hit.body;h.set('X-MW-From','cache');
if(isPage(hit)){b=await hit.text();var st=cur[t]||{},m=((await mapOf(t).catch(function(){return {}}))||{})[key]||{},lv=(await kvGet('lv:'+t).catch(function(){return null}))||{},
g=(b.match(/data-gen="([^"]*)"/)||[])[1]||'',v='';
if(ok&&st.v){v=st.v;if(st.at>g)g=st.at}
else if(m.f&&m.f===hit.headers.get('X-MW-F')){v=m.v||'';if(m.k>g)g=m.k;if(v&&v===lv.v&&lv.at>g)g=lv.at}
b=b.replace(/data-gen="[^"]*"/,'data-gen="'+g+'"').replace(/<b>●<\/b> مباشر · [\d: -]*/,'● '+g).replace('<html ','<html data-cached="1" ');
if(v)b=b.replace(/data-sig="[^"]*"/,'data-sig="'+v+'"')}
return new Response(b,{status:200,headers:h})}
// صفحةٌ بلا فترةٍ في عنوانها (الرئيسية…) = صفحة فترة العمل نفسها: هي التي تُحدَّث في الخلفية، لا نسختها من آخر زيارة
async function listed(t,u,key){var m=await mapOf(t).catch(function(){return {}}),x=new URL(key),q=x.searchParams;if(m[key]||q.get('p')||q.get('id')||q.get('d')||q.get('q'))return key;
var p=(cur[t]&&cur[t].p)||(await kvGet('cur:'+t).catch(function(){return ''}));if(!p)return key;q.set('p',p);q.sort();return m[x.toString()]?x.toString():key}
// هل الصفحة المعروضة في النسخة السحابية كما هي؟ (فوقتها وقت النسخة)
async function inCloud(t,u){if(!u)return false;var k=await listed(t,u,norm(u)),m=(await mapOf(t))[k],h=await (await caches.open(PC)).match(k);return !!(m&&m.c&&h&&h.headers.get('X-MW-F')===m.f)}
// آخر رصيدٍ وصل (من الجهاز أو السحابة): شريط الأرصدة في كل اللوحات برقمٍ واحد
async function balSave(t,b,at){if(!b)return;var o=await kvGet('bal:'+t);if(!o||at>=o.at)await kvSet('bal:'+t,Object.assign({},b,{at:at}))}
// (2.18) الأقرب المحفوظ لصفحةٍ لم تُحفظ بعينها: قسمٌ أو بحثٌ في «العمليات» ← صفحة عمليات فترتها تُرشَّح على الجوال (data-sub)،
// ونوعٌ في الخزينة ← تفصيلها، وتعديل فاتورةٍ ← صورتها
async function near(c,u,v){var y=new URL(u),q=y.searchParams,h=null;
if(v==='recent'&&!q.get('id')){var had=0;['c','w','s','o'].forEach(function(k){if(q.get(k))had=1;q.delete(k)});if(!had)return null;
h=await find(c,y.toString(),false);                 // فترتها بعينها أو لا شيء: لا تُعرض فترةٌ مكان غيرها
return h&&new Response((await h.text()).replace('<html ','<html data-sub="1" '),{status:200,headers:h.headers})}
if(v==='bal'&&q.get('kind')){q.delete('kind');return find(c,y.toString(),false)}
if((v==='sedit'||v==='recent')&&q.get('id')){var d=q.get('id');y=new URL(base(tokOf(u)),y.origin);y.searchParams.set('v','set');y.searchParams.set('d',d);
return c.match(norm(y.toString()))}
return null}
async function saved(c,u,key,nav,v){var h=await c.match(key);if(h&&nav&&!isPage(h)){await c.delete(key);h=null}
return h||(nav?await find(c,u,false):null)}
async function pageFetch(req,ev){var u=req.url,own=norm(u),key=own,c=await caches.open(PC),nav=req.mode==='navigate',t=tokOf(u),
v=new URL(u).searchParams.get('v')||'',direct=new URL(u).searchParams.get('_direct');if(nav&&!direct)key=await listed(t,u,own);
var hit=direct?null:await saved(c,u,key,nav,v),alt=hit||direct||!nav?null:await find(c,u,true);
var st=cur[t]||{};
if(MIR){if(hit||alt){ev.waitUntil(cloudSync(t));return fromCache(hit||alt,t,key)}
try{await late(cloudSync(t),25000)}catch(e){}
if(nav)key=await listed(t,u,own);hit=await saved(c,u,key,nav,v)||(nav?await find(c,u,true)||await near(c,u,v):null);
return hit?fromCache(hit,t,key):nav?waitPage(u,cInfo[t]===null&&self.navigator.onLine!==false?'none':'net',0,await others(c,u)):new Response('',{status:504,headers:{'X-MW-From':'sw'}})}
if(hit&&!locked(hit)&&!direct&&!/[?&](m|qd)=/.test(u)&&((st.v&&hit.headers.get('X-MW-V')===st.v)||(st.f&&st.f[key]&&hit.headers.get('X-MW-F')===st.f[key])))
return fromCache(hit,t,key,!downAt);
var why='net',code=0;
var p=fetch(req).then(function(r){if(!mw(r)){downAt=Date.now();why='proxy';code=r.status;throw 'proxy'}
if(r.headers.get('X-MW-Gone')){why='gone';ev.waitUntil(wipe());return r}
if(r.headers.get('X-MW-Wait')){why='wait';throw 'wait'}
downAt=r.status>=500?Date.now():0;if(r.status>=500){why='wait';throw 'busy'}
if(r.status===200&&r.type==='basic'&&r.headers.get('X-MW-Offline')!=='no'&&!direct)ev.waitUntil(save(own,r,{'X-MW-F':(st.f&&st.f[own])||''}));
return r},function(e){if(why==='net')downAt=Date.now();throw e});
p.catch(function(){});
// (2.18) عُرف قبل لحظات أن الجهاز لا يردّ: المحفوظ يُفتح فوراً بلا انتظار، والجهاز يُسأل في الخلفية
if(nav&&(hit||alt)&&!locked(hit||alt)&&downAt&&Date.now()-downAt<30000){ev.waitUntil(cloudSync(t));return fromCache(hit||alt,t,key)}
// والجهاز يردّ وعنده أحدث من المحفوظ: يُنتظر الجديد قليلاً بدل عرض القديم ثم تبديله
var ms=nav?(hit?(st.v&&!downAt?4500:2000):9000):((v==='data')?60000:9000);if(nav&&(hit||alt)&&isDown())ms=1500;
try{return await late(p,ms)}catch(e){
if(!hit)hit=alt;
if(hit){if(e!=='timeout')ev.waitUntil(cloudSync(t));return locked(hit)?lockedPage(u):fromCache(hit,t,key)}
if(e==='timeout'&&!isDown()){try{return await late(p,25000)}catch(_){}}
if(why==='gone')return waitPage(u,'gone');
if(nav&&v&&NAMES[v]===undefined){var z=new URL(u);z.searchParams.delete('v');hit=await find(c,z.toString(),false);if(hit)return fromCache(hit,t,key)}
try{await late(cloudSync(t),20000)}catch(_){}
if(nav)key=await listed(t,u,own);hit=await saved(c,u,key,nav,v)||(nav?await find(c,u,true)||await near(c,u,v):null);
if(hit)return locked(hit)?lockedPage(u):fromCache(hit,t,key);
if(!nav)return new Response('',{status:504,headers:{'X-MW-From':'sw'}});
if(v==='recent'&&/[?&]id=/.test(u)||v==='sedit')return page('تعديل','<h2>✎ تعديل هذا المستند يحتاج جهاز المصنع</h2>'
+'<p><a href="'+base(t)+'" onclick="if(history.length>1){history.back();return false}" style="font-size:18px">↩ رجوع</a></p>');
return waitPage(u,why,code,await others(c,u))}}
// صفحةٌ لم تُحفظ والجهاز لا يردّ: يُقال ما هي بالاسم، وتُعرض روابط المحفوظ القريب منها بأسمائها — لا تُعرض غيرها مكانها
var NAMES={stages:'مراحل التصنيع',khayas:'صناديق الخياس',sales:'المبيعات',inbound:'الوارد',factory:'صناديق المصنع',losses:'شاشة الخسائر',
add:'إضافة عملية',recent:'العمليات',set:'رقم تشغيل / فاتورة',book:'الكشوف',bal:'الرصيد',sedit:'تعديل فاتورة',data:'البيانات',fill:'',sig:'',_list:'',
manifest:''};
function esc(x){return String(x).replace(/[&<>"']/g,function(m){return '&#'+m.charCodeAt(0)+';'})}
function label(u){var q=new URL(u,self.location.origin).searchParams,a=[NAMES[q.get('v')||'']||'الرئيسية'];
['c','w','kind','p'].forEach(function(k){if(q.get(k)&&q.get('v')!=='add')a.push(q.get(k))});if(q.get('v')==='add'&&q.get('p'))a.push(q.get('p'));return a.join(' — ')}
async function others(c,u){var x=new URL(norm(u)),q=x.searchParams,keys=await c.keys(),out=[],t=tokOf(u),
dev=(cur[t]&&cur[t].p)||(await kvGet('cur:'+t).catch(function(){return ''}))||'';
keys.forEach(function(k){var y=new URL(k.url),z=y.searchParams;if(y.pathname!==x.pathname||z.get('id')||z.get('d')||z.get('q')||z.get('v')==='data')return;
var s=0;if((z.get('v')||'')===(q.get('v')||''))s+=4;else if(z.get('v'))return;
if(q.get('p')&&z.get('p')===q.get('p'))s+=2;if(q.get('c')&&z.get('c')===q.get('c'))s+=2;
if(dev&&z.get('p')===dev)s+=1;['c','w','kind','f'].forEach(function(e){if(z.get(e)&&!q.get(e))s-=.3});out.push([s,z.get('p')||'',k.url])});
out.sort(function(a,b){return b[0]-a[0]||(a[1]<b[1]?1:-1)});return out.slice(0,4).map(function(o){return o[2]})}
// (2.18) الخطوط والأيقونة والشعار: بعنوانها الكامل وفي مخزنها — كانت تُحفظ بعنوان الرئيسية فتفتح الرئيسية خطاً أو صورةً والجهاز لا يردّ
function skey(u){var x=new URL(u);return x.origin+x.pathname}
async function staticFetch(req){var c=await caches.open(SC),k=skey(req.url),hit=await c.match(k),m;if(hit)return hit;
if(MIR){m=k.match(/\/font\/(\d+)$/);if(/\/logo-/.test(k))return new Response('',{status:404});
k=PRE+(m?'/font-'+m[1]+'.ttf':'/icon-512.png')}
var r=await fetch(MIR?k:req);if(r.ok&&(MIR||mw(r)))try{await c.put(skey(req.url),r.clone())}catch(e){}return r}
// ══ (2.18) النسخة السحابية: الجهاز لا يردّ ← تُنزَّل آخر نسخةٍ رفعها (كل ٥ دقائق)، ما تغيّر منها وحده، وتُفكّ هنا بمفتاحٍ من الرابط نفسه ══
var ckey={},cInfo={},cRun={},cAt={};
function hex(b){return Array.prototype.map.call(new Uint8Array(b),function(x){return ('0'+x.toString(16)).slice(-2)}).join('')}
async function link(t){if(!MIR)return {h:self.location.hostname,k:t};return kvGet('mk:'+t)}
async function keys(t){if(ckey[t])return ckey[t];var l=await link(t);if(!l)return null;var e=new TextEncoder(),h=l.h.split(':')[0].toLowerCase(),
H=hex(await crypto.subtle.digest('SHA-256',e.encode(l.k))),b=await crypto.subtle.importKey('raw',e.encode(H),{name:'HMAC',hash:'SHA-256'},false,['sign']);
var id=hex(await crypto.subtle.sign('HMAC',b,e.encode('jd-copy-id|'+h))),ek=await crypto.subtle.sign('HMAC',b,e.encode('jd-copy-key|'+h));
return ckey[t]={id:id,key:await crypto.subtle.importKey('raw',ek,'AES-GCM',false,['decrypt'])}}
// فكّ الضغط: بالمتصفح نفسه، وإلا (آيفون أقدم من 16.4) هنا
function inflate(s){var p=0,bb=0,bn=0,o=new Uint8Array(s.length*6),n=0;
function room(k){if(n+k>o.length){var z=new Uint8Array(Math.max(o.length*2,n+k));z.set(o);o=z}}
function bits(k){while(bn<k){bb|=s[p++]<<bn;bn+=8}var v=bb&((1<<k)-1);bb>>>=k;bn-=k;return v}
function tree(l){var c=new Uint16Array(16),f=new Uint16Array(16),i,y=new Uint16Array(l.length);for(i=0;i<l.length;i++)c[l[i]]++;c[0]=0;
for(i=1;i<16;i++)f[i]=f[i-1]+c[i-1];for(i=0;i<l.length;i++)if(l[i])y[f[l[i]]++]=i;return {c:c,y:y}}
function sym(t){var code=0,first=0,idx=0;for(var l=1;l<16;l++){code|=bits(1);var k=t.c[l];if(code-k<first)return t.y[idx+(code-first)];idx+=k;first+=k;first<<=1;code<<=1}throw 'z'}
var LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],
DB2=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],
DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13],OR=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
var g=s[3];p=10;if(g&4)p+=2+(s[p]|s[p+1]<<8);if(g&8)while(s[p++]);if(g&16)while(s[p++]);if(g&2)p+=2;
for(var last=0;!last;){last=bits(1);var ty=bits(2),i,lt,dt;if(ty===0){bb=0;bn=0;var len=s[p]|s[p+1]<<8;p+=4;room(len);o.set(s.subarray(p,p+len),n);n+=len;p+=len;continue}
if(ty===1){var a=new Uint8Array(288);for(i=0;i<288;i++)a[i]=i<144?8:i<256?9:i<280?7:8;lt=tree(a);dt=tree(new Uint8Array(30).fill(5))}
else{var hl=bits(5)+257,hd=bits(5)+1,hc=bits(4)+4,cl=new Uint8Array(19);for(i=0;i<hc;i++)cl[OR[i]]=bits(3);var ct=tree(cl),al=new Uint8Array(hl+hd);
for(i=0;i<hl+hd;){var y=sym(ct),r=0,v=0;if(y<16){al[i++]=y;continue}if(y===16){v=al[i-1];r=3+bits(2)}else if(y===17)r=3+bits(3);else r=11+bits(7);while(r--)al[i++]=v}
lt=tree(al.subarray(0,hl));dt=tree(al.subarray(hl))}
for(;;){var x=sym(lt);if(x===256)break;if(x<256){room(1);o[n++]=x;continue}x-=257;var L=LB[x]+bits(LE[x]),d=sym(dt),D=DB2[d]+bits(DE[d]);room(L);for(i=0;i<L;i++,n++)o[n]=o[n-D]}}
return o.subarray(0,n)}
async function gunzip(b){if(self.DecompressionStream)return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
return new TextDecoder().decode(inflate(b))}
function unb64(x){var s=atob(x),a=new Uint8Array(s.length);for(var i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return a}
var CSP="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; font-src 'self'; worker-src 'self'; img-src 'self' data:; form-action 'self'; base-uri 'none'",HIDE='<style>form[method=post],.home a[href*="v=add"],nav a[href*="v=add"],a[href*="v=sedit"]{display:none!important}</style>';
async function openPart(t,k,p){var raw=unb64(p.d),e=new TextEncoder();
return JSON.parse(await gunzip(new Uint8Array(await crypto.subtle.decrypt({name:'AES-GCM',iv:raw.slice(0,12),additionalData:e.encode(p.n)},k.key,raw.slice(12)))))}
async function putPart(t,P,X,age,c,map){var b=base(t),n=0,cs=(await kvGet('cs:'+t))||'',now=Date.now();
for(var i=0;i<P.pages.length;i++){var g=P.pages[i],key=norm(b+(g.q?'?'+g.q:'')),m=map[key],old=await c.match(key);
if(m&&old&&(m.f===g.f||'c.'+m.f===g.f)){m.c=1;continue}
if(old&&now-(+old.headers.get('X-MW-Saved')||0)<age*1000&&(isPage(old)||/v=data/.test(g.q)))continue;
var h=g.b;if(g.j!==1){(X.s||[]).forEach(function(z){h=h.split(z[0]).join(z[1])});
h=h.split('/jadeite/m/__JDK__').join(PRE+'/m/'+encodeURIComponent(t)).split('__JDK__').join(t).split('__JDC__').join(cs);
if(MIR)h=h.replace('<html ','<html data-mir="1" ').replace(/<link rel="manifest"[^>]*>/,'').replace('</head>',HIDE+'</head>')}
try{await c.put(key,new Response(h,{status:200,headers:{'Content-Type':g.j===1?'application/json; charset=utf-8':'text/html; charset=utf-8','Content-Security-Policy':CSP,
'X-MW':'1','X-MW-F':g.f,'X-MW-Saved':String(now-age*1000),'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}}))}catch(e){if(/[?&](d|q)=/.test('?'+g.q))continue;throw e}map[key]={f:g.f,t:now,c:1};n++}
return n}
async function forget(t){var c=await caches.open(PC),q=await c.keys(),b=base(t);for(var i=0;i<q.length;i++)if(new URL(q[i].url).pathname===b)await c.delete(q[i]);
var k=await tx(KV,'readonly',function(s){return s.getAllKeys()});delete mm[t];for(i=0;i<k.length;i++)if(String(k[i]).slice(-t.length-1)===':'+t&&k[i]!=='mk:'+t)await tx(KV,'readwrite',function(s){return s.delete(k[i])});
tell({t:'gone',k:t})}
async function cloudOnce(t){if(!CU)return null;var k=await keys(t);if(!k)return null;var hk='ch:'+LAYOUT+':'+t,have=(await kvGet(hk))||{},c=await caches.open(PC),map=await mapOf(t),
X=(await kvGet('cx:'+t))||{},n=0,j=null;
for(var turn=0;turn<20;turn++){var r=await late(fetch(CU+'/rest/v1/rpc/link_copy_get',{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store',
headers:{apikey:CP,'Content-Type':'application/json'},body:JSON.stringify({p_rid:k.id,p_have:have})}),30000);
if(!r.ok)throw 'cloud '+r.status;j=await r.json();if(!j){if(MIR&&Object.keys(have).length)await forget(t);return cInfo[t]=null}
for(var i=0;i<j.parts.length;i++){var p=j.parts[i],P=await openPart(t,k,p);
if(p.n==='x'){X=P;await kvSet('cx:'+t,P);var sc=await caches.open(SC);for(var f in P.files||{})await sc.put(self.location.origin+base(t)+f,
new Response(unb64(P.files[f]),{status:200,headers:{'Content-Type':'image/png'}}))}
else{n+=await putPart(t,P,X,Math.max(0,j.now-p.s),c,map);if(P.cur)await kvSet('cur:'+t,P.cur);if(P.b)await balSave(t,P.b,Date.now()-Math.max(0,j.now-p.s)*1000)}
have[p.n]=p.f;await mapSave(t,map);await kvSet(hk,have)}
if(!j.more)break}
for(var z in have)if(j.keep.indexOf(z)<0)delete have[z];await kvSet(hk,have);
var info=cInfo[t]={at:Date.now()-(j.now-j.at)*1000,bytes:j.bytes,db:j.db};await kvSet('ci:'+t,info);
tell({t:'cloud',k:t,i:info,n:n});return info}
function cloudSync(t){if(cRun[t])return cRun[t];if(cAt[t]&&Date.now()-cAt[t]<8000)return Promise.resolve(cInfo[t]||null);
return cRun[t]=cloudOnce(t).then(function(x){cAt[t]=Date.now();return x},function(){cAt[t]=Date.now();return cInfo[t]||null}).finally(function(){cRun[t]=null})}
// الرابط الدائم (صفحةٌ على الإنترنت بلا بيانات): «/ver» يسأل جهاز المصنع نفسه — يردّ فينتقل الرابط إليه مباشرةً
async function goLive(t){try{var l=await link(t),o=(/^(127\.0\.0\.1|localhost)(:|$)/.test(l.h)?'http://':'https://')+l.h+'/jadeite/m/'+encodeURIComponent(l.k)+'/',
r=await late(fetch(o+'ver',{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'}),6000);
if(r.ok&&(await r.json()).v)return new Response(JSON.stringify({go:o}),{headers:{'Content-Type':'application/json','X-MW':'1'}})}catch(e){}
return new Response('{}',{status:504})}
var LABEL={add:'عملية جديدة',je_save:'قيد يومي',inb_save:'وارد',rec_save:'استرجاع',mach_save:'مكينة',move_save:'تعديل حركة',
move_del:'حذف حركة',any_del:'حذف عملية',sale_save:'تعديل فاتورة'};
async function post(req){var body=await req.clone().text();
try{var r=await late(fetch(req),20000);if(mw(r)&&r.status<500){cur[tokOf(req.url)]={};return r}throw 'down'}
catch(e){var p=new URLSearchParams(body),a=p.get('a')||'',x=new URL(req.url);
await qAdd({url:req.url,body:body,ts:Date.now(),uid:p.get('n')||'',label:(LABEL[a]||a)+(p.get('f')?' · '+p.get('f'):'')
+(p.get('date')?' · '+p.get('date'):'')+(p.get('note')?' · '+p.get('note'):''),sets:(p.get('_sets')||'').split(',').filter(Boolean),
sale:p.get('f')==='sale'});
try{await self.registration.sync.register('mw-out')}catch(_){}
var back=new URL(base(tokOf(req.url)),self.location.origin);
['v','p','f','op','kind','q','id','c','w','s','o'].forEach(function(k){var v=p.get(k)||x.searchParams.get(k);
if(v)back.searchParams.set(k,v)});back.searchParams.set('qd','1');tell({t:'queue'});return Response.redirect(back.toString(),303)}}
var flushing=null;
function flush(){if(flushing)return flushing;flushing=(async function(){var out=[],items=await qAll(),state='ok';
for(var i=0;i<items.length;i++){var it=items[i];if(it.rej)continue;var r;
try{r=await late(fetch(it.url||'/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},
body:it.body+'&_q=1',credentials:'same-origin'}),45000)}catch(e){state='down';break}
if(!mw(r)||r.status>=500){state='down';break}
if(r.status===401){state='auth';break}
if(r.status===403||r.status===404){it.rej=r.headers.get('X-MW-Reject')==='csrf'?'انتهت صلاحية النموذج — أعد تسجيلها'
:(r.headers.get('X-MW-Gone')?'الرابط تغيّر':'رُفضت');await qPut(it);out.push({ok:false,lines:[it.rej],label:it.label});continue}
var j=null;try{j=await r.json()}catch(e){}
if(j&&j.ok){await qDel(it.seq);out.push({ok:true,dup:!!j.dup,lines:j.lines||[],label:it.label})}
else{it.rej=(j&&j.lines&&j.lines[0])||'رُفضت';await qPut(it);out.push({ok:false,lines:[it.rej],label:it.label})}}
var left=(await qAll()).length;tell({t:'flushed',r:out,state:state,left:left});return {r:out,state:state,left:left}})()
.finally(function(){flushing=null});return flushing}
var syncing=null,again=false;
var forceNext=false;
async function bgSync(t,force){if(!t)return;if(force)forceNext=true;if(syncing){again=true;return syncing}
syncing=(async function(){try{do{again=false;var f=forceNext;forceNext=false;await syncOnce(t,f)}while(again)}finally{syncing=null}})();
return syncing}
var PACK=8;
async function syncOnce(t,force){var b=base(t),r;
if(MIR)return cloudSync(t);
try{r=await late(fetch(b+'offline/list',{cache:'no-store',credentials:'same-origin'}),90000)}catch(e){return cloudSync(t)}
if(!mw(r))return cloudSync(t);if(!r.ok)return;var L=await r.json(),map=await mapOf(t),now=Date.now(),c=await caches.open(PC);await balSave(t,L.b,now);if(L.t)await kvSet('lv:'+t,{v:L.v,at:L.t});
if(L.cs)await kvSet('cs:'+t,L.cs);if(L.cur)await kvSet('cur:'+t,L.cur);
cur[t]={v:L.v,f:{},p:L.cur||'',at:L.t||(cur[t]||{}).at||''};
(async function(){for(var q=0;q<(L.st||[]).length;q++)try{await staticFetch(new Request(b+L.st[q],{credentials:'same-origin'}))}catch(e){}})();var todo=[],due=0,n1=0,d1=0;
L.pages.forEach(function(p){var key=norm(p.u),m=map[key],t1=(p.t||1)===1;cur[t].f[key]=p.f;if(t1)n1++;
if(m&&m.f===p.f){m.k=L.t;m.v=L.v}
if(m&&(m.f===p.f||(!force&&now-m.t<p.r*1000))){if(t1)d1++;if(m.f!==p.f)due=due?Math.min(due,m.t+p.r*1000):m.t+p.r*1000;return}
todo.push(p)});
function prog(end){tell({t:'prog',n:d1,of:n1||1,end:end?1:0})}
prog(d1>=n1);var fails=0;
while(todo.length&&fails<5){var ps=todo.slice(0,PACK),body=new URLSearchParams(),pk=null;body.set('_cs',L.cs);
ps.forEach(function(p){body.append('u',p.u)});
try{var x=await late(fetch(b+'offline/pack',{method:'POST',body:body,credentials:'same-origin',
headers:{'Content-Type':'application/x-www-form-urlencoded'}}),90000);if(x.ok&&mw(x))pk=await x.json()}catch(e){}
if(!pk||!pk.pages||!pk.pages.length){fails++;await new Promise(function(z){setTimeout(z,4000)});continue}
fails=0;var got={};
for(var k=0;k<pk.pages.length;k++){var g=pk.pages[k],key=norm(g.u),f=cur[t].f[key]||'';got[g.u]=1;
if(g.s===200&&(g.h['X-MW-Offline']||'')!=='no'){var h=Object.assign({},g.h,{'X-MW-F':f,'X-MW-Saved':String(Date.now())});
try{await c.put(key,new Response(g.b,{status:200,headers:h}))}catch(e){var ks=await c.keys();
for(var z=0;z<ks.length;z++)if(/[?&](id|d|q)=/.test(ks[z].url))await c.delete(ks[z]);try{await c.put(key,new Response(g.b,{status:200,headers:h}))}catch(_){}}}
map[key]={f:f,t:Date.now(),k:L.t,v:L.v}}
ps.forEach(function(p){if(got[p.u]&&(p.t||1)===1)d1++});
todo=ps.filter(function(p){return !got[p.u]}).concat(todo.slice(ps.length));
await mapSave(t,map);prog(d1>=n1);await new Promise(function(z){setTimeout(z,250)})}
var ok=!todo.length;await mapSave(t,map);await kvSet('sv:'+t,{v:L.v,ok:ok,t:Date.now(),due:due});prog(d1>=n1)}
async function needSync(t,v){var sv=await kvGet('sv:'+t);if(!sv)return true;var now=Date.now();
return sv.v!==v||!sv.ok||(sv.due&&now>=sv.due)||now-sv.t>30*60000}
self.addEventListener('sync',function(e){if(e.tag==='mw-out')e.waitUntil(flush().then(function(x){if(x.state==='down')throw 'retry'}))});
self.addEventListener('periodicsync',function(e){if(e.tag==='mw-pages')e.waitUntil((async function(){await flush();
var ks=await caches.open(PC).then(function(c){return c.keys()}),ts={};ks.forEach(function(q){var t=tokOf(q.url);if(t)ts[t]=1});
for(var t in ts)await bgSync(t,true)})())});
self.addEventListener('message',function(e){var d=e.data||{},port=e.ports&&e.ports[0],job;
if(d.t==='flush')job=flush();
else if(d.t==='list')job=qAll().then(function(a){return {items:a.map(function(x){return {seq:x.seq,label:x.label,rej:x.rej||'',
sets:x.rej?[]:(x.sets||[])}})}});
else if(d.t==='drop')job=qDel(d.seq).then(function(){return {ok:1}});
else if(d.t==='sync')job=(d.v?needSync(d.k,d.v):Promise.resolve(true)).then(function(go){return go?bgSync(d.k):null}).then(function(){return {ok:1}});
else if(d.t==='ver'){cur[d.k]=cur[d.k]||{};if(cur[d.k].v!==d.v)cur[d.k].f=null;cur[d.k].v=d.v;cur[d.k].at=d.at||'';job=Promise.all([balSave(d.k,d.b,Date.now()),d.at?kvSet('lv:'+d.k,{v:d.v,at:d.at}):null]).then(function(){return {ok:1}})}
else if(d.t==='cloud')job=(d.now?kvGet('ci:'+d.k):cloudSync(d.k)).then(async function(i){return {i:i||null,b:(await kvGet('bal:'+d.k))||null,c:await inCloud(d.k,d.u).catch(function(){return false})}});
else if(d.t==='mk')job=crypto.subtle.digest('SHA-256',new TextEncoder().encode(d.h+'/'+d.key)).then(function(x){var t=hex(x).slice(0,12);
return kvSet('mk:'+t,{h:d.h,k:d.key}).then(function(){return {tag:t}})});
else if(d.t==='wipe')job=wipe().then(function(){return {ok:1}});
else if(d.t==='sv')job=Promise.all([kvGet('sv:'+d.k),caches.open(PC).then(function(c){return c.keys()})]).then(function(a){
return {sv:a[0]||null,n:a[1].length}});
else job=Promise.resolve(null);
e.waitUntil(job.then(function(x){if(port)port.postMessage(x)},function(){if(port)port.postMessage(null)}))});
// (2.13.2) بلا إشعاراتٍ نهائياً: لا «إشارة إيقاظ» ولا إشعار — الرابط يتحدث وهو مفتوح، ويُنزَّل في الخلفية بالمزامنة الدورية
self.addEventListener('fetch',function(e){var req=e.request,u=new URL(req.url);
if(MIR&&u.origin===self.location.origin&&req.mode==='navigate'&&(u.pathname===PRE+'/'||u.pathname===PRE+'/index.html')){
e.respondWith(late(fetch(req),4000).catch(async function(){return (await (await caches.open(SC)).match(PRE+'/'))||Response.error()}));return}
if(u.origin!==self.location.origin||/\/sw\.js$/.test(u.pathname)||u.pathname.indexOf(PRE+'/m/')!==0&&!u.searchParams.get('k'))return;
if(req.method==='POST'){if(MIR)return;if(/\/offline\/pack$|\/login$|\/unlock$|\/push\/sub$/.test(u.pathname))return;e.respondWith(post(req));return}
if(req.method!=='GET')return;var sub=u.pathname.replace(/^.*?\/m\/[^\/]+/,'');
if(MIR&&sub==='/ver'){e.respondWith(goLive(tokOf(req.url)));return}
if(sub==='/ver'||sub==='/offline/list'||sub==='/push/key'||u.searchParams.get('v')==='sig')return;
if(/^\/(font\/|icon-|manifest|logo-)/.test(sub)){e.respondWith(staticFetch(req));return}
e.respondWith(pageFetch(req,e))});