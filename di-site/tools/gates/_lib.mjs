import { createRequire } from 'node:module';
// the Playwright this machine has: a path into one session's scratch folder stopped every gate in the next (2026-12-27)
const { chromium } = createRequire(process.env.NODE_MODULES || '/opt/node22/lib/node_modules/')('playwright');
export const URL = process.env.DI_URL || 'http://127.0.0.1:4611/index.html';
export const VIEWPORTS = [[1440, 900], [1512, 850], [1280, 720], [1024, 768], [1920, 1080], [390, 844], [320, 640]];
export async function browser() { return chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }); }
export async function open(b, w, h, opts = {}) {
  const pg = await b.newPage({ viewport: { width: w, height: h }, reducedMotion: opts.reduced ? 'reduce' : 'no-preference' });
  // a stored theme is set before the page loads; the page reads none since 2026-10-13 (light only), and the theme gate uses this to prove it
  if (opts.theme) await pg.addInitScript((t) => { try { localStorage.setItem('di:mode', t); } catch {} }, opts.theme);
  // the curtain covers the page for the first second and locks scrolling while it is up; every gate but its own starts past it
  if (!opts.curtain) await pg.addInitScript(() => { try { sessionStorage.setItem('di:curtain', 'off'); } catch {} });
  await pg.goto(URL); await pg.evaluate(() => document.fonts.ready);
  await pg.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; });
  await pg.waitForTimeout(600);
  return pg;
}
// the places where words stand on a painting. Their ground is a picture, so the gates that read a ground from the DOM leave them to paint.mjs, which reads the pixels
export const PAINT = '.hero, .place, .breath, .close, .card, .tell--paint, .voice, .nav.on-paint';
export function report(name, ok, detail) { console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`); if (!ok) process.exitCode = 1; }
