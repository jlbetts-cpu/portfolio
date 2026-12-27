// Gate: the white words on the paintings (2026-12-27, Jayden: "Make sure all the text is very legible on both mobile and
// desktop with clear spacing between text and illustrations also no text in the illustrations").
//   1. CONTRAST, FROM THE PIXELS. Each line of words is taken away and the picture behind it is read. The lightest 2% of it is
//      what the words are held to: 4.5 to 1, or 3 to 1 from 24px (19px at 600). An average would pass a word crossing a cloud.
//   2. AIR. Between the last line of a card's words and the top of the thing under them there are at least 24px.
//      And the class in the grass keeps 24px off the hero's words and button and 12px off the mark (2026-12-27).
//   3. NO WORDS IN THE PICTURES. The models are built without lettering: no part of one is made with a text object.
// --self-test: a card's words are moved onto its thing, and another's onto a cloud, and both have to be caught.
import fs from 'node:fs'; import { browser, open, report, PAINT } from './_lib.mjs';
const selfTest = process.argv.includes('--self-test'); const sizes = selfTest ? [[1440, 900]] : [[1440, 900], [1920, 1080], [1024, 768], [820, 1180], [390, 844], [320, 640]];
const b = await browser(); let caught = 0;
for (const [w, h] of sizes) {
  const pg = await open(b, w, h, { reduced: true }); const words = [], air = [];
  await pg.addStyleTag({ content: '.nav{position:absolute!important}.js .reveal,.js .reveal--parts *{transition:none!important;opacity:1!important}' + (selfTest ? '.card--mic .card__words{padding-top:60%!important}.breath__words{padding-top:62svh!important}.breath__title{color:#ffe9c4!important}' : '') });
  await pg.evaluate(async () => { document.querySelectorAll('.reveal').forEach((e) => e.classList.add('is-in')); document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await Promise.all([...document.images].filter((i) => i.closest('.scene,.thing,.voice__sky,.tell__view,.tell__place')).map((i) => i.decode().catch(() => {}))); });
  const lines = await pg.evaluate((PAINT) => {
    const out = [], seen = new Set(), cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); const solid = (el) => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = getComputedStyle(el).backgroundColor; cv.fillRect(0, 0, 1, 1); return cv.getImageData(0, 0, 1, 1).data[3] > 230; };
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = tw.nextNode())) { const t = n.textContent.trim(), el = n.parentElement; if (!t || el.closest('script,style,svg,.sr-only,dialog,.btn,[aria-hidden=true]')) continue; const p = el.closest(PAINT); if (!p) continue; let own = false; for (let e = el; e !== p; e = e.parentElement) own = own || solid(e); if (own) continue; const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue;
      const r = document.createRange(); r.selectNodeContents(n); for (const q of r.getClientRects()) { if (q.width < 4) continue; const fs = parseFloat(cs.fontSize); out.push({ t: t.slice(0, 22), x: q.x + scrollX, y: q.y + scrollY + q.height * .14, w: q.width, h: q.height * .72, big: fs >= 24 || fs >= 18.66 && +cs.fontWeight >= 600, c: cs.color.match(/[\d.]+/g).slice(0, 3).map(Number) }); } }
    return out;
  }, PAINT);
  // how far under the words the thing begins: its still, read for its first row that has anything in it
  air.push(...await pg.evaluate(async () => { const out = [];
    for (const card of document.querySelectorAll('.card, .tell--paint, .place, .breath, .close, .hero')) { const words = [...card.querySelectorAll('.card__words, .tell__p, .place__lead, .breath__title, .field, .hero__act')].filter((e) => e.offsetParent !== null), img = card.querySelector('.thing__still') || card.querySelector('.hero__mark svg'); if (!words.length || !img) continue; const box = img.getBoundingClientRect(); let top = box.top, l = box.left, r = box.right;
      if (img.naturalWidth) { const k = 200 / img.naturalWidth, c = document.createElement('canvas'); c.width = 200; c.height = Math.round(img.naturalHeight * k); const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height).data; let y = 0; find: for (; y < c.height; y++) for (let i = 0; i < 200; i++) if (d[(y * 200 + i) * 4 + 3] > 60) break find; top = box.top + y / c.height * box.height; }
      const foot = Math.max(...words.map((e) => { const cs = getComputedStyle(e); return e.getBoundingClientRect().bottom - parseFloat(cs.paddingBottom); })); out.push({ n: card.className.replace(/ reveal| is-in|card /g, '').slice(0, 26), gap: Math.round(top - foot) }); }
    return out; }));
  await pg.addStyleTag({ content: '*{color:transparent!important;caret-color:transparent!important}.nav svg,.logo,.btn,.input,.foot,.icon{visibility:hidden!important}' }); await pg.waitForTimeout(200);
  const shot = (await pg.screenshot({ fullPage: true })).toString('base64');
  words.push(...await pg.evaluate(async ([src, lines]) => { const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode(); const c = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); const f = (v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }, L = (r, g, b) => .2126 * f(r) + .7152 * f(g) + .0722 * f(b);
    return lines.map((q) => { const W = Math.max(1, Math.round(q.w)), H = Math.max(1, Math.round(q.h)); c.canvas.width = W; c.canvas.height = H; c.drawImage(im, -Math.round(q.x), -Math.round(q.y)); const d = c.getImageData(0, 0, W, H).data, v = []; for (let i = 0; i < d.length; i += 4) v.push(L(d[i], d[i + 1], d[i + 2])); v.sort((a, b) => a - b); const at = v[Math.floor(v.length * .98)]; return { t: q.t, big: q.big, r: (L(...q.c) + .05) / (at + .05) }; }); }, [shot, lines]));
  // the hero's words over the stage: their box ends where the stage begins (scene.css), so what is left under the button is the air
  air.push(await pg.evaluate(() => { const b = document.querySelector('.hero__act').getBoundingClientRect(), w = document.querySelector('.hero__words').getBoundingClientRect(); return { n: 'the stage', gap: Math.round(w.bottom - b.bottom) }; }));
  // the class round the stage: a picture's box without the tenth of loose grass at either side. Off the mark by 12px, so 12 is added to be held to the same 24
  air.push(...await pg.evaluate(() => { const box = (s) => document.querySelector(s).getBoundingClientRect(), off = (a, r) => Math.round(Math.max(a.left - r.right, r.left - a.right, a.top - r.bottom, r.top - a.bottom)); return [...document.querySelectorAll('.kid')].filter((e) => e.offsetParent).flatMap((e) => { const q = e.getBoundingClientRect(), i = /ties|fist/.test(e.className) ? q.width * .083 : 0, r = { left: q.left + i, right: q.right - i, top: q.top, bottom: q.bottom }; return [{ n: e.className + ' and the words', gap: Math.min(off(box('.hero__title'), r), off(box('.hero__act'), r)) }, { n: e.className + ' and the mark', gap: off(box('.hero__mark .logo'), r) + 12 }]; }); }));
  const bad = words.filter((q) => q.r < (q.big ? 3 : 4.5)), near = air.filter((q) => q.gap < 24); caught += (bad.length > 0) + (near.length > 0);
  const low = words.reduce((m, q) => q.r < m.r ? q : m, { r: 99 }), tight = air.reduce((m, q) => q.gap < m.gap ? q : m, { gap: 999 });
  report(`white on paint ${w}x${h}`, bad.length === 0 && words.length > 30, bad.length ? bad.slice(0, 6).map((q) => `"${q.t}" ${q.r.toFixed(2)}`).join(' | ') : `${words.length} lines, lowest ${low.r.toFixed(2)}:1 "${low.t}"`);
  report(`air over the things ${w}x${h}`, near.length === 0 && air.length > 12, near.length ? near.map((q) => `${q.n} ${q.gap}px`).join(' | ') : `${air.length} places, tightest ${tight.gap}px ${tight.n}`); await pg.close();
}
const code = ['live.py', 'real.py', 'folk.py', 'place.py'].map((f) => fs.readFileSync(new URL('../models/' + f, import.meta.url), 'utf8')).join('\n'); const letters = (code.match(/text_add|curves\.new\([^)]*FONT|\.text\(/g) || []).length;
report('no words in the pictures', letters === 0, letters ? `${letters} places in tools/models still draw lettering` : 'no model or place is built with lettering');
if (selfTest) { console.log(caught >= 2 ? 'SELF-TEST OK: words on a cloud and words on a thing were both caught' : 'SELF-TEST FAILED: something was let through'); process.exitCode = caught >= 2 ? 0 : 1; }
await b.close();
