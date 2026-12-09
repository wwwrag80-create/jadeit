// تجربة: الرابط مفتوح على لابتوب وجهاز المصنع يعمل — هل يظهر كل تغيير وحده؟
const { chromium } = require('playwright');
const fs = require('fs');
const [OUT, PORT, K] = process.argv.slice(2);
const base = `http://127.0.0.1:${PORT}`, B = `/jadeite/m/${encodeURIComponent(K)}/`;
const u = (qs) => base + B + (qs ? '?' + qs : '');
const enc = (o) => new URLSearchParams(o).toString();
const wait = (ms) => new Promise(z => setTimeout(z, ms));
async function ctl(cmd) {
  fs.writeFileSync(OUT + '/ctl', cmd);
  for (let i = 0; i < 600; i++) { if (fs.existsSync(OUT + '/ack_' + cmd)) { fs.unlinkSync(OUT + '/ack_' + cmd); return true; } await wait(100); }
  return false;
}
const res = {};
const swmsg = (page, m) => page.evaluate((m) => new Promise(r => { const c = navigator.serviceWorker.controller; if (!c) return r(null);
  const ch = new MessageChannel(); ch.port1.onmessage = e => r(e.data); c.postMessage(m, [ch.port2]); setTimeout(() => r(null), 30000); }), m);
(async () => {
  const browser = await chromium.launch({ headless: false });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await ctx.newPage();
    let loads = 0; page.on('load', () => loads++);
    await page.goto(u(''));
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.goto(u(''));
    const t0 = Date.now(); let sv = null;
    while (Date.now() - t0 < 300000) { sv = await swmsg(page, { t: 'sv', k: K }); if (sv && sv.sv && sv.sv.ok) break; await page.waitForTimeout(1500); }
    const cur = await page.evaluate(() => { const s = document.querySelector('select[name=p]'); return s ? s.value : ''; });
    const watch = async (label, set, prep, secs) => {
      if (prep) await prep();
      const l0 = loads, t = Date.now(); await ctl('addn' + set);
      let seen = null;
      while (Date.now() - t < secs * 1000) {
        const c = await page.content().catch(() => '');
        if (c.indexOf(String(89000 + set)) >= 0) { seen = Math.round((Date.now() - t) / 100) / 10; break; }
        await wait(250);
      }
      res[label] = { seen, reloads: loads - l0, from: await page.evaluate(() => performance.getEntriesByType('navigation')[0] ? '' : '').catch(() => '') };
    };
    const STG = enc({ v: 'stages', p: cur, c: 'المصنعين', w: 'أحمد الصائغ' });
    const fresh = async (q) => { await page.goto(u(q)); await wait(4500); };
    // ١) الرابط أمامك
    await fresh(STG);
    await watch('A_visible', 1, null, 20);
    // ٢) القائمة (الفترة) بقيت محدّدة بعد النقر — كان يوقف التحديث
    await fresh(STG);
    await watch('B_selectFocused', 2, async () => { const s = await page.$('select'); if (s) await s.focus(); res.hasSelect = !!s; }, 20);
    // ٣) تكتب في البحث: لا تتجدّد وأنت تكتب، ثم تتجدّد ويبقى ما كتبت
    await fresh('v=book');
    await page.click('#bk-q'); await page.keyboard.type('احمد');
    const l3 = loads, t3 = Date.now(); await ctl('addn3');
    await wait(9000); res.C_typingReloads = loads - l3;
    while (loads === l3 && Date.now() - t3 < 40000) await wait(500);
    res.C_afterSecs = Math.round((Date.now() - t3) / 1000); res.C_reloaded = loads > l3;
    await wait(1500);
    res.C_kept = await page.$eval('#bk-q', e => e.value).catch(() => '');
    // ٤) نموذج تسجيلٍ بدأت تعبئته: لا يتجدّد أبداً حتى تحفظ
    await fresh(enc({ v: 'add', f: 'journal', p: cur }));
    const note = await page.$('form[method=post] input[name=note], form[method=post] textarea[name=note]');
    res.hasNote = !!note;
    if (note) { await note.click(); await page.keyboard.type('قيد'); }
    await page.mouse.click(5, 5);
    const l4 = loads; await ctl('addn4'); await wait(25000); res.D_formReloads = loads - l4;
    // ٥) اللابتوب نام أو انقطع عنه النت ثم رجع: يحمّل ما فاته خلال ثوانٍ
    await fresh(STG);
    await ctx.setOffline(true);
    await wait(3000);
    res.E_offLive = await page.textContent('header .live').catch(() => '');
    await ctl('addn5'); await wait(12000);
    res.E_staleWhileOff = (await page.content()).indexOf('89005') < 0;
    const l5 = loads, t5 = Date.now();
    await ctx.setOffline(false);
    let s5 = null;
    while (Date.now() - t5 < 20000) { if ((await page.content().catch(() => '')).indexOf('89005') >= 0) { s5 = Math.round((Date.now() - t5) / 100) / 10; break; } await wait(250); }
    res.E_wake = { seen: s5, reloads: loads - l5 };
  } catch (e) { res.error = String(e); console.log('ERR', e); }
  fs.writeFileSync(OUT + '/result.json', JSON.stringify(res));
  await browser.close();
})();
