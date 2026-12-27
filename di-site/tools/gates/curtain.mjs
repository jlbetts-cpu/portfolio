// Gate: the curtain. On EVERY load two halves of cloth cover the page while the site loads, and part, leaving nothing behind and
// a page that scrolls (2026-12-27, Jayden: "make sure the curtains come out with each reload"; it was the first load of a
// session until then, and this gate held a reload to showing none). Under reduced motion it never appears. The worst bug this could have is a site stranded behind it, so the timings are
// asserted from the DOM at the centre of the viewport, not from a class name.
// THE SITE LOADS BEHIND IT (2026-12-27, Jayden: "the site should load when the curtains are closed so it doesnt lag load when you are
// in the site"). From 2026-10-16 this gate held the opposite: open within 1.2s whatever had not come, which left 99 files and 7.2 MB
// to arrive under the visitor's scroll. Now: a trip down the page after it opens fetches nothing, and on a computer hands the graphics
// card nothing; it opens as soon as that is so; and it is never shut past five seconds, with every picture held back.
// AND IT IS SHARP, AND IT COVERS. The cloth was drawn 300 by 150 for a day, stretched over the window, and a pixel of the page showed down
// both edges, and every check here was green: crimson at six places is not a curtain. Its size is measured now, and its edges read.
// --self-test: pins the curtain visible with CSS and expects the "it parts" check to fail; then opens it before anything has loaded.
import { browser, report } from './_lib.mjs';
import { createRequire } from 'node:module';
// the Playwright this machine has: a path into one session's scratch folder stopped every gate in the next (2026-12-27)
const { chromium } = createRequire(process.env.NODE_MODULES || '/opt/node22/lib/node_modules/')('playwright');
const URL = process.env.DI_URL || 'http://127.0.0.1:4611/index.html';
const selfTest = process.argv.includes('--self-test');
const b = await browser();
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
const pg = await ctx.newPage();
// ON THE PAGE'S OWN CLOCK (2026-12-27): a picture of the window takes up to two seconds on a machine without a graphics card,
// longer than the curtain stays shut, so a check against the wall's clock was a race it lost one time in three. The page's
// clock is held here and let run by hand: a fifth of a second in it is shut, seven and a half later (five at the most, and the opening) it has gone.
await pg.clock.install({ time: 1000 }); await pg.clock.pauseAt(1500);
const run = async (ms) => { for (let t = 0; t < ms; t += 40) await pg.clock.runFor(40); await pg.evaluate(() => 0); };
// the injected bug is the only one that matters: the curtain never leaves. Both of its exits are broken —
// the halves cannot travel and the node cannot be removed — and the gate must notice.
if (selfTest) await pg.addInitScript(() => {
  const rm = Element.prototype.remove;
  Element.prototype.remove = function () { if (this.classList && this.classList.contains('curtain')) return; return rm.call(this); };
  addEventListener('DOMContentLoaded', () => { const st = document.createElement('style'); st.textContent = '.curtain,.curtaining .curtain{display:block !important} .curtain__half{transform:none !important}'; document.head.appendChild(st); });
});
await pg.goto(URL); await new Promise((r) => setTimeout(r, 900)); await run(200);
// covered at once, before anything has settled. READ FROM THE SCREEN since the curtain is cloth on a canvas (2026-12-27): it
// was the box of each flat half, and those are put away the moment the cloth is up, so the old check called a curtain that
// filled the window "not covering". Crimson at six places across the window, clear of the mark in the middle, is a curtain.
const covers = async () => {
  const src = (await pg.screenshot()).toString('base64');
  return pg.evaluate(async (src) => { const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.drawImage(im, 0, 0); return [[.1, .2], [.3, .5], [.47, .15], [.53, .85], [.7, .5], [.9, .8]].every(([u, v]) => { const d = x.getImageData(u * im.width - 6, v * im.height - 6, 12, 12).data; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } return r > g * 2 && r > b * 1.25 && r / 144 > 40; }); }, src);
};
const early = await covers();
const locked = await pg.evaluate(() => getComputedStyle(document.documentElement).overflow === 'hidden');
report('curtain: covers the page on the first load, and the page cannot scroll behind it', early && locked, JSON.stringify({ early, locked }));
await run(7600);
const late = await covers();
const gone = await pg.evaluate(() => !document.querySelector('.curtain') && getComputedStyle(document.documentElement).overflow !== 'hidden');
report('curtain: parts, five seconds after the page began at the latest, and leaves nothing behind', !late && gone, JSON.stringify({ stillCovering: late, removed: gone }));
// and again on a reload, twice, the same way: covered at once, and gone
for (const n of [1, 2]) {
  await pg.reload(); await new Promise((r) => setTimeout(r, 900)); await run(200); const again = { covers: await covers(), curtaining: await pg.evaluate(() => document.documentElement.classList.contains('curtaining')) };
  await run(7600); again.parted = !(await covers()) && await pg.evaluate(() => !document.querySelector('.curtain'));
  if (!selfTest) report(`curtain: it comes out again on reload ${n}`, again.covers && again.curtaining && again.parted, JSON.stringify(again));
}
await ctx.close();
// THE SITE IS LOADED WHEN IT OPENS. A real load on the wall's clock, then a trip down the page, on a computer and on a phone.
const SPY = (early) => { sessionStorage.setItem('di:curtain', 'on'); performance.setResourceTimingBufferSize(2000); const W = window.__w = { up: [] }; document.addEventListener('di:open', () => { W.open = performance.now(); });
  const P = WebGL2RenderingContext.prototype; for (const k of ['texImage2D', 'bufferData', 'linkProgram']) { const o = P[k]; P[k] = function (...a) { W.up.push(performance.now()); return o.apply(this, a); }; }
  new MutationObserver(() => { const c = document.querySelector('.curtain__cloth'); if (c && c.width !== 300 && !W.cloth) W.cloth = [c.width, c.height, innerWidth, innerHeight]; if (c && !W.first) W.first = 1; }).observe(document, { subtree: true, childList: true, attributes: true });
  if (early) { document.addEventListener('DOMContentLoaded', () => { Object.defineProperty(window, 'DIThings', { get: () => undefined }); Object.defineProperty(window, 'DIBreeze', { get: () => undefined }); }, { capture: true, once: true }); } };
