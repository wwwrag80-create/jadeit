const { chromium } = require('playwright');
const fs = require('fs');
const [OUT, PORT, K] = process.argv.slice(2);
const base = `http://127.0.0.1:${PORT}`, B = `/jadeite/m/${encodeURIComponent(K)}/`;   // (2.07.1) مسار البرنامج
const u = (qs) => base + B + (qs ? '?' + qs : '');
const enc = (o) => new URLSearchParams(o).toString();
async function ctl(cmd) {
  fs.writeFileSync(OUT + '/ctl', cmd);
  for (let i = 0; i < 600; i++) {
    if (fs.existsSync(OUT + '/ack_' + cmd)) { fs.unlinkSync(OUT + '/ack_' + cmd); return true; }
    await new Promise(z => setTimeout(z, 100));
  }
  return false;
}
const res = {};
const swmsg = (page, m) => page.evaluate((m) => new Promise(r => { const c = navigator.serviceWorker.controller; if (!c) return r(null);
  const ch = new MessageChannel(); ch.port1.onmessage = e => r(e.data); c.postMessage(m, [ch.port2]); setTimeout(() => r(null), 30000); }), m);
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 420, height: 860 } });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' && !/ERR_CONNECTION_REFUSED|status of 50|status of 404/.test(m.text())) console.log('CONSOLE', m.text()); });
  page.on('dialog', d => d.accept());
  try {
    await page.goto(base + '/?k=' + encodeURIComponent(K) + '&v=khayas');
    res.legacyUrl = page.url(); res.legacy = page.url().startsWith(base + B);
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.goto(u(''));
    res.controlled = await page.evaluate(() => !!navigator.serviceWorker.controller);
    const t0 = Date.now(); let sv = null; res.progSeen = '';
    while (Date.now() - t0 < 420000) {
      const lv = await page.textContent('header .live');
      const m = lv && lv.match(/(\d+)%/); if (m && !res.progSeen) res.progSeen = m[0];
      sv = await swmsg(page, { t: 'sv', k: K });
      if (sv && sv.sv && sv.sv.ok) break;
      await page.waitForTimeout(2000);
    }
    res.sv = sv && sv.sv; res.cacheCount = sv && sv.n; res.syncSecs = Math.round((Date.now() - t0) / 1000);
    const cur = await page.evaluate(() => { const s = document.querySelector('select[name=p]'); return s ? s.value : ''; });
    const kh = enc({ v: 'khayas', p: cur, c: 'المصنعين' });
    const r1 = await page.goto(u(kh) + '&_direct=1');
    res.gzip = (await r1.allHeaders())['content-encoding'] || '';
    const onl = await page.textContent('table');
    // ── الكشف ──
    await page.goto(u('v=book'));
    await page.fill('#bk-q', 'احمد');
    await page.waitForTimeout(400);
    res.stmtNorm = (await page.textContent('#bk-list')).indexOf('أحمد') >= 0;
    await page.click('#bk-list a');
    await page.waitForSelector('#bk-out table', { timeout: 20000 });
    await page.selectOption('#bk-s', 'all');
    await page.waitForTimeout(300);
    res.stmtPrev = (await page.textContent('#bk-out tbody tr:first-child')).indexOf('رصيد سابق') >= 0;
    res.stmtLastSel = await page.evaluate(() => { const t = document.querySelectorAll('#bk-out tbody tr[data-d]'); return t.length > 0 && t[t.length - 1].className === 'sel'; });
    res.stmtOps = await page.textContent('#bk-op');
    await page.fill('#bk-in', 'قبض');
    await page.waitForTimeout(700);
    res.stmtSearch = await page.$$eval('#bk-out tbody tr[data-d]', r => r.length);
    // ── الجهاز مطفأ ──
    await ctl('stop');
    await page.goto(u(kh));
    await page.waitForTimeout(3500);
    res.offlineSame = (await page.textContent('table')) === onl;
    res.offLive = await page.textContent('header .live');
    await page.screenshot({ path: OUT + '/p1_offline.png' });
    res.noWait = true;                               // (2.08) والجهاز مطفأ: لا صفحة انتظار أبداً ما دام شيءٌ محفوظاً
    for (const q of ['v=', 'v=stages', 'v=khayas&p=' + cur, 'v=recentx']) {
      await page.goto(u(q)).catch(() => {});
      await page.waitForTimeout(800);
      if ((await page.content()).indexOf('جارٍ الاتصال بجهاز المصنع') >= 0) { res.noWait = false; res.waitAt = q; }
    }
    // (2.15) فترةٌ لم تُحفظ: تُسمّى ومعها روابط المحفوظ — ولا تُعرض فترةٌ أخرى مكانها
    await page.goto(u('v=khayas&p=1999-01')).catch(() => {}); await page.waitForTimeout(500);
    const nt = await page.evaluate(() => document.body.innerText);
    res.named = nt.indexOf('صناديق الخياس — 1999-01') >= 0 && nt.indexOf('لم تُحفظ') >= 0 && !(await page.$('table')) && nt.indexOf('المحفوظ على الجوال') >= 0;
    await page.goto(u('v=book'));
    await page.fill('#bk-q', 'أحمد');
    await page.waitForTimeout(400);
    await page.click('#bk-list a');
    await page.waitForSelector('#bk-out table', { timeout: 20000 });
    await page.selectOption('#bk-s', 'all');
    res.offBookRows = await page.$$eval('#bk-out tbody tr[data-d]', r => r.length);
    for (const [tag, amt] of [['offline-1', '1.25'], ['offline-2', '1.5'], ['neg-test', '-5']]) {
      await page.goto(u(enc({ v: 'add', f: 'journal', p: cur })));
      await page.fill('input[name=from]', 'زبون الرابط');
      await page.fill('input[name=to]', 'حساب الخزينة');
      await page.fill('input[name=amount]', amt);
      await page.fill('input[name=note]', tag);
      await Promise.all([page.waitForNavigation({ timeout: 30000 }), page.click('form.frm button')]);
      res.queuedUrl = page.url();
    }
    await page.waitForTimeout(1500);
    res.qdMsg = (await page.content()).indexOf('محفوظة على الجوال — تُسجَّل في دفاتر المصنع وحدها') >= 0;
    res.queuedBar = await page.textContent('#jd-q');
    await page.screenshot({ path: OUT + '/p2_queued.png' });
    // ── عاد الجهاز ──
    await ctl('start');
    await page.goto(u(''));
    const t1 = Date.now(); let items = null;
    while (Date.now() - t1 < 60000) {
      const l = await swmsg(page, { t: 'list' });
      items = (l && l.items) || [];
      if (items.length <= 1 && (!items.length || items[0].rej)) break;
      await page.waitForTimeout(1500);
    }
    res.afterItems = items.length; res.rejText = items[0] && items[0].rej;
    await page.waitForTimeout(1500);
    res.rejBar = await page.textContent('#jd-q');
    await page.screenshot({ path: OUT + '/p3_back.png' });
    // (2.09.1) الصفحة تتجدّد وحدها حين تتغيّر البيانات (بعد إرسال المحفوظ): الطلبات من سياق المتصفح نفسه (ملفات تعريفه)
    // لا من داخل الصفحة، فلا يقطعها التجدّد
    const cs = (await (await ctx.request.get(base + B + 'offline/list')).json()).cs;
    const dupBody = new URLSearchParams({ a: 'add', v: 'add', f: 'journal', n: 'fixed-uid-12345678', from: 'زبون الرابط', to: 'حساب الخزينة', amount: '2', note: 'dup-test', date: new Date().toISOString().slice(0, 10), _q: '1', _cs: cs }).toString();
    const goDup = async () => (await ctx.request.fetch(base + B, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Origin: base }, data: dupBody })).json();
    res.dup = [await goDup(), await goDup()];
    res.csrf = (await ctx.request.fetch(base + B, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, data: 'a=add&n=uid-nocsrf-0001&_q=1' })).status();
    await page.waitForTimeout(5000);
    // ── مباشر: تغييرٌ على الجهاز يظهر وحده ──
    await page.goto(u(kh));
    await page.waitForTimeout(4000);
    await page.waitForLoadState('load');
    const sig0 = await page.evaluate(() => document.documentElement.getAttribute('data-sig')).catch(() => '');
    await ctl('add');
    const t2 = Date.now(); res.pushSecs = null;
    while (Date.now() - t2 < 20000) {
      const s = await page.evaluate(() => document.documentElement && document.documentElement.getAttribute('data-sig')).catch(() => sig0);
      if (s && s !== sig0) { res.pushSecs = Math.round((Date.now() - t2) / 1000); break; }
      await page.waitForTimeout(500);
    }
    // ── لوحة مقفلة ──
    await ctl('lock');
    await page.goto(u('v=sales&p=' + cur) + '&_direct=1');
    res.locked = (await page.content()).indexOf('هذه اللوحة مقفلة، يرجى إدخال الرمز') >= 0;
    await ctl('unlock');
    // ── رابطٌ تغيّر ──
    await ctl('gone');
    await page.goto(u(kh) + '&_direct=1').catch(() => {});
    await page.waitForTimeout(2500);
    res.goneCaches = await page.evaluate(async () => { let n = 0; for (const k of await caches.keys()) n += (await (await caches.open(k)).keys()).length; return n; });
  } catch (e) { res.error = String(e); console.log('ERR', e); }
  fs.writeFileSync(OUT + '/result.json', JSON.stringify(res));
  await browser.close();
})();
