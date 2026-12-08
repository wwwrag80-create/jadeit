// (2.09) إشارة الإيقاظ على متصفحٍ حقيقي: اشتراك ← الرابط مغلق ← تغييرٌ على الجهاز ← الإشارة (CDP) ← «عامل الخدمة» ينزّل
// الجديد ويرسل ما انتظر ← الجهاز مطفأ ← الرابط يُفتح بآخر ما فيه
const { chromium } = require('playwright');
const fs = require('fs');
const [OUT, PORT, K] = process.argv.slice(2);
const base = `http://127.0.0.1:${PORT}`, B = `/jadeite/m/${encodeURIComponent(K)}/`;
const u = (qs) => base + B + (qs ? '?' + qs : '');
const enc = (o) => new URLSearchParams(o).toString();
const EP = 'https://fcm.googleapis.com/fcm/send/e2e-phone';
const wait = (ms) => new Promise(z => setTimeout(z, ms));
async function ctl(cmd) {
  fs.writeFileSync(OUT + '/ctl', cmd);
  for (let i = 0; i < 600; i++) {
    if (fs.existsSync(OUT + '/ack_' + cmd)) { fs.unlinkSync(OUT + '/ack_' + cmd); return true; }
    await wait(100);
  }
  return false;
}
const res = {};
const swmsg = (page, m) => page.evaluate((m) => new Promise(r => { const c = navigator.serviceWorker.controller; if (!c) return r(null);
  const ch = new MessageChannel(); ch.port1.onmessage = e => r(e.data); c.postMessage(m, [ch.port2]); setTimeout(() => r(null), 30000); }), m);
