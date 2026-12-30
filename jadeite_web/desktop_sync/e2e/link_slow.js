// يفتح الرابط على جوال عبر إنترنت بطيء، والمصنع يسجّل حركة: بعد كم تظهر؟ وهل يقول «مباشر»؟ (يقوده e2e/all_ops/linkslow.py)
const { chromium, devices } = require('playwright'); const rl = require('readline').createInterface({ input: process.stdin });
const [,, BASE, NAME] = process.argv, waitl = []; rl.on('line', l => { const w = waitl.shift(); if (w) w(l) });
const py = c => new Promise(r => { waitl.push(r); console.log('@@' + c) }), wait = ms => new Promise(r => setTimeout(r, ms)), ok = (c, m) => console.log((c ? '✔ ' : '✘ ') + NAME + ' ' + m);
(async () => {
  const b = await chromium.launch(), ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ar' }), page = await ctx.newPage();
  const live = () => page.evaluate(() => (document.querySelector('header .live') || { innerText: document.title }).innerText).catch(() => '?'), text = () => page.evaluate(() => document.body.innerText + [...document.querySelectorAll('input')].map(i => i.value).join(' ')).catch(() => '');
  const until = async (f, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (await f()) return Date.now() - t; await wait(100) } return -1 };
  // أول فتحٍ في حياة الجوال: لا «عامل خدمة» بعد، والمتصفح نفسه يعيد المحاولة
  const go = async u => { for (let k = 0; k < 6; k++) try { return await page.goto(u, { timeout: 60000 }) } catch (e) { if (/Download/.test(e.message)) { ok(false, 'فُتح تنزيلٌ بدل صفحة'); return } await wait(700) } };
  let t = Date.now(); await go(BASE); console.log(`${NAME} أول فتح ${Date.now() - t}ms — ${await live()}`); await wait(4000); const h = await until(async () => /مباشر/.test(await live()), 9000); ok(h >= 0, `وتبقى «مباشر» بعد 4 ثوانٍ`);
  for (const u of ['?v=stages&c=' + encodeURIComponent('المصنعين') + '&w=' + encodeURIComponent('أحمد'), '?v=recent']) { t = Date.now(); await go(BASE + u); const op = Date.now() - t; await wait(3200); const w = await py('add'), ms = await until(async () => (await text()).includes(w), 30000); ok(ms >= 0 && ms < 14000, `فُتحت بعد ${op}ms، وحركةٌ جديدة ظهرت بعد ${ms}ms`); const l = await until(async () => /مباشر/.test(await live()), 9000); ok(l >= 0, `وتقول «مباشر» (${l}ms)`) }
  await go(BASE); await py('off'); await until(async () => { const x = await live(); return x !== '?' && !/مباشر/.test(x) }, 14000);          // «?»: الصفحة تتجدّد الآن، ليس جواباً const o = await live(); ok(!/مباشر/.test(o), `والمصنع مطفأ: ${o}`); await wait(9000);
  // «متقطع» يُسقط اتصالاً من كل خمسة عشوائياً: قد تُسقط محاولتان متتاليتان، وبينهما 5 ثوانٍ
  await py('on'); const ms = await until(async () => /مباشر/.test(await live()), 40000); ok(ms >= 0 && ms < (NAME === 'متقطع' ? 25000 : 12000), `عاد المصنع فعاد «مباشر» بعد ${ms}ms`);
  await b.close(); process.exit(0) })().catch(e => { console.log('✘ ' + NAME + e.stack.slice(0, 300)); process.exit(1) });
