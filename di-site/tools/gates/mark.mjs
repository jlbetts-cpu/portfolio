// Gate: the hero's mark (2026-12-27, Jayden: "the logo to be more clear maybe like a dark space so the di can actually sit on
// something", "update the di logo movement to be more like clean", "i don't think the logo should be painted").
//   1. IT STANDS STILL. Nothing on it is animating once it has arrived, and a pointer crossing the page does not move it.
//      It was a tilt that followed the pointer everywhere and a glint every six seconds, and this gate held it to both.
//   2. IT ANSWERS A HAND. Point at it and the people go once round and come back to where they were, inside two seconds.
//   3. IT IS CLEAR. The brand's own seven colours (the star is the ring's gold), every one of them 3 to 1 or better on the dark of the stage behind it, read
//      from the pixels with the mark taken away. It is the clean vector and not a painted picture of it.
//   4. Under reduced motion, or with the page's motion paused, it never moves.
// --self-test: takes the backdrop's dark away and freezes the people; both have to be caught.
import { browser, open, report } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test'); const b = await browser(); let caught = 0;
const turn = (pg) => pg.evaluate(() => { const m = new DOMMatrixReadOnly(getComputedStyle(document.querySelector('.hero__mark .logo__people')).transform); return Math.round(Math.atan2(m.b, m.a) * 180 / Math.PI); });
const pg = await open(b, 1440, 900);
if (selfTest) await pg.addStyleTag({ content: '.hero__mark .logo__people{transform:none!important}.hero .scene__layer--stage{filter:brightness(3.4)}' });
const c = await pg.evaluate(() => { const r = document.querySelector('[data-mark]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
await pg.waitForTimeout(1800); const seen = [];
for (const [x, y] of [[1430, 200], [20, 700], [700, 90]]) { await pg.mouse.move(x, y, { steps: 5 }); await pg.waitForTimeout(250); seen.push(await turn(pg)); }
const idle = await pg.evaluate(() => document.querySelector('[data-mark]').getAnimations({ subtree: true }).filter((a) => a.playState === 'running' && a.timeline === document.timeline).length);      // on the clock: the scroll's own timeline (the mark goes with its landscape, 2026-12-27) moves nothing while nobody scrolls, and `seen` above would show it if it did
if (!selfTest) report('mark: stands still until it is pointed at', seen.every((a) => a === 0) && idle === 0, JSON.stringify({ seen, idle }));
await pg.mouse.move(c[0], c[1], { steps: 4 }); const going = []; for (let i = 0; i < 6; i++) { await pg.waitForTimeout(150); going.push(await turn(pg)); } await pg.waitForTimeout(1300); const rest = await turn(pg);
const answers = going.some((a) => Math.abs(a) > 20) && rest === 0; caught += !answers; report('mark: the people go once round, and stop where they were', answers, JSON.stringify({ going, rest }));
const cols = await pg.evaluate(() => [...document.querySelectorAll('.hero__mark .logo path')].map((p) => { const r = p.getBoundingClientRect(); return { n: p.getAttribute('class').replace('logo__', ''), c: getComputedStyle(p).fill.match(/[\d.]+/g).slice(0, 3).map(Number), r: [r.x, r.y, r.width, r.height].map(Math.round) }; }));
await pg.addStyleTag({ content: '.hero__mark{visibility:hidden}' }); await pg.waitForTimeout(150); const shot = (await pg.screenshot()).toString('base64');
const ratio = await pg.evaluate(async ([src, cols]) => { const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode(); const x = document.createElement('canvas').getContext('2d', { willReadFrequently: true }), f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }, L = (r, g, b) => .2126 * f(r) + .7152 * f(g) + .0722 * f(b);
  return cols.map((q) => { x.canvas.width = q.r[2]; x.canvas.height = q.r[3]; x.drawImage(im, -q.r[0], -q.r[1]); const d = x.getImageData(0, 0, q.r[2], q.r[3]).data, v = []; for (let i = 0; i < d.length; i += 4) v.push(L(d[i], d[i + 1], d[i + 2])); v.sort((a, b) => a - b); const g = v[Math.floor(v.length * .9)], l = L(...q.c); return [q.n, +((Math.max(l, g) + .05) / (Math.min(l, g) + .05)).toFixed(2)]; }); }, [shot, cols]);
const clear = ratio.every(([, r]) => r >= 3) && new Set(cols.map((q) => q.c.join())).size >= 7; caught += !clear; report("mark: the brand's own colours, each clear of the dark behind it", clear, ratio.map((q) => q.join(' ')).join(', '));
await pg.close();
if (!selfTest) {
  for (const how of ['reduced', 'paused']) { const q = await open(b, 1440, 900, { reduced: how === 'reduced' }); if (how === 'paused') await q.evaluate(() => document.documentElement.classList.add('motion-paused')); await q.mouse.move(c[0], c[1], { steps: 4 }); const m = []; for (let i = 0; i < 4; i++) { await q.waitForTimeout(150); m.push(await turn(q)); } report(`mark: never moves when motion is ${how}`, m.every((a) => a === 0), m.join(' ')); await q.close(); }
}
await b.close(); if (selfTest) { console.log(caught === 2 ? 'SELF-TEST OK: the frozen mark and the lost dark were both caught' : 'SELF-TEST FAILED: gate cannot fail'); process.exitCode = caught === 2 ? 0 : 1; }