(async () => {
  const browser = await chromium.launch({ headless: false });   // تحت xvfb: الإذن «لم يُحدَّد» والإشعارات كالجوال
  try {
    // ── جوالٌ لم يُفعّل: الزر وحده ──
    const c0 = await browser.newContext({ viewport: { width: 420, height: 860 } });
    const p0 = await c0.newPage();
    await p0.goto(u(''));
    await p0.evaluate(() => navigator.serviceWorker.ready);
    await p0.waitForTimeout(800);
    res.chip = await p0.evaluate(() => { const b = document.getElementById('jd-push'); return b ? b.textContent : 'perm=' + Notification.permission; });
    await c0.close();
    // ── الجوال: الإذن ممنوح، يحفظ كل شيء ويشترك ──
    const ctx = await browser.newContext({ viewport: { width: 420, height: 860 } });
    await ctx.grantPermissions(['notifications'], { origin: base });
    const page = await ctx.newPage();
    page.on('dialog', d => d.accept());
    await page.goto(u(''));
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.goto(u(''));
    const t0 = Date.now(); let sv = null;
    while (Date.now() - t0 < 300000) {
      sv = await swmsg(page, { t: 'sv', k: K });
      if (sv && sv.sv && sv.sv.ok) break;
      await page.waitForTimeout(1500);
    }
    res.synced = !!(sv && sv.sv && sv.sv.ok); res.cacheCount = sv && sv.n;
    res.realSubscribe = await page.evaluate(async () => {     // المتصفح التجريبي بلا خدمة إشعارات: يُسجَّل للعلم وحده
      try { const r = await navigator.serviceWorker.ready; await r.pushManager.subscribe({ userVisibleOnly: true,
        applicationServerKey: new Uint8Array(65).fill(4) }); return 'ok'; } catch (e) { return String(e).slice(0, 120); } });
    const cur = await page.evaluate(() => { const s = document.querySelector('select[name=p]'); return s ? s.value : ''; });
    // اشتراكٌ كما يرسله الجوال (عنوان خدمة الإشعارات) — برمز النماذج من /push/key
    res.sub = await page.evaluate(async ([B, EP, K]) => {
      const j = await (await fetch(B + 'push/key', { cache: 'no-store' })).json();
      const b = new URLSearchParams(); b.set('_cs', j.cs); b.set('ep', EP);
      const r = await fetch(B + 'push/sub', { method: 'POST', body: b });
      const c = navigator.serviceWorker.controller, ch = new MessageChannel();
      await new Promise(z => { ch.port1.onmessage = z; c.postMessage({ t: 'pushkey', k: K, key: j.k }, [ch.port2]); });
      return [r.status, j.cs];
    }, [B, EP, K]);
    const csTok = res.sub[1]; res.sub = res.sub[0];
    const pages = [enc({ v: 'khayas', p: cur, c: 'المصنعين' }), 'v=recent', enc({ v: 'stages', c: 'المصنعين', p: cur }),
      enc({ v: 'stages', p: cur, c: 'المصنعين', w: 'أحمد الصائغ' }), ''];
    const has = async (pg, from) => {
      const out = {};
      for (const q of pages) {
        const r = await pg.goto(u(q)).catch(() => null);
        out[q] = { has: (await pg.content()).indexOf('88002') >= 0, from: r ? ((await r.allHeaders())['x-mw-from'] || 'net') : 'err' };
      }
      return out;
    };
    // ── عمليةٌ تنتظر على الجوال (الجهاز مطفأ) ──
    await ctl('stop');
    await page.goto(u(enc({ v: 'add', f: 'journal', p: cur })));
    res.queued = await page.evaluate(async ([B, cs]) => {
      const body = new URLSearchParams({ a: 'add', v: 'add', f: 'journal', n: 'push-q-uid-000001', from: 'زبون الرابط', to: 'حساب الخزينة',
        amount: '3', note: 'push-q', date: new Date().toISOString().slice(0, 10), _cs: cs }).toString();
      const r = await fetch(B, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body, redirect: 'manual' });
      return r.type + ':' + r.status;
    }, [B, csTok]);
    const ql = await swmsg(page, { t: 'list' });
    res.queuedItems = ql && ql.items ? ql.items.length : -1;
    await ctl('start');
    await page.waitForTimeout(500);
    // ── الرابط مغلق: صفحةٌ فارغة فقط (CDP) ──
    const blank = await ctx.newPage();
    await blank.goto('about:blank');
    await page.close();
    res.closed = ctx.pages().length === 1;
    const sw = ctx.serviceWorkers()[0] || await ctx.waitForEvent('serviceworker');
    const cdp = await ctx.newCDPSession(blank);
    const regs = [];
    cdp.on('ServiceWorker.workerRegistrationUpdated', e => e.registrations.forEach(r => regs.push(r)));
    await cdp.send('ServiceWorker.enable');
    for (let i = 0; i < 50 && !regs.length; i++) await wait(100);
    const reg = regs.find(r => r.scopeURL.startsWith(base)) || regs[0];
    res.reg = reg && reg.scopeURL;
    const before = await sw.evaluate(async () => {
      const c = await caches.open('jd-pages-v1'), ks = await c.keys();
      for (const k of ks) { const t = await (await c.match(k)).text(); if (t.indexOf('88002') >= 0) return true; }
      return false;
    });
    res.before88002 = before;
    // ── تغييرٌ على الجهاز ← الإشارة ──
    await ctl('add');
    let n = 0;
    for (let i = 0; i < 200; i++) { n = fs.readdirSync(OUT).filter(f => f.startsWith('pushed_')).length; if (n) break; await wait(100); }
    res.devicePushed = n;
    const tp = Date.now();
    await cdp.send('ServiceWorker.deliverPushMessage', { origin: base + '/', registrationId: reg.registrationId, data: '' });
    let pa = null;
    for (let i = 0; i < 240; i++) {
      const sw2 = ctx.serviceWorkers()[0];
      pa = await sw2.evaluate(() => kvGet('push_at')).catch(() => null);
      if (pa && pa.t >= tp) break;
      await wait(500);
    }
    res.pushAt = pa ? { ok: pa.ok, secs: Math.round((pa.t - tp) / 1000) } : null;
    res.pushOk = !!(pa && pa.t >= tp && pa.ok);
    const sw3 = ctx.serviceWorkers()[0];
    const nt = await sw3.evaluate(async () => (await self.registration.getNotifications({ tag: 'jd-sync' })).map(n => n.body)).catch(e => ['ERR ' + e]);
    res.notes = nt; res.note = nt[nt.length - 1] || '';
    res.queuedSent = await sw3.evaluate(async () => (await qAll()).length === 0).catch(() => false);
    // ── الجهاز مطفأ: الرابط بآخر ما فيه ──
    await ctl('stop');
    const p2 = await ctx.newPage();
    const off = await has(p2);
    res.offPage = Object.keys(off).filter(k => off[k].has);
    res.off88002 = res.offPage.length > 0;
    res.offFrom = res.offPage.length ? off[res.offPage[0]].from : Object.values(off).map(x => x.from).join(',');
    await p2.screenshot({ path: OUT + '/push_off.png' });
    await p2.close();
    // ── الإشارة وصلت والجهاز لا يصل: الجوال لم يأخذ الجديد ← الجهاز يعيد الإشارة وحده ──
    const npushed = () => fs.readdirSync(OUT).filter(f => f.startsWith('pushed_')).length;
    const nextPush = async (n) => { for (let i = 0; i < 900; i++) { if (npushed() > n) return true; await wait(100); } return false; };
    const pushAndWait = async (fn) => {
      const t1 = Date.now(); await fn(); let x = null;
      for (let i = 0; i < 240; i++) {
        x = await ctx.serviceWorkers()[0].evaluate(() => kvGet('push_at')).catch(() => null);
        if (x && x.t >= t1) return x; await wait(500);
      }
      return null;
    };
    const deliver = () => cdp.send('ServiceWorker.deliverPushMessage', { origin: base + '/', registrationId: reg.registrationId, data: '' });
    let n1 = npushed();
    await ctl('add2');
    res.push2 = await nextPush(n1);
    const f1 = await pushAndWait(deliver);
    res.failOk = f1 ? f1.ok : null;
    await ctl('start');
    n1 = npushed();
    const tr = Date.now();
    res.resent = await nextPush(n1);
    res.resentSecs = Math.round((Date.now() - tr) / 1000);
    const f2 = await pushAndWait(deliver);
    res.retryOk = !!(f2 && f2.ok);
    res.retryNote = await ctx.serviceWorkers()[0].evaluate(async () => (await self.registration.getNotifications({ tag: 'jd-sync' })).map(n => n.body)).catch(() => []);
    await ctl('stop');
    const p3 = await ctx.newPage();
    const r3 = await p3.goto(u('v=recent')).catch(() => null);
    res.off88003 = (await p3.content()).indexOf('88003') >= 0;
    res.off3From = r3 ? ((await r3.allHeaders())['x-mw-from'] || 'net') : 'err';
  } catch (e) { res.error = String(e); console.log('ERR', e); }
  fs.writeFileSync(OUT + '/result.json', JSON.stringify(res));
  await browser.close();
})();
