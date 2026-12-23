const { chromium } = require('playwright');
const fs = require('fs');
const [OUT, PORT, K] = process.argv.slice(2);
const base = `http://127.0.0.1:${PORT}`, B = `/jadeite/m/${encodeURIComponent(K)}/`;
const u = (qs) => base + B + (qs ? '?' + qs : '');
async function ctl(cmd) {
  fs.writeFileSync(OUT + '/ctl', cmd);
  for (let i = 0; i < 300; i++) {
    if (fs.existsSync(OUT + '/ack_' + cmd)) { fs.unlinkSync(OUT + '/ack_' + cmd); return; }
    await new Promise(z => setTimeout(z, 50));
  }
}
const res = { steps: [] };
(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 420, height: 860 } })).newPage();
  const swmsg = (m) => page.evaluate((m) => new Promise(r => { const c = navigator.serviceWorker.controller; if (!c) return r(null);
    const ch = new MessageChannel(); ch.port1.onmessage = e => r(e.data); c.postMessage(m, [ch.port2]); setTimeout(() => r(null), 20000); }), m);
  // ما تراه عين المدير: الفترة المختارة، والقسم المضاء، والوزن المميّز لهذه الفترة والقسم
  const see = () => page.evaluate(() => { const s = document.querySelector('select[name=p]'), c = document.querySelector('.chips a.on');
    return { p: s ? s.value : '', c: c ? new URL(c.href).searchParams.get('c') || '' : '', t: document.body.innerText }; });
  const step = async (name, want) => { await page.waitForTimeout(150); const s = await see();
    res.steps.push([name, want.join(' · '), [s.p, s.c, s.t.includes(want[2]) ? want[2] : 'بلا بياناته'].join(' · ')]); };
  const chip = async (t) => { await Promise.all([page.waitForNavigation({ timeout: 45000 }), page.evaluate((t) => {
      const a = [...document.querySelectorAll('.chips a')].find(x => new URL(x.href).searchParams.get('c') === t);
      if (!a) throw new Error('لا قسم ' + t); a.click(); }, t)]); };
  const nav = async (t) => { await Promise.all([page.waitForNavigation({ timeout: 45000 }), page.click(`nav a:has-text("${t}")`)]); };
  // كما يفعل المدير: السنة من قائمتها (إن وُجدت) ثم الفترة من قائمتها
  const period = async (p) => {
    const y = await page.$('select.yr');
    if (y && await y.evaluate((e, p) => e.value.slice(0, 4) !== p.slice(0, 4) || e.selectedOptions[0].disabled, p))
      await Promise.all([page.waitForNavigation({ timeout: 45000 }), page.selectOption('select.yr', { label: p.slice(0, 4) })]);
    if ((await see()).p !== p) await Promise.all([page.waitForNavigation({ timeout: 45000 }), page.selectOption('select[name=p]', p)]); };
  try {
    await page.goto(u(''));
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.goto(u(''));
    for (let i = 0; i < 90; i++) { const s = await swmsg({ t: 'sv', k: K }); if (s && s.sv && s.sv.ok) break; await page.waitForTimeout(700); }
    // ١) الجهاز متصل
    await nav('مراحل التصنيع'); await period('2026-11'); await chip('الكاستنج');
    await step('متصل: مراحل ← 2026-11 ← الكاستنج', ['2026-11', 'الكاستنج', '401.00']);
    await period('2025-11'); await step('متصل: سنةٌ أخرى 2025-11', ['2025-11', 'الكاستنج', '201.00']);
    await nav('صناديق الخياس'); await chip('التلميع'); await step('متصل: شاشةٌ أخرى تبقى على 2025-11', ['2025-11', 'التلميع', '2025-11']);
    await nav('الكشوف'); await nav('مراحل التصنيع'); let b = await see(); res.steps.push(['متصل: ذهب إلى الكشوف ورجع: فترته باقية', '2025-11', b.p]);
    await nav('مراحل التصنيع'); await period('2026-02'); await chip('الكاستنج');
    await step('متصل: كاستنج بلا «فاقد» في 2026-02 يفتح على ما فيه بيانات', ['2026-02', 'الكاستنج', '307.00']);
    const lists = await page.evaluate(() => [[...document.querySelectorAll('select.yr option')].map(o => o.textContent).join(','),
      [...document.querySelectorAll('select[name=p] option')].map(o => o.value).join(',')]);
    res.steps.push(['لكل سنةٍ فتراتها', '2027,2026,2025 ← 2026-12,2026-11,2026-02', lists.join(' ← ')]);
    // ٢) المدير على فترة الجهاز بلا اختيار، ثم غيّر جهاز المصنع فترته
    await page.goto(u('')); await ctl('device_2027-02'); await page.waitForTimeout(300);
    await nav('مراحل التصنيع'); await chip('الكاستنج');
    await step('الجهاز بدّل فترته أثناء التصفح: يبقى المدير على ما يراه', ['2026-12', 'الكاستنج', '501.00']);
    await ctl('device_2025-02'); await page.goto(u('')); let d = await see(); res.steps.push(['الجهاز رجع لشهرٍ قديم: الرابط يفتح على شهر العمل', '2026-12', d.p]);
    // ٣) الجهاز مشغول (بطيء)
    await nav('مراحل التصنيع'); await period('2026-11'); await ctl('slow');
    await chip('الكاستنج'); await step('بطيء: الكاستنج في 2026-11', ['2026-11', 'الكاستنج', '401.00']);
    await chip('التلميع/البف'); await step('بطيء: التلميع/البف في 2026-11', ['2026-11', 'التلميع/البف', '451.00']);
    await ctl('fast'); await page.waitForTimeout(500);
    // ٤) مطفأ
    await ctl('stop');
    await page.goto(u('v=stages&p=2026-02')); await chip('المركبين'); await step('مطفأ: المركبين في 2026-02', ['2026-02', 'المركبين', '331.00']);
    await chip('الكاستنج'); await step('مطفأ: الكاستنج في 2026-02', ['2026-02', 'الكاستنج', '307.00']);
    await period('2026-11'); await step('مطفأ: 2026-11 من القائمة', ['2026-11', 'الكاستنج', '407.00']);
    await nav('المبيعات'); let s = await see(); res.steps.push(['مطفأ: المبيعات تبقى على 2026-11', '2026-11', s.p]);
    await page.goto(u('')); s = await see(); res.steps.push(['مطفأ: الرئيسية بفترة الجهاز لا بأعلى فترة', '2026-12', s.p]);
    await page.goto(u('v=khayas&p=2024-05')); s = await see();
    res.steps.push(['مطفأ: فترةٌ لم تُحفظ ← يُقال ذلك ولا تُعرض غيرها', 'true', String(!s.p && s.t.includes('2024-05'))]);
    await page.screenshot({ path: OUT + '/not_saved.png' });
    await ctl('start'); await page.goto(u('v=stages&p=2026-11&c=' + encodeURIComponent('الكاستنج')));
    await step('عاد: رابطٌ محفوظ بلا العملية', ['2026-11', 'الكاستنج', '401.00']);
    await page.goto(u('v=stages&p=2024-05&c=' + encodeURIComponent('الكاستنج')));
    await step('متصل: شهرٌ بلا حركة يُعرض باسمه فارغاً', ['2024-05', 'الكاستنج', 'لا حركة في']);
    await page.goto(u('v=control')); s = await see(); res.steps.push(['رابطٌ قديم للوحة التحكم ← الرئيسية', 'true', String(!s.t.includes('لوحة التحكم') && s.p === '2026-12')]);
    await page.screenshot({ path: OUT + '/casting.png' });
    res.done = true;
  } catch (e) { res.error = String(e).slice(0, 400) + ' @ ' + page.url(); }
  console.log('RES ' + JSON.stringify(res));
  await browser.close();
})();
