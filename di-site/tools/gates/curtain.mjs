// Gate: the curtain. On EVERY load two halves of cloth cover the page and part within three seconds, leaving nothing behind and
// a page that scrolls (2026-12-27, Jayden: "make sure the curtains come out with each reload"; it was the first load of a
// session until then, and this gate held a reload to showing none). Under reduced motion it never appears. The worst bug this could have is a site stranded behind it, so the timings are
// asserted from the DOM at the centre of the viewport, not from a class name.
// --self-test: pins the curtain visible with CSS and expects the "it parts" check to fail.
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
// clock is held here and let run by hand: a fifth of a second in it is shut, three seconds later it has gone.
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
await run(3000);
const late = await covers();
const gone = await pg.evaluate(() => !document.querySelector('.curtain') && getComputedStyle(document.documentElement).overflow !== 'hidden');
report('curtain: parts within 3s and leaves nothing behind', !late && gone, JSON.stringify({ stillCovering: late, removed: gone }));
// and again on a reload, twice, the same way: covered at once, gone three seconds later
for (const n of [1, 2]) {
  await pg.reload(); await new Promise((r) => setTimeout(r, 900)); await run(200); const again = { covers: await covers(), curtaining: await pg.evaluate(() => document.documentElement.classList.contains('curtaining')) };
  await run(3000); again.parted = !(await covers()) && await pg.evaluate(() => !document.querySelector('.curtain'));
  if (!selfTest) report(`curtain: it comes out again on reload ${n}`, again.covers && again.curtaining && again.parted, JSON.stringify(again));
}
await ctx.close();
// it waits for the type and never for the photographs (2026-10-16): with every image held back for five seconds the
// curtain still opens within 1.2s. It waited on four photographs a screen and more below the fold until then, and on a
// phone over slow 4G that held the whole page until 2.25s (median of twelve) for pictures nobody could yet see.
if (!selfTest) {
  const ctx3 = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const pg4 = await ctx3.newPage();
  await pg4.route(/\.(avif|webp|jpg|png)(\?|$)/, async (route) => { await new Promise(r => setTimeout(r, 5000)); try { await route.continue(); } catch {} });
  await pg4.addInitScript(() => { window.__opened = 0; new MutationObserver(() => { if (!window.__opened && document.querySelector('.curtain.is-open')) window.__opened = Math.round(performance.now()); }).observe(document, { subtree: true, attributes: true, attributeFilter: ['class'] }); });
  await pg4.goto(URL, { waitUntil: 'domcontentloaded' }); await pg4.waitForTimeout(2200);
  const opened = await pg4.evaluate(() => window.__opened);
  report('curtain: waits for the type, never for the photographs', opened > 0 && opened < 1200, `opened at ${opened}ms with every image held back`);
  await ctx3.close();
}
// reduced motion: never
const ctx2 = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
const pg3 = await ctx2.newPage();
await pg3.goto(URL); await pg3.waitForTimeout(400);
const reduced = await pg3.evaluate(() => document.documentElement.classList.contains('curtaining'));
report('curtain: none under reduced motion', !reduced);
await ctx2.close();
if (selfTest) { console.log(late || !gone ? 'SELF-TEST OK: the stuck curtain was caught' : 'SELF-TEST FAILED: nothing was caught'); process.exitCode = 0; }
await b.close();
