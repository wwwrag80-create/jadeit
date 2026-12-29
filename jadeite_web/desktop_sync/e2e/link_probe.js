// تشخيص مؤقت: لماذا لا تفتح الصفحة على لابتوب بمحرّك سفاري
const pw = require('playwright'), engine = pw[process.env.BROWSER || 'chromium'], { devices } = pw; const BASE = process.argv[2], T0 = Date.now();
const soft = (p, ms = 4000) => Promise.race([p.catch(e => 'ERR ' + String(e).slice(0, 150)), new Promise(z => setTimeout(z, ms, 'لا جواب'))]);
const S1 = () => JSON.stringify({ r: document.readyState, n: document.documentElement.innerHTML.length, h: !!document.querySelector('.home a'), w: innerWidth, l: (document.querySelector('header .live') || {}).innerText });
(async () => {
  for (const [n, o] of [['390 بلا جوال', { viewport: { width: 390, height: 700 } }], ['1366', { viewport: { width: 1366, height: 700 } }], ['آيفون', devices['iPhone 13']], ['آيفون بلا لمس', { ...devices['iPhone 13'], hasTouch: false }], ['آيفون بلا isMobile', { ...devices['iPhone 13'], isMobile: false }], ['سفاري ماك', devices['Desktop Safari']], ['1366 بلا js', { viewport: { width: 1366, height: 700 }, nojs: 1 }]]) {
    const b = await engine.launch(), { nojs, ...opt } = o, c = await b.newContext({ ...opt, locale: 'ar' }), p = await c.newPage(), tr = [];
    p.on('console', m => tr.push(m.text().slice(0, 80))); p.on('pageerror', e => tr.push('! ' + e.message.slice(0, 100)));
    if (nojs) await p.addInitScript(() => { const o = window.setTimeout; if (/\/m\//.test(location.pathname)) { window.fetch = () => new Promise(() => {}); window.setInterval = () => 0 } });
    await p.goto(BASE); const out = []; for (let i = 0; i < 4; i++) { await new Promise(z => setTimeout(z, 1200)); out.push(await soft(p.evaluate(S1), 3000)) }
    out.push('مخازن ' + JSON.stringify(await soft(p.evaluate(() => caches.keys()))), 'عامل ' + await soft(p.evaluate(() => String(navigator.serviceWorker.controller && navigator.serviceWorker.controller.state))));
    console.log('  ' + n + ': ' + p.url().slice(22, 60) + ' ⇒ ' + out.join(' ¦ ') + ' — ' + [...new Set(tr)].slice(0, 5).join(' ‖ ')); await soft(b.close()) }
  process.exit(0) })();
