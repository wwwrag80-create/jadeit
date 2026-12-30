// كل لوحةٍ وقسمٍ على الجوال: ما الوقت الذي تعرضه، وهل تقول «مباشر»؟ (يقوده e2e/all_ops/linktime.py)
const { [process.env.BROWSER || 'chromium']: engine, devices } = require('playwright'); const rl = require('readline').createInterface({ input: process.stdin });
const [,, BASE, CUR, PREV] = process.argv, waitl = []; rl.on('line', l => { const w = waitl.shift(); if (w) w(l) });
const py = c => new Promise(r => { waitl.push(r); console.log('@@' + c) }), wait = ms => new Promise(r => setTimeout(r, ms)), ok = (c, m) => console.log((c ? '✔ ' : '✘ ') + m);
(async () => {
  const b = await engine.launch(), ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ar' }), page = await ctx.newPage(); let navs = 0; page.on('framenavigated', f => { if (f === page.mainFrame()) navs++ });
  const see = () => page.evaluate(() => ({ h: (document.querySelector('header .live') || {}).innerText || '', b: [...document.querySelectorAll('.bal[data-m] b')].map(x => x.textContent).join('|'), m: (document.querySelector('.bal') || { dataset: {} }).dataset.m })).catch(() => ({ h: '?', b: '', m: '' }));
  const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (await f()) return Date.now() - t; await wait(60) } return -1 };
  const name = u => decodeURIComponent(u.replace(/^\?/, '').replace(/(^|&)(v|p|c|w|kind|q|d|id)=/g, ' ').replace(/\+/g, ' ')).trim() || 'الرئيسية';
  const synced = async () => { const v = await py('sig'); return until(async () => page.evaluate(v => new Promise(r => { const c = navigator.serviceWorker.controller; if (!c) return r(false); const ch = new MessageChannel(); ch.port1.onmessage = e => r(!!(e.data && e.data.sv && e.data.sv.ok && e.data.sv.v === v)); c.postMessage({ t: 'sv', k: location.pathname.match(/\/m\/([^/]+)/)[1] }, [ch.port2]) }), v).catch(() => false), 60000) };
  await page.goto(BASE); await wait(1200); await page.goto(BASE); ok(await synced() >= 0, 'الجوال حفظ كل الصفحات');
  // كل ما يُضغط من صفحات الشهرين: اللوحات وأقسامها وعمالها وأنواعها، وصور الفواتير وأرقام التشغيل وصفحات التعديل
  const all = [...new Set((await page.evaluate(async () => (await (await caches.open('jd-pages-v1')).keys()).map(r => new URL(r.url).search))).filter(u => !/v=data/.test(u)))].filter(u => !/id=/.test(u) || Math.random() < .2);
  const tour = async (title, good, ms) => { const bad = [], seen = new Set(); let worst = 0; for (const u of all) { await page.goto(BASE + u); let s; const d = await until(async () => { s = await see(); return good(s) }, ms); if (d < 0) bad.push(name(u) + ' ⇐ ' + s.h + ' ' + s.b); worst = Math.max(worst, d); seen.add(s.h) } ok(!bad.length, `${title}: ${all.length} صفحة، أبطأ وصولٍ ${worst}ms، ${[...seen].slice(0, 3).join(' ، ')}` + (bad.length ? ` ✘ ${bad.length}: ` + bad.slice(0, 6).join(' ‖ ') : '')) };
  const two = n => String(n).padStart(2, '0'), f = d => `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`;
  // ساعة المصنع الآن (الجولة تأخذ دقائق): الدقيقة الجارية أو التي قبلها
  let zero = 0; const mins = async t => { const at = Date.now(), base = new Date(t.replace(' ', 'T') + ':00').getTime(); zero = base - at; return null }, close = h => /مباشر/.test(h) && [0, 60000, -60000].some(k => h.includes(f(new Date(Date.now() + zero + k))));
  let t = await py('clock 37'), bal = await py('bal'); await mins(t); await tour('لم يتغيّر شيء منذ 37 دقيقة، وكل صفحة «مباشر» بوقت المصنع الآن', s => close(s.h), 3000);
  await page.goto(BASE); await py('add'); await wait(1500); ok(await synced() >= 0, 'حركةٌ جديدة: نُزّل ما تغيّر'); t = await py('clock 23'); bal = await py('bal'); await mins(t);
  await tour('بعد الحركة: كل صفحة «مباشر» بوقت المصنع، ورصيد الفترة واحد', s => close(s.h) && (s.m !== CUR || s.b === bal), 3000);
  for (const u of ['?p=' + PREV + '&v=khayas', '?v=set', '?p=' + PREV + '&v=sales', '?v=book']) { await page.goto(BASE + u); await wait(1500); navs = 0; await wait(6500); ok(navs === 0, `«${name(u)}» مفتوحةٌ ثابتة بلا إعادة تحميلٍ متكررة (${navs})`) }
  // الآيفون يوقف «عامل الخدمة» بعد ثوانٍ: يصحو ولا يذكر شيئاً — الصفحة التي لم تتغيّر تُفتح مرةً واحدة وتقول «مباشر»
  if ((process.env.BROWSER || 'chromium') === 'chromium') { const cdp = await ctx.newCDPSession(page); await cdp.send('ServiceWorker.enable'); const twice = []; for (const u of all.filter(x => x.includes('p=' + PREV)).slice(0, 12)) { await page.goto('about:blank'); await cdp.send('ServiceWorker.stopAllWorkers'); navs = 0; await page.goto(BASE + u); const d = await until(async () => /مباشر/.test((await see()).h), 4000); await wait(900); if (navs > 1 || d < 0) twice.push(name(u) + ' ' + navs + ' ' + d) } ok(!twice.length, 'والعامل متوقف: كل صفحة تُفتح مرةً واحدة وتقول «مباشر»' + (twice.length ? ' ✘ ' + twice.slice(0, 5).join(' ‖ ') : '')) }
  // صفحةٌ مفتوحة والساعة تتقدّم: الوقت يتقدّم معها
  await page.goto(BASE + '?v=khayas'); const w = await py('add'); let nb = await py('bal'); let d = await until(async () => (await see()).b === nb, 6000); ok(d >= 0, `والرصيد أعلى اللوحة المفتوحة يتغيّر بعد ${d}ms`); await synced(); await wait(500);
  t = await py('now'); await py('off'); nb = await until(async () => /آخر تحديث/.test((await see()).h), 9000); const at = (await see()).h; const T = new Set(); const bad = [];
  for (const u of all) { await page.goto(BASE + u); let s; const d = await until(async () => { s = await see(); return /آخر تحديث/.test(s.h) }, 5000); T.add(s.h); if (d < 0) bad.push(name(u) + ' ⇐ ' + s.h) }
  ok(!bad.length && T.size <= 2 && [...T].every(x => x.includes(t.slice(0, 13))), `المصنع مطفأ: كل الصفحات بوقتٍ واحد (${t}): ${[...T].slice(0, 5).join(' ، ')}` + (bad.length ? ' ✘ ' + bad.slice(0, 5).join(' ‖ ') : ''));
  await b.close(); process.exit(0) })().catch(e => { console.log('✘ ' + e.stack.slice(0, 400)); process.exit(1) });
setTimeout(() => { console.log('✘ توقّف المتصفح'); process.exit(2) }, 560000);
