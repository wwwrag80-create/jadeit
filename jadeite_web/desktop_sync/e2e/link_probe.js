// تشخيص مؤقت: هل الصفحة حيّة على شاشة غير الجوال (تطلب خطوطها وتسأل السحابة وتُرسم) والأداة وحدها فقدتها؟
const pw = require('playwright'), engine = pw[process.env.BROWSER || 'chromium'], { devices } = pw; const BASE = process.argv[2];
const soft = (p, ms = 4000) => Promise.race([p.catch(e => 'ERR ' + String(e).slice(0, 150)), new Promise(z => setTimeout(z, ms, 'لا جواب'))]);
(async () => {
  for (const [n, o] of [['آيفون', devices['iPhone 13']], ['1366', { viewport: { width: 1366, height: 700 } }], ['سفاري ماك', devices['Desktop Safari']]]) {
    const b = await engine.launch(), c = await b.newContext({ ...o, locale: 'ar' }), p = await c.newPage(); console.log('@@mark ' + n); await p.goto(BASE); await new Promise(z => setTimeout(z, 15000));
    const e = await soft(p.evaluate(() => document.querySelectorAll('.home a').length)), s = await soft(p.screenshot(), 8000), t = await soft(p.title());
    let again = ''; if (e === 'لا جواب') { const u = p.url(); again = await soft(p.goto(u.split('#')[0] + '?v=sales').then(() => p.evaluate(() => document.title)), 9000); const q = await c.newPage(); again += ' ¦ صفحةٌ ثانية: ' + await soft(q.goto(u).then(() => q.evaluate(() => document.querySelectorAll('.home a').length)), 9000) }
    console.log(`  ⇒ ${n}: أزرار ${e}، العنوان ${t}، الصورة ${s && s.length} بايت ${again}`); await soft(b.close()) }
  process.exit(0) })().catch(e => { console.log('  ⇒ ' + e.stack); process.exit(0) });