const trip = async (w, h, phone, bug) => {
  const c = await b.newContext({ viewport: { width: w, height: h }, isMobile: phone, hasTouch: phone, deviceScaleFactor: phone ? 2 : 1 }), p = await c.newPage(); await p.addInitScript(SPY, bug === 'early');
  await p.goto(URL, { waitUntil: 'commit' }); await p.waitForSelector('.curtain.is-cloth', { state: 'attached' }); const edge = await p.screenshot(); await p.waitForFunction(() => window.__w.open && !document.querySelector('.curtain'), null, { timeout: 15000 });
  await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; const H = document.documentElement.scrollHeight - innerHeight; for (let i = 0; i <= 16; i++) { scrollTo(0, H * i / 16); await new Promise((r) => setTimeout(r, 420)); } });
  const r = await p.evaluate(() => { const W = window.__w, late = performance.getEntriesByType('resource').filter((e) => e.startTime > W.open && e.transferSize > 0).map((e) => e.name.replace(/\?.*/, '').split('/').pop()); return { open: Math.round(W.open), late: late.length, eg: late.slice(0, 3), uploads: W.up.filter((t) => t > W.open + 50).length, cloth: W.cloth || [300, 150, innerWidth, innerHeight] }; });
  // the outermost column of points on either side, all the way down: cloth, which is never as green as it is red
  const src = edge.toString('base64'); r.showing = await p.evaluate(async (src) => { const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode(); const k = document.createElement('canvas'); k.width = im.width; k.height = im.height; const x = k.getContext('2d'); x.drawImage(im, 0, 0); let n = 0; for (const X of [0, im.width - 1]) { const d = x.getImageData(X, 0, 1, im.height).data; for (let y = 0; y < im.height; y++) if (d[y * 4 + 1] > d[y * 4] * .9 && d[y * 4] > 24) n++; } return n; }, src);
  await c.close(); return r;
};
const [desk, hand] = selfTest ? [await trip(1280, 800, false, 'early'), null] : [await trip(1280, 800, false), await trip(390, 844, true)];
report(`curtain: when it opens on a computer the site is in: nothing is fetched and nothing is handed to the graphics card on the way down${selfTest ? ' [early]' : ''}`, desk.late === 0 && desk.uploads === 0 && desk.open < 5300, JSON.stringify(desk));
const earlyCaught = desk.late > 0 || desk.uploads > 0;
if (!selfTest) {
  report('curtain: when it opens on a phone the site is in: nothing is fetched on the way down', hand.late === 0 && hand.open < 5300, JSON.stringify(hand));
  report('curtain: the cloth is drawn at the size of the window, and no page shows at its edges', [desk, hand].every((r) => r.cloth[0] >= r.cloth[2] * .95 && r.cloth[1] >= r.cloth[3] * .95 && r.showing === 0), JSON.stringify([desk.cloth, desk.showing, hand.cloth, hand.showing]));
}
// and never past five seconds: with every image held back for twenty it opens all the same, on what it has
if (!selfTest) {
  const ctx3 = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const pg4 = await ctx3.newPage();
  await pg4.route(/\.(avif|webp|jpg|png)(\?|$)/, async (route) => { await new Promise(r => setTimeout(r, 20000)); try { await route.continue(); } catch {} });
  await pg4.addInitScript(() => { window.__opened = 0; new MutationObserver(() => { if (!window.__opened && document.querySelector('.curtain.is-open')) window.__opened = Math.round(performance.now()); }).observe(document, { subtree: true, attributes: true, attributeFilter: ['class'] }); });
  await pg4.goto(URL, { waitUntil: 'domcontentloaded' }); await pg4.waitForTimeout(5800);
  const opened = await pg4.evaluate(() => window.__opened);
  report('curtain: never shut past five seconds, whatever has not come', opened > 4500 && opened < 5500, `opened at ${opened}ms with every image held back`);
  await ctx3.close();
}
// reduced motion: never
const ctx2 = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
const pg3 = await ctx2.newPage();
await pg3.goto(URL); await pg3.waitForTimeout(400);
const reduced = await pg3.evaluate(() => document.documentElement.classList.contains('curtaining'));
report('curtain: none under reduced motion', !reduced);
await ctx2.close();
if (selfTest) { const ok = (late || !gone) && earlyCaught; console.log(ok ? 'SELF-TEST OK: the stuck curtain was caught, and the one that opened on an empty house' : 'SELF-TEST FAILED: something was not caught'); process.exitCode = ok ? 0 : 1; }
await b.close();
