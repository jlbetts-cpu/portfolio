// Gate: the quote ring, across a full slot step at three viewports — no photograph pixel under the quote's text, no
// photograph on photograph, every item inside the stage, hover eases the drift to a stop and leaving resumes it, and
// scrolling turns it faster than the drift. The hero's bento used to be half this gate; it is gone from the page, so
// its assertions are gone from here rather than left to pass on nothing.
// It stands on the page's own white with the same air over it as under it (2026-12-27, Jayden: "the back should just be like the background not that
// purple color"), to 4px.
// --self-test: gives it back its violet, and sets --ring-r to 90 and expects the photo-on-photo check to fail at 1440×900.
import { browser, open, report } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test');
const b = await browser();
const VP = selfTest ? [[1440, 900]] : [[1440, 900], [1024, 768], [390, 844], [320, 640]];
let allOk = true, violet = false;
for (const [w, h] of VP) {
  const pg = await open(b, w, h);
  if (selfTest) await pg.evaluate(() => document.documentElement.style.setProperty('--ring-r', '90'));
  if (selfTest) await pg.evaluate(() => { document.querySelector('#quote').style.background = '#F4F4FF'; });
  const ground = await pg.evaluate(() => { const q = document.querySelector('#quote'), s = q.querySelector('.ring__stage').getBoundingClientRect(), top = q.previousElementSibling.querySelector('.tell__row').getBoundingClientRect().bottom, foot = q.nextElementSibling.querySelector('.scene').getBoundingClientRect().top, bg = getComputedStyle(q).backgroundColor; return { white: bg === 'rgba(0, 0, 0, 0)' || bg === getComputedStyle(document.body).backgroundColor, over: Math.round(s.top - top), under: Math.round(foot - s.bottom) }; });
  const grounded = ground.white && Math.abs(ground.over - ground.under) <= 4; report(`ring ${w}×${h}: on the page's own white, the same air over it as under it`, grounded, JSON.stringify(ground)); if (selfTest) violet = !grounded;
  await pg.evaluate(() => { const s = document.querySelector('.ring__stage'); scrollTo(0, scrollY + s.getBoundingClientRect().top + s.offsetHeight / 2 - innerHeight / 2); });
  await pg.waitForTimeout(400);
  const res = await pg.evaluate(() => {
    const n = +getComputedStyle(document.documentElement).getPropertyValue('--ring-n') || 8;
    const items = [...document.querySelectorAll('.ring__item')];
    const stage = document.querySelector('.ring__stage').getBoundingClientRect();
    const boxes = [];
    for (const el of [document.querySelector('.ring__text'), document.querySelector('.ring__who')]) { const r = document.createRange(); r.selectNodeContents(el); for (const bx of r.getClientRects()) boxes.push(bx); }
    let copyHits = 0, photoHits = 0, outside = 0;
    for (let a = 0; a < 360 / n; a += 3) {
      window.__di.flow.set(a);
      for (const bx of boxes) for (let y = bx.top + 3; y < bx.bottom; y += 6) for (let x = bx.left + 3; x < bx.right; x += 6) {
        if (document.elementsFromPoint(x, y).some(e => e.classList && e.classList.contains('photo') && e.closest('.ring__item'))) { copyHits++; break; }
      }
      for (const it of items) {
        const ph = it.querySelector('.photo'); const r = ph.getBoundingClientRect();
        if (r.top < stage.top - 1 || r.bottom > stage.bottom + 1) outside++;
        const cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2, hw = (r.right - r.left) * .3, hh = (r.bottom - r.top) * .3;
        for (let y = cy - hh; y <= cy + hh; y += 6) for (let x = cx - hw; x <= cx + hw; x += 6) {
          if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) continue;
          const top = document.elementsFromPoint(x, y).find(e => e.classList && e.classList.contains('photo') && e.closest('.ring__item'));
          if (top && top !== ph) photoHits++;
        }
      }
    }
    return { copyHits, photoHits, outside };
  });
  const angle = () => pg.evaluate(() => window.__di.flow.angle);
  const a0 = await angle(); await pg.waitForTimeout(500); const a1 = await angle();
  const drifts = a1 - a0 > 0.5;
  await pg.locator('.ring__item .photo').nth(2).hover({ force: true }); await pg.waitForTimeout(1200);
  const held = await pg.evaluate(() => window.__di.flow.held);
  const h0 = await angle(); await pg.waitForTimeout(400); const h1 = await angle();
  const hoverStops = held && Math.abs(h1 - h0) < 0.05;
  // "away" has to be computed, not guessed: at 1024×768 the stage is 770px tall, so the top centre of the viewport —
  // where this used to move the pointer — is another ring photograph, and the flow stays held, correctly. Anything
  // further from the stage's centre than r + item/2 is clear of every item; the stage's corners always are.
  const away = await pg.evaluate(() => {
    const s = document.querySelector('.ring__stage').getBoundingClientRect();
    // the stage is two radii plus one circle tall, so half of it is the reach. Reading --ring-r and --ring-item gave
    // NaN on a phone, where the item is a clamp() and getPropertyValue hands back the unresolved string — every
    // corner then failed the test and the pointer was parked at [4,4] by the fallback, which only passed by luck.
    const reach = s.height / 2;
    const cx = s.left + s.width / 2, cy = s.top + s.height / 2;
    const corners = [[s.left + 4, s.top + 4], [s.right - 4, s.top + 4], [s.left + 4, s.bottom - 4], [s.right - 4, s.bottom - 4]];
    return corners.find(([x, y]) => Math.hypot(x - cx, y - cy) > reach + 8 && x > 0 && y > 0 && x < innerWidth && y < innerHeight) || [4, 4];
  });
  await pg.mouse.move(away[0], away[1]); await pg.waitForTimeout(900);
  const r0 = await angle(); await pg.waitForTimeout(400); const r1 = await angle();
  const resumes = r1 - r0 > 0.5;
  // the scroll's own part of the turn (2026-12-27): the drift goes the other way, and with the flow on true time it took back as much
  // as the frames were slow, so a sound page read 11.7 against the 12
  const pushed = () => pg.evaluate(() => window.__di.flow.scrollAngle);
  // a hand's scroll arrives a frame at a time: five 60px steps, 300px in all, turn it well past the drift. It was one
  // 300px scrollBy until 2026-10-16, when single jumps of more than 160px stopped pushing the flow as a scroll (Tab, an
  // anchor or find-in-page had spun the ring 81° at a jump): the old check would now be measuring a jump
  const s0 = await pushed(); await pg.evaluate(async () => { for (let i = 0; i < 5; i++) { scrollBy(0, -60); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); } }); await pg.waitForTimeout(700); const s1 = await pushed();
  const scrollTurns = Math.abs(s1 - s0) > 12;
  // and a jump is not a scroll: 900px in one event turns it no more than a brisk scroll would (160px, 14.4°) plus drift
  await pg.evaluate(() => { const s = document.querySelector('.ring__stage'); scrollTo(0, scrollY + s.getBoundingClientRect().top + s.offsetHeight / 2 - innerHeight / 2); }); await pg.waitForTimeout(1200);
  const j0 = await angle(); await pg.evaluate(() => scrollBy(0, 900)); await pg.waitForTimeout(900); const j1 = await angle();   // one way: a jump down and back would cancel itself out and could never fail
  const jumpDamped = Math.abs(j1 - j0) < 20;
  const ok = res.copyHits === 0 && res.photoHits === 0 && res.outside === 0 && drifts && hoverStops && resumes && scrollTurns && jumpDamped;
  allOk = allOk && ok;
  report(`ring ${w}×${h}`, ok, JSON.stringify({ ...res, drifts, hoverStops, resumes, scrollTurn: +(Math.abs(s1 - s0)).toFixed(1), jumpTurn: +(Math.abs(j1 - j0)).toFixed(1) }));
  await pg.close();
}
await b.close();
if (selfTest) { const caught = !allOk && violet; console.log(caught ? 'SELF-TEST OK: the injected overlap and the violet were both caught' : 'SELF-TEST FAILED: gate cannot fail'); process.exitCode = caught ? 0 : 1; }
