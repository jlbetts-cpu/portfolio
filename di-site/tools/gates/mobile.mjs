// Gate: the page on a phone, emulated as one — touch, no hover, a coarse pointer, 3x pixels — at 320, 360 and 390.
// What a desktop viewport squeezed to 390px cannot show:
//   sticky hover   every :hover rule sits inside @media (hover: hover), read from the live CSSOM, and a photograph
//                  that was tapped open is not left scaled once the lightbox closes
//   no zoom        the email fields are 16px on a coarse pointer, or iOS zooms the page in on focus and stays there
//   no flash       the system tap highlight is off; every control has its own press
//   the ring       all eight circles whole and inside the screen, at every turn of the slot
//   the footer     no panel; the sign-up field runs the column's full width
//   the reel       a touch does not freeze it (a scroll gesture can start on it)
//   scroll lock    the page under an open modal does not scroll, and scrolls again once it closes
//   the quotes     a stack on hairlines, no boxes, each the column's width, nothing scrolling sideways
// --self-test: adds an ungated :hover rule, which the sticky-hover check must catch.
import { browser, report, URL } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test');
const b = await browser();
for (const [w, h] of (selfTest ? [[390, 844]] : [[390, 844], [360, 780], [320, 640]])) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const pg = await ctx.newPage();
  await pg.addInitScript(() => { try { sessionStorage.setItem('di:curtain', 'off'); } catch {} });
  await pg.goto(URL); await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; });
  if (selfTest) await pg.addStyleTag({ content: '.btn--primary:hover { background: red; }' });
  await pg.waitForTimeout(500);
  const env = await pg.evaluate(() => ({ coarse: matchMedia('(pointer: coarse)').matches, noHover: matchMedia('(hover: none)').matches }));
  // every :hover selector in a style rule that is not inside a (hover: hover) media block. The one exception is the
  // --t timing rule, which changes no appearance and so cannot stick.
  const ungated = await pg.evaluate(() => {
    const out = [];
    const walk = (rules, gated) => { for (const r of rules) {
      if (r.media) walk(r.cssRules, gated || /hover:\s*hover/.test(r.media.mediaText));
      else if (r.cssRules && !r.selectorText) walk(r.cssRules, gated);
      else if (r.selectorText && /:hover/.test(r.selectorText) && !gated && !/^\s*--t:/.test(r.style.cssText)) out.push(r.selectorText.slice(0, 60));
    } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules, false); } catch {} }
    return out;
  });
  const inputs = await pg.evaluate(() => [...document.querySelectorAll('.input')].map(i => parseFloat(getComputedStyle(i).fontSize)));
  const tapHL = await pg.evaluate(() => getComputedStyle(document.documentElement).webkitTapHighlightColor);
  // tap a section photograph open, close the lightbox, and look at the photograph that opened it
  await pg.evaluate(() => document.querySelector('.tell__figure').scrollIntoView({ block: 'center' })); await pg.waitForTimeout(400);
  await pg.tap('.tell__figure .photo__open'); await pg.waitForTimeout(700);
  const locked = await pg.evaluate(() => getComputedStyle(document.documentElement).overflowY === 'hidden');
  await pg.tap('.lightbox__close'); await pg.waitForTimeout(700);
  const unlocked = await pg.evaluate(() => getComputedStyle(document.documentElement).overflowY !== 'hidden');
  const after = await pg.evaluate(() => getComputedStyle(document.querySelector('.tell__figure .photo img')).transform);
  const notStuck = after === 'none' || new DOMMatrixReadOnly(after).isIdentity;
  // the ring, across one slot of its turn
  const ring = await pg.evaluate(async () => {
    document.querySelector('.ring__stage').scrollIntoView({ block: 'center' });
    await new Promise(r => setTimeout(r, 300));
    let out = 0;
    for (let a = 0; a < 45; a += 5) { window.__di.flow.set(a); for (const p of document.querySelectorAll('.ring__item .photo')) { const r = p.getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth) out++; } }
    return out;
  });
  // everything in the header is on the screen, whole (2026-12-27: at 320 the menu button hung 22px off its right edge, and every gate passed)
  const off = await pg.evaluate(() => [...document.querySelectorAll('.nav__brand, .nav__menu')].map((e) => { const r = e.getBoundingClientRect(); const g = [...e.querySelectorAll('svg')].map((v) => v.getBoundingClientRect()).filter((q) => q.width); return [r.left, ...g.map((q) => q.left)].some((x) => x < 0) || [e.matches('.nav__brand') ? r.right : r.right - 10, ...g.map((q) => q.right)].some((x) => x > document.documentElement.clientWidth) || (e.matches('.nav__brand') && r.right > document.querySelector('.nav__menu').getBoundingClientRect().left) ? e.className : ''; }).filter(Boolean));
  // the footer sits on the page — no panel, no box — and the sign-up field and its button run the column's width
  const foot = await pg.evaluate(() => {
    const body = document.querySelector('.close__body'), cs = getComputedStyle(body), col = document.querySelector('#contact .container');
    const pad = parseFloat(getComputedStyle(col).paddingLeft) + parseFloat(getComputedStyle(col).paddingRight);
    return { panel: cs.backgroundColor !== 'rgba(0, 0, 0, 0)', card: Math.round(document.querySelector('#nl-email').getBoundingClientRect().width), column: Math.round(col.getBoundingClientRect().width - pad) };
  });
  // a touch on the reel must not hold the flow
  const held = await pg.evaluate(async () => {
    const g = document.querySelector('[data-reel]'); g.scrollIntoView({ block: 'center' });
    await new Promise(r => setTimeout(r, 200));
    const rc = g.getBoundingClientRect();
    return { x: rc.left + rc.width / 2, y: rc.top + rc.height / 2 };
  });
  await pg.touchscreen.tap(held.x, held.y); await pg.waitForTimeout(300);
  const lbOpen = await pg.evaluate(() => document.querySelector('#lightbox').open);
  // it closes back into its frame over 360ms (since 2026-10-14), so wait for it to have closed rather than a fixed 500ms
  if (lbOpen) { await pg.tap('.lightbox__close'); await pg.waitForFunction(() => !document.querySelector('#lightbox').open, null, { timeout: 5000 }).catch(() => {}); await pg.waitForTimeout(250); }
  const keys = await pg.evaluate(() => window.__di.flow.holdKeys.filter(k => k !== 'offscreen'));
  // the quotes on a phone: a stack, each the column's width, nothing scrolling sideways. Until 2026-11-19 this also
  // demanded no ground behind any quote ("no cards on the testimonials", 2026-10-13); Jayden reversed that ("A: tiles"),
  // so it now demands the opposite and stays able to fail: every quote a tile on one and the same ground, never a
  // half-boxed stack and never loose type
  const row = await pg.evaluate(() => {
    const v = document.querySelector('.voices'), col = document.querySelector('#voices .container');
    const w = col.getBoundingClientRect().width - parseFloat(getComputedStyle(col).paddingLeft) - parseFloat(getComputedStyle(col).paddingRight);
    const items = [...v.children].map(c => Math.round(c.getBoundingClientRect().width));
    return { sideways: v.scrollWidth > v.clientWidth + 1, items, column: Math.round(w), tiled: (() => { const g = [...v.children].map(c => getComputedStyle(c).backgroundColor); return g[0] !== 'rgba(0, 0, 0, 0)' && g.every(x => x === g[0]); })() };
  });
  const swipes = !row.sideways && row.tiled && row.items.every(x => Math.abs(x - row.column) <= 1);
  const ok = env.coarse && env.noHover && ungated.length === 0 && inputs.every(f => f >= 16) && /rgba\(0, 0, 0, 0\)|transparent/.test(tapHL) && locked && unlocked && notStuck && ring === 0 && !foot.panel && Math.abs(foot.card - foot.column) <= 1 && keys.length === 0 && swipes && off.length === 0;
  report(`mobile ${w}×${h}`, ok, JSON.stringify({ ...env, ungated, inputs, tapHL, locked, unlocked, notStuck, ringOut: ring, ...foot, holds: keys, quotes: row }));
  await ctx.close();
}
await b.close();
if (selfTest) { const caught = process.exitCode === 1; console.log(caught ? 'SELF-TEST OK: the ungated hover was caught' : 'SELF-TEST FAILED: gate cannot fail'); process.exitCode = caught ? 0 : 1; }
