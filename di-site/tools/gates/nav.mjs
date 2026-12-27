// Gate: the header is words in the sky, then a clean sheet (2026-12-27, Jayden: "the header should become a clean sheet on
// scroll"). At the top of the page it is white words with no ground and no edge. From the first turn of a scroll it stands on a
// white sheet, the whole width, no blur, one hairline under it, its words in the ink; and it stays there, going down, coming
// up, and over every painting on the way, until the page is back at its top. This gate held the opposite until that day (it
// left going down, came back going up and turned bare again over a painting), so those checks are changed with the decision.
// It must not flicker at the edge, and since it is always there, nothing the keyboard reaches may be left underneath it.
// Since 2026-10-14 it also shows where you are (his pick): the link for the section being read is the second weight,
// with aria-current, and nothing else. Read at eight places down the page at 1440: nothing on the hero, About on either
// About section, nothing on the ring, The 3-5-3, China and Testimonials on their own, Contact at the foot. No link changes width by
// as much as 0.1px between any of them (each holds its 600 width invisibly), and the labels stay on the name's centre
// line (it slipped 4.85px below it once, the first time the width was held).
// IT TAKES YOU THERE (2026-12-27, Jayden: "make sure the header also makes you be able to go to sections easily"). Every section with a
// name has a link, in the page's order, the same in the header and in the menu. Each one is really clicked, at four sizes, and has to
// leave that section's title whole on the screen, 32 to 130px under the header (it was 9 on a tablet and 178 on a phone), with its link marked.
// The foot of the page is as high as it can go. The menu closes behind you. The
// header's words stay on one line, inside the column, with 16px or more between the name and the first link; where they cannot, the menu has them.
// --self-test: "buried" makes every jump stop 260px too low, which "goes" must catch. Before that, a header that never hears the scroll, which must fail; then strips aria-current as it is set ("unmarked") and drops the held width ("shifts"), and expects "where" to
// fail on each.
import { browser, open, report } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test');
const b = await browser();
let allOk = true;
for (const [w, h] of [[1440, 900], [390, 844]]) {
  const pg = await open(b, w, h);
  if (selfTest) await pg.evaluate(() => { const n = document.querySelector('#nav'); n.classList.remove = () => {}; n.classList.toggle = () => {}; });
  const st = () => pg.evaluate(() => {
    const n = document.querySelector('#nav'), r = n.getBoundingClientRect(), cs = getComputedStyle(n), sh = getComputedStyle(n, '::before'), low = new DOMMatrix(sh.transform).m42;
    return { fixed: cs.position === 'fixed' && r.top === 0 && Math.round(r.width) >= innerWidth - 20, bare: low <= -r.height && cs.color === 'rgb(255, 255, 255)' && /, 0\)$/.test(cs.backgroundColor), sheet: low === 0 && sh.opacity === '1' && sh.backgroundColor === 'rgb(255, 255, 255)' && sh.backdropFilter === 'none' && sh.boxShadow !== 'none' && cs.color !== 'rgb(255, 255, 255)' };
  });
  const at = async (y) => { await pg.evaluate(v => scrollTo(0, v), y); await pg.waitForTimeout(500); return st(); };
  const top = await st(), ys = await pg.evaluate(() => ['#about', '.breath', '.close'].map((q) => Math.round(document.querySelector(q).getBoundingClientRect().top + scrollY)));
  const first = await at(24), down = await at(ys[0] + 300), sky = await at(ys[1] + 40), night = await at(ys[2] + 40), up = await at(ys[1] - 200), back = await at(0);
  // the edge: a finger resting there, a few pixels either way, changes it once and not again
  const flips = await pg.evaluate(async () => { let n = 0; const o = new MutationObserver((l) => { n += l.length; }); o.observe(document.querySelector('#nav'), { attributes: true, attributeFilter: ['class'] }); for (const y of [12, 18, 13, 17, 12, 18, 10, 17]) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } o.disconnect(); return n; });
  // the keyboard, backwards up the page, where the sheet would cover what it reaches
  await pg.evaluate((y) => { scrollTo(0, y); const l = [...document.querySelectorAll('main a, main button, footer a')].filter((e) => e.getClientRects().length && !e.closest('dialog')); l[l.length - 1].focus(); }, ys[2]);
  let under = 0; for (let i = 0; i < 14; i++) { await pg.keyboard.press('Shift+Tab'); await pg.waitForTimeout(40); under += await pg.evaluate(() => { const e = document.activeElement; if (!e || e.closest('#nav, dialog') || e === document.body) return 0; const r = e.getBoundingClientRect(); return r.top < document.querySelector('#nav').getBoundingClientRect().height - 1 && r.bottom > 0 && r.height < innerHeight * .6 ? 1 : 0; }); }
  const r = { fixed: top.fixed && down.fixed, bareAtTheTop: top.bare, sheetFromTheFirstTurn: first.sheet, staysGoingDown: down.sheet, staysOverAPainting: sky.sheet && night.sheet, staysComingUp: up.sheet, bareAgainAtTop: back.bare, steadyAtTheEdge: flips <= 1, nothingUnderIt: under === 0 };
  const ok = Object.values(r).every(Boolean);
  allOk = allOk && ok;
  report(`nav ${w}×${h}`, ok, JSON.stringify(r));
  await pg.close();
}
// under reduced motion it must still come: it just must not slide
const pg = await open(b, 1440, 900, { reduced: true });
const look = () => pg.evaluate(() => { const c = getComputedStyle(document.querySelector('#nav'), '::before'); return [c.transform, c.opacity]; }); const rt = await look();
await pg.evaluate(() => scrollTo(0, 1400)); await pg.waitForTimeout(500); const rs = await look();
const rmOk = rt[0] === 'none' && rt[1] === '0' && rs[0] === 'none' && rs[1] === '1';
if (!selfTest) { allOk = allOk && rmOk; report('nav (reduced): the sheet comes without sliding', rmOk, JSON.stringify({ top: rt, scrolled: rs })); }
await pg.close();
// The brand is the black-and-white logo and the name (2026-10-13, "can we just use the black and white di logo"): one
// small copy of the mark, in the ink and nothing else. It was the name alone from 2026-10-03, because the coloured
// mark at 26px beside a bold wordmark did not hold; this gate asserted that until he asked for the logo back.
if (!selfTest) {
  const lp = await open(b, 1440, 900);
  const lo = await lp.evaluate(() => ({ inHeader: document.querySelectorAll('.nav [data-theme-set], .nav [data-theme-toggle]').length, inFooter: document.querySelectorAll('#contact [data-theme-set]').length, markInBrand: document.querySelectorAll('.nav__brand svg').length, markInk: (() => { const g = document.querySelector('.nav__brand svg'); return !!g && getComputedStyle(g).color === getComputedStyle(document.querySelector('.nav__brand')).color && !!g.querySelector('use[href="#mark"]'); })(), brand: document.querySelector('.nav__brand').textContent.trim() }));
  const loOk = lo.inHeader === 0 && lo.inFooter === 0 && lo.markInBrand === 1 && lo.markInk && lo.brand === 'Developmental Improvisation';
  allOk = allOk && loOk;
  report('nav: the brand is the black-and-white logo and the name; no theme switch anywhere (light only)', loOk, JSON.stringify(lo));
  await lp.close();
}
// where you are
const where = async (bug) => {
  const wp = await open(b, 1440, 900);
  if (bug === 'unmarked') await wp.evaluate(() => { new MutationObserver(() => document.querySelectorAll('[aria-current]').forEach(a => a.removeAttribute('aria-current'))).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['aria-current'] }); });
  if (bug === 'shifts') await wp.addStyleTag({ content: '.nav__links a::after { content: none !important; }' });
  const sec = await wp.evaluate(() => Object.fromEntries(['#about', '#founder', '#quote', '#method', '#china', '#voices'].map(s => [s, document.querySelector(s).getBoundingClientRect().top + scrollY])));
  const H = await wp.evaluate(() => document.documentElement.scrollHeight);
  const want = [['top', 0, ''], ['about', sec['#about'] + 100, 'About'], ['founder', sec['#founder'] + 300, 'About'], ['ring', sec['#quote'] + 200, ''], ['method', sec['#method'] + 900, 'The 3-5-3'], ['china', sec['#china'] - 100, 'China'], ['voices', sec['#voices'] - 200, 'Testimonials'], ['foot', H, 'Contact']];
  const seen = [], widths = [];
  for (const [n, y, cur] of want) {
    await wp.evaluate(v => scrollTo(0, v), y); await wp.waitForTimeout(900);
    const r = await wp.evaluate(() => { const ls = [...document.querySelectorAll('.nav__links a')]; return { cur: ls.filter(a => a.hasAttribute('aria-current')).map(a => a.textContent).join(','), bold: ls.filter(a => getComputedStyle(a).fontWeight === '600').map(a => a.textContent).join(','), w: ls.map(a => a.getBoundingClientRect().width) }; });
    seen.push([n, r.cur, r.cur === cur && r.bold === cur]); widths.push(r.w);
  }
  const still = widths.every(ws => ws.every((x, i) => Math.abs(x - widths[0][i]) < 0.1));
  const level = await wp.evaluate(() => { const c = (n) => { const rg = document.createRange(); rg.selectNodeContents(n); const r = rg.getBoundingClientRect(); return r.top + r.height / 2; }; const t = [...document.querySelector('.nav__brand').childNodes].find(n => n.nodeType === 3 && n.textContent.trim()); return Math.max(...[...document.querySelectorAll('.nav__links a')].map(a => Math.abs(c(a) - c(t)))); });
  const ok = seen.every(x => x[2]) && still && level < 0.5;
  report(`nav: shows where you are${bug ? ' [' + bug + ']' : ''}`, ok, JSON.stringify({ seen: seen.map(x => x[0] + ':' + (x[1] || '-')).join(' '), still, level: +level.toFixed(2) }));
  await wp.close();
  return ok;
};
if (!selfTest) allOk = (await where()) && allOk;
// it takes you there
const PLACES = [['About', '#aboutTitle'], ['The 3-5-3', '#methodTitle'], ['China', '#chinaTitle'], ['Testimonials', '#voicesTitle'], ['Contact', '#contact .foot__col:last-child .foot__head']];
const goes = async (w, h, bug) => {
  const gp = await open(b, w, h); if (bug) await gp.addStyleTag({ content: 'section[id], footer[id] { scroll-margin-top: -260px !important; }' });
  const shown = await gp.evaluate(() => getComputedStyle(document.querySelector('.nav__links')).display !== 'none'), bad = [], at = [];
  const names = await gp.evaluate((q) => [...document.querySelectorAll(q)].map(a => a.textContent), shown ? '.nav__links a' : '.sheet__links a');
  for (const [name, title] of PLACES) {
    await gp.evaluate(() => scrollTo(0, 0)); await gp.waitForTimeout(150); if (!shown) { await gp.click('.nav__menu'); await gp.waitForTimeout(350); }
    await gp.click(`${shown ? '.nav__links' : '.sheet__links'} a:text-is("${name}")`); await gp.waitForTimeout(750);
    const q = await gp.evaluate((t) => { const r = document.querySelector(t).getBoundingClientRect(), n = document.querySelector('.nav__bar').getBoundingClientRect(); return { clear: Math.round(r.top - n.bottom), room: Math.round(innerHeight - r.bottom), cur: (document.querySelector('.nav__links [aria-current]') || {}).textContent, open: document.querySelector('#menuSheet').open }; }, title);
    at.push(`${name} ${q.clear}`); if (q.clear < 32 || q.clear > (name === 'Contact' ? 1e4 : 130) || q.room < 0 || q.cur !== name || q.open) bad.push([name, q]);
  }
  const fit = await gp.evaluate(() => { const bar = document.querySelector('.nav__bar').getBoundingClientRect(), kids = [...document.querySelectorAll('.nav__brand, .nav__links a, .nav__subscribe, .nav__menu')].filter(e => e.offsetWidth).map(e => e.getBoundingClientRect()), ls = [...document.querySelectorAll('.nav__links a')].filter(e => e.offsetWidth); return { apart: Math.round(kids[1].left - kids[0].right), over: Math.round(Math.max(...kids.map(k => k.right)) - innerWidth), lines: ls.every(a => { const g = document.createRange(); g.selectNodeContents(a); return g.getClientRects().length <= 1; }) }; });
  const ok = bad.length === 0 && names.join() === PLACES.map(x => x[0]).join() && fit.apart >= (w < 360 ? 0 : 16) && fit.over <= 0 && fit.lines;
  report(`nav: ${shown ? 'the header' : 'the menu'} takes you to every section, ${w}×${h}${bug ? ' [' + bug + ']' : ''}`, ok, JSON.stringify({ 'title below the header by': at.join(', '), ...fit, bad })); await gp.close(); return ok;
};
if (!selfTest) for (const [w, h] of [[1440, 900], [1000, 700], [820, 1180], [390, 844]]) allOk = (await goes(w, h)) && allOk;
const goesCaught = selfTest ? !(await goes(1440, 900, 'buried')) : true;
const whereCaught = selfTest ? !(await where('unmarked')) && !(await where('shifts')) : true;
await b.close();
if (selfTest) { const caught = !allOk && whereCaught && goesCaught; console.log(caught ? 'SELF-TEST OK: the frozen header, the unmarked link, the shifting width and the buried titles were each caught' : 'SELF-TEST FAILED: gate cannot fail'); process.exitCode = caught ? 0 : 1; }
