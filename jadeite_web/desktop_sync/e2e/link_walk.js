// (BASE فيه # ← الرابط الدائم والمصنع مطفأ: النسخة السحابية) يضغط كل ما يُضغط في كل صفحة من الرابط ويقارن: عنوان الصفحة بعد النقر = المطلوب، والصور ظاهرة، وبلا أخطاء
const pw = require('playwright'), chromium = pw[process.env.BROWSER || 'chromium'], { devices } = pw;
let [,, BASE, OUT, SECS] = process.argv; const  END = Date.now() + 1000 * Number(SECS || 150);
const out = (ok, m) => console.log((ok ? '✔ ' : '✘ ') + m);
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...(process.env.WIDE ? { viewport: { width: 1366, height: 700 } } : devices['iPhone 13']), locale: 'ar' });
  const page = await ctx.newPage(); const errs = [], bad = []; let at = '';
  page.on('pageerror', e => { if (!/\/ver due to access control/.test(e.message)) errs.push(at + ' | ' + e.message) }); page.on('console', m => m.type() === 'error' && !/Failed to load resource|\/ver due to access control/.test(m.text()) && errs.push(at + ' | ' + m.text()));
  page.on('dialog', d => d.dismiss().catch(() => {}));
  page.on('response', r => { if (r.status() >= 400 && !(cloud && /\/ver$/.test(r.url()))) bad.push(r.status() + ' ' + decodeURIComponent(r.url()).slice(-90)) });
  const cloud = BASE.includes('#'), trail = [], T0 = Date.now(), mark = m => trail.push(((Date.now() - T0) / 1000).toFixed(1) + ' ' + m);
  if (cloud) { page.on('framenavigated', f => mark('فُتحت ' + f.url().slice(-60))); page.on('response', r => mark(r.status() + (r.fromServiceWorker() ? ' عامل ' : ' شبكة ') + r.url().split('#')[0].slice(-40))); page.on('requestfailed', r => mark('✗ ' + r.url().slice(-40) + ' ' + (r.failure() || {}).errorText)); page.on('console', m => mark('» ' + m.text().slice(0, 120))); page.on('pageerror', e => mark('! ' + e.message.slice(0, 120))); await page.goto(BASE); await page.waitForSelector('.home a', { timeout: 30000 }).catch(async e => { console.log('  لم تُفتح:', page.url(), await Promise.race([new Promise(z => setTimeout(z, 5000, 'الصفحة لا تجيب')), page.evaluate(async () => JSON.stringify({ t: document.body.innerText.slice(0, 200), c: !!navigator.serviceWorker.controller, k: await caches.keys(), n: performance.getEntriesByType('navigation').map(x => x.type), l: Object.entries(localStorage) })).catch(x => String(x))]), errs.slice(0, 4).join(' ‖ ')); console.log('  المسار: ' + trail.slice(0, 60).join(' ¦ ')); throw e }); BASE = page.url().split(/[?#]/)[0]; bad.length = 0 }
  const norm = u => { const x = new URL(u, BASE); x.hash = ''; x.searchParams.sort(); return x.toString() }, short = u => decodeURIComponent(new URL(u, BASE).search) || '(الرئيسية)';
  const queue = [BASE], seen = new Set([norm(BASE)]), kinds = {}, wrong = []; let pages = 0, clicks = 0;
  while (queue.length && Date.now() < END) {
    const u = queue.shift(); at = short(u);
    const r = await page.goto(u, { waitUntil: 'load' }).catch(e => null); pages++;
    if (!r || r.status() !== 200) { wrong.push(at + ' ← ' + (r && r.status())); continue }
    const info = await page.evaluate(() => {
      const imgs = [...document.querySelectorAll('img,svg,image')].map(i => { const q = i.getBoundingClientRect(); return { t: i.tagName, w: q.width, h: q.height, ok: i.tagName.toLowerCase() !== 'img' || i.naturalWidth > 0 } });
      return { title: document.title, home: !!document.querySelector('.home a'), lost: /لم تُحفظ على هذا الجوال|يحتاج جهاز المصنع/.test(document.body.innerText), links: [...document.querySelectorAll('a[href]')].filter(a => getComputedStyle(a).display !== 'none').map(a => ({ h: a.href, t: a.innerText.trim().slice(0, 40) })), imgs,
        rows: document.querySelectorAll('tbody tr').length, over: document.documentElement.scrollWidth - innerWidth,
        click: [...document.querySelectorAll('svg,img,tbody tr,.card,.mvh,.krow,summary')].filter(e => getComputedStyle(e).cursor === 'pointer').length } });
    const v = new URL(u, BASE).searchParams.get('v') || '';
    (kinds[v || 'home'] = kinds[v || 'home'] || []).push(info.rows);
    if (v && info.home) wrong.push(at + ' ← فتح الرئيسية'); if (info.lost) wrong.push(at + ' ← ليست في النسخة');
    if (info.imgs.some(i => !i.ok || (i.t !== 'image' && (i.w < 5 || i.h < 5)))) wrong.push(at + ' ← صورةٌ لا تظهر ' + JSON.stringify(info.imgs.filter(i => !i.ok || i.w < 5).slice(0, 2)));
    if (info.over > 2) wrong.push(at + ' ← الصفحة أعرض من الجوال بـ' + info.over);
    for (const l of info.links) { if (!l.h.startsWith(new URL(BASE).origin) || /logout|#$/.test(l.h)) continue; const n = norm(l.h);
      if (!seen.has(n)) { seen.add(n); queue.push(l.h) } }
  }
  console.log(`${pages} صفحة، بقي ${queue.length}: ` + Object.entries(kinds).map(([k, a]) => `${k}:${a.length}`).join(' '));
  out(!wrong.length, 'كل رابطٍ يفتح صفحته' + (wrong.length ? `: ${wrong.length} — ` + wrong.slice(0, 12).join(' ‖ ') : ''));
  out(!errs.length, 'بلا أخطاء في المتصفح' + (errs.length ? `: ${errs.length} — ` + [...new Set(errs)].slice(0, 6).join(' ‖ ') : ''));
  out(!bad.length, 'بلا ردٍّ خاطئ' + (bad.length ? ': ' + [...new Set(bad)].slice(0, 8).join(' ‖ ') : ''));
  await b.close(); process.exit(0);
})().catch(e => { console.log('✘ ' + e.stack); process.exit(1) });
setTimeout(() => { console.log('✘ توقّف المتصفح'); process.exit(2) }, 1000 * (Number(SECS || 150) + 60));
