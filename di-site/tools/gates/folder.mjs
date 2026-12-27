// Gate: the folder on his computer works as the site does (2026-12-27, Jayden: "a lot of the animations dont work from the opened
// verison"). tools/build-folder.py is run into a folder of its own, and the page in it is OPENED FROM THERE, with no server, which is
// another world to a browser: it will not fetch a file, and Safari will not let a worker read a Blob. The first folder was counted (sixteen
// canvases on the page) and sent; in Safari not one of the sixteen things answered, and the second index.html in it had no wind either.
// So nothing here is counted that has not been made to move: the pointer is put on every thing, and it has to be drawn for it; the wind
// has to be blowing in all four places; the curtain has to be the cloth; there is ONE page in the folder, and it asks for nothing but its film.
//   chromium            Chrome's engine, from the folder
//   chromium, no worker the same with a worker that answers nothing, as Safari's did: the page has to do that work itself
//   webkit              Safari's own engine, if this machine has it: apt-get install webkit2gtk-driver xvfb. Without it a NOTE says it was not run.
// --self-test: the page with its way round a refused worker taken out ("gives up"), and a second page in the folder ("two pages"). Both must fail.
import { browser, report } from './_lib.mjs';
import { execFileSync, spawn } from 'node:child_process'; import { mkdtempSync, readdirSync, readFileSync, writeFileSync, existsSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { pathToFileURL } from 'node:url';
const selfTest = process.argv.includes('--self-test'), dir = mkdtempSync(join(tmpdir(), 'di-folder-gate-')), nap = (ms) => new Promise((r) => setTimeout(r, ms));
execFileSync('python3', [new URL('../build-folder.py', import.meta.url).pathname, dir], { stdio: 'ignore' }); const page = join(dir, 'Open the website.html');
const PLACES = ['.hero', '#method .place', '.breath', '.close'];
// the same questions for both engines: ev runs a function's words in the page, to puts the pointer somewhere
const ask = async (ev, to) => {
  const cloth = await ev(`return !!document.querySelector('.curtain.is-cloth')`); for (let i = 0; i < 60 && await ev(`return document.documentElement.classList.contains('curtaining')`); i++) await nap(200);
  await ev(`document.documentElement.style.scrollBehavior='auto';return 1`); const wind = [], still = [];
  for (const p of PLACES) { await ev(`document.querySelector('${p}').scrollIntoView({block:'start'});return 1`); let n = 0; for (let i = 0; i < 25 && n < 2; i++) { await nap(120); n = await ev(`return document.querySelectorAll('${p} .is-blowing').length`); } wind.push(n); }
  const all = await ev(`return document.querySelectorAll('[data-thing]').length`);
  for (let i = 0; i < all; i++) {
    const [name, x, y] = await ev(`const t=document.querySelectorAll('[data-thing]')[${i}];t.scrollIntoView({block:'center'});const r=t.getBoundingClientRect();return [t.dataset.thing,r.x+r.width/2,Math.min(700,Math.max(120,r.y+r.height/2))]`);
    await nap(260); await to(x, y); let ok = false; for (let k = 0; k < 40 && !ok; k++) { await nap(60); ok = await ev(`return document.querySelectorAll('[data-thing]')[${i}].classList.contains('is-live')`); } if (!ok) still.push(name); await to(20, 790);
  }
  return { cloth, wind: wind.join(), things: `${all - still.length} of ${all}`, still };
};
const good = (r) => r.cloth && r.wind === '2,2,2,2' && r.things === '16 of 16' && !(r.asked || []).length && r.pages === 1;
const pages = () => readdirSync(dir, { recursive: true }).filter((f) => /\.html?$/i.test(f)).length;
const chrome = async (label, file, refuse) => {
  const b = await browser(), p = await b.newPage({ viewport: { width: 1200, height: 800 } }), asked = []; p.on('request', (r) => { if (!/^(data|blob):/.test(r.url()) && !decodeURI(r.url()).endsWith(file) && !/Linda%20in%20China\.mp4$/.test(r.url())) asked.push(r.url().slice(-60)); });
  if (refuse) await p.addInitScript(() => { window.Worker = class { postMessage([id]) { setTimeout(() => this.onmessage({ data: [id, null] }), 0); } }; });
  await p.goto(pathToFileURL(file).href); await p.waitForSelector('.curtain.is-cloth', { timeout: 3000 }).catch(() => {});
  const r = await ask((js) => p.evaluate(`(()=>{${js}})()`), async (x, y) => { await p.mouse.move(x - 25, y); await p.mouse.move(x, y, { steps: 2 }); }); await b.close(); r.asked = asked; r.pages = pages(); const ok = good(r); report(`folder: ${label}`, ok, JSON.stringify(r)); return ok;
};
const webkit = async () => {
  const has = (f) => (process.env.PATH || '').split(':').some((d) => existsSync(join(d, f))), mini = ['/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser', '/usr/lib/aarch64-linux-gnu/webkit2gtk-4.1/MiniBrowser'].find(existsSync);
  if (!has('WebKitWebDriver') || !has('Xvfb') || !mini) { console.log('NOTE  folder: Safari\'s engine is not on this machine, so it was NOT run (apt-get install webkit2gtk-driver xvfb)'); return true; }
  const env = { ...process.env, DISPLAY: ':97', LIBGL_ALWAYS_SOFTWARE: '1', WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS: '1' }, x = spawn('Xvfb', [':97', '-screen', '0', '1280x960x24'], { stdio: 'ignore' }), d = spawn('WebKitWebDriver', ['--port=4797'], { env, stdio: 'ignore' }); await nap(1200); let s = '', r;
  const call = async (m, path, body) => { const a = await fetch(`http://127.0.0.1:4797${path}`, { method: m, headers: { 'Content-Type': 'application/json' }, body: m === 'POST' ? JSON.stringify(body || {}) : undefined }), j = await a.json(); if (!a.ok) throw new Error(JSON.stringify(j).slice(0, 200)); return j.value; };
  try {
    const v = await call('POST', '/session', { capabilities: { alwaysMatch: { 'webkitgtk:browserOptions': { binary: mini, args: ['--automation'] } } } }); s = `/session/${v.sessionId}`; const ev = (js) => call('POST', s + '/execute/sync', { script: js, args: [] });
    await call('POST', s + '/window/rect', { width: 1200, height: 860 }); await call('POST', s + '/url', { url: pathToFileURL(page).href }); for (let i = 0; i < 20 && !await ev(`return !!document.querySelector('.curtain.is-cloth')`); i++) await nap(60);
    const go = (x, y) => ({ type: 'pointerMove', duration: 20, x: Math.round(x), y: Math.round(y), origin: 'viewport' });
    r = await ask(ev, (x, y) => call('POST', s + '/actions', { actions: [{ type: 'pointer', id: 'm', parameters: { pointerType: 'mouse' }, actions: [go(Math.max(0, x - 25), y), go(x, y)] }] })); r.pages = pages();
  } catch (e) { r = { error: String(e).slice(0, 200) }; }
  if (s) await call('DELETE', s).catch(() => {}); d.kill(); x.kill(); const ok = good(r); report('folder: webkit, Safari\'s engine', ok, JSON.stringify(r)); return ok;
};
if (!selfTest) { await chrome('chromium', page); await chrome('chromium, a worker that answers nothing', page, true); await webkit(); }
else {
  const s = readFileSync(page, 'utf8'), way = 'else ready(q.zip, q.hand, q.fine).then(q.ok, q.no);'; if (s.split(way).length !== 2) throw new Error('the way round a refused worker is written some other way now');
  writeFileSync(page, s.replace(way, "else q.no(new Error('no thing'));")); const gaveUp = !await chrome('[gives up]', page, true);
  writeFileSync(page, s); writeFileSync(join(dir, 'index.html'), '<p>another'); const two = !await chrome('[two pages]', page);
  const caught = gaveUp && two; console.log(caught ? 'SELF-TEST OK: the page that gave up and the second page were each caught' : `SELF-TEST FAILED: ${JSON.stringify({ gaveUp, two })}`); process.exitCode = caught ? 0 : 1;
}
rmSync(dir, { recursive: true });      // the folder this gate made for itself
