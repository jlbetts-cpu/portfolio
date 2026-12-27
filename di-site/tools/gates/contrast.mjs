// Gate: every visible text node's computed colour against its effective background ≥ 4.5:1 (≥ 3:1 at ≥ 24px), from the DOM,
// in the light theme, the only one since 2026-10-13. The inverted sign-up card and the raised closing field are ordinary background-colours, so the same walk covers them.
// --self-test: paints the smallest type (the quote's name, the copyright) in the ground colour and expects the walk to fail.
import { browser, open, report, PAINT } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test');
const b = await browser();
let worstAll = 99, failed = 0;
// light only since 2026-10-13 (dark only for the day before): the page has one theme to reach
for (const theme of ['light']) {
  const pg = await open(b, 1440, 900, { theme });
  // it painted --ink-3 until 2026-10-13, when the page stopped setting any text in --ink-3 and the injection fell on
  // nothing: "SELF-TEST FAILED: nothing was caught". It now paints the smallest type on the page, the quote's name and
  // the copyright, in the ground colour, which no future token rename can route around.
  if (selfTest) await pg.evaluate(() => { const st = document.createElement('style'); st.textContent = `.ring__who, .foot__copy { color: ${getComputedStyle(document.body).backgroundColor} !important; }`; document.head.append(st); });
  await pg.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 100)); } });
  const r = await pg.evaluate((PAINT) => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
    const parse = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
    const lum = ([r, g, b]) => { const f = c => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
    const over = (fg, bg) => { const a = fg[3]; return [0, 1, 2].map(i => fg[i] * a + bg[i] * (1 - a)); };
    const base = parse(getComputedStyle(document.body).backgroundColor).slice(0, 3);
    const bgOf = el => { let bg = base; const chain = []; for (let e = el; e; e = e.parentElement) chain.unshift(e); for (const e of chain) { const c = parse(getComputedStyle(e).backgroundColor); if (c[3] > 0) bg = over(c, bg); } return bg; };
    const bad = []; let n = 0, worst = 99;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node; while ((node = walker.nextNode())) {
      const t = node.textContent.trim(); if (!t) continue; const el = node.parentElement;
      if (el.closest('script, style, svg, .sr-only, dialog:not([open]), [aria-hidden=true]')) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
      // white words on a painting have no ground in the DOM: paint.mjs measures them against the pixels behind them (2026-12-27)
      const place = el.closest(PAINT); let own = false; for (let e = el; e && e !== place; e = e.parentElement) if (parse(getComputedStyle(e).backgroundColor)[3] > .9) own = true; if (place && !own) continue;
      const fg = over(parse(cs.color), bgOf(el)); const bg = bgOf(el);
      const L1 = lum(fg), L2 = lum(bg); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
      const need = parseFloat(cs.fontSize) >= 24 ? 3 : 4.5; n++;
      if (ratio < need) bad.push(`${t.slice(0, 24)} ${ratio.toFixed(2)}:1`);
      if (ratio < worst) worst = ratio;
    }
    return { n, bad, worst };
  }, PAINT);
  worstAll = Math.min(worstAll, r.worst); failed += r.bad.length;
  report(`contrast (${theme})`, r.bad.length === 0, r.bad.length ? r.bad.slice(0, 6).join(' | ') : `${r.n} text nodes, worst ${r.worst.toFixed(2)}:1`);
  await pg.close();
}
if (selfTest) console.log(failed > 0 ? 'SELF-TEST OK: the injected colour was caught' : 'SELF-TEST FAILED: nothing was caught');
await b.close();
