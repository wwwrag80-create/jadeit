// (2.13.2) «ما أبغى إشعارات نهائياً» على متصفحٍ حقيقي: لا جرس ولا طلب إذن، واشتراكٌ قديم يُلغى وحده، ولا إشعار من
// «عامل الخدمة»، و/push/* غير موجودة — والرابط المفتوح يأخذ التغيير وحده
const { chromium } = require('playwright');
const fs = require('fs');
const [OUT, PORT, K] = process.argv.slice(2);
const base = `http://127.0.0.1:${PORT}`, B = `/jadeite/m/${encodeURIComponent(K)}/`;
const u = (qs) => base + B + (qs ? '?' + qs : '');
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
(async () => {
  const browser = await chromium.launch({ headless: false });   // تحت xvfb: الإذن «لم يُحدَّد» كالجوال
  try {
    // ── جوالٌ جديد: يلمس الصفحة ويزورها مرتين — لا جرس ولا طلب إذن ولا اشتراك ──
    const a = await browser.newContext({ viewport: { width: 420, height: 860 } });
    await a.addInitScript(() => {
      window.__asked = +(sessionStorage.getItem('__asked') || 0); window.__sub = +(sessionStorage.getItem('__sub') || 0);
      const bump = (k) => { window[k]++; sessionStorage.setItem(k, String(window[k])); };
      Notification.requestPermission = () => { bump('__asked'); return Promise.resolve('default'); };
      if (window.PushManager) PushManager.prototype.subscribe = function () { bump('__sub'); return Promise.reject(new Error('x')); };
    });
    const pa = await a.newPage();
    await pa.goto(u(''));
    await pa.evaluate(() => navigator.serviceWorker.ready);
    await pa.waitForTimeout(1500);
    for (let i = 0; i < 2; i++) {
      if (i) { await pa.reload(); await pa.evaluate(() => navigator.serviceWorker.ready); await pa.waitForTimeout(1500); }
      await pa.evaluate(() => { document.body.click(); document.body.click(); });
      await pa.mouse.click(210, 820);
      await pa.waitForTimeout(500);
    }
    res.bell = await pa.evaluate(() => document.getElementById('jd-push') || /🔔/.test(document.body.innerText) ? 'bell' : 'none');
    res.permA = await pa.evaluate(() => Notification.permission);
    res.asked = await pa.evaluate(() => window.__asked);
    res.subscribed = await pa.evaluate(() => window.__sub);
    // /push/* غير موجودة على الجهاز
    res.pushKey = await pa.evaluate(async (B) => (await fetch(B + 'push/key', { cache: 'no-store' })).status, B);
    res.pushSub = await pa.evaluate(async (B) => (await fetch(B + 'push/sub', { method: 'POST', body: 'ep=x',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })).status, B);
    // ── الرابط المفتوح (آخر العمليات) يأخذ التغيير وحده (بلا إشعار) ──
    await pa.goto(u('v=recent'));
    await pa.waitForTimeout(3000);
    res.before88002 = await pa.evaluate(() => document.body.innerHTML.indexOf('88002') >= 0);
    await ctl('add');
    res.added = true;
    const t0 = Date.now();
    while (Date.now() - t0 < 120000) {
      res.live88002 = await pa.evaluate(() => document.body.innerHTML.indexOf('88002') >= 0).catch(() => false);
      if (res.live88002) break;
      await wait(1000);
    }
    const sw = a.serviceWorkers()[0];
    res.notes = sw ? await sw.evaluate(async () => (await self.registration.getNotifications()).length).catch(() => -1) : -2;
    await a.close();
    // ── جوالٌ اشترك في 2.09–2.13.1 (الإذن ممنوح): اشتراكه يُلغى وحده بلا سؤال ──
    const b = await browser.newContext({ viewport: { width: 420, height: 860 } });
    await b.grantPermissions(['notifications'], { origin: base });
    await b.addInitScript(() => {
      window.__unsub = 0; window.__askedB = 0;
      Notification.requestPermission = () => { window.__askedB++; return Promise.resolve('granted'); };
      const fake = { endpoint: 'https://fcm.googleapis.com/fcm/send/old', unsubscribe() { window.__unsub++; return Promise.resolve(true); } };
      if (window.PushManager) PushManager.prototype.getSubscription = function () { return Promise.resolve(window.__unsub ? null : fake); };
    });
    const pb = await b.newPage();
    await pb.goto(u(''));
    await pb.evaluate(() => navigator.serviceWorker.ready);
    await pb.waitForTimeout(2000);
    res.unsub = await pb.evaluate(() => window.__unsub);
    res.askedB = await pb.evaluate(() => window.__askedB);
    await pb.screenshot({ path: OUT + '/nonotify.png' });
    await b.close();
  } catch (e) { res.error = String(e); console.log('ERR', e); }
  fs.writeFileSync(OUT + '/result.json', JSON.stringify(res));
  await browser.close();
})();
