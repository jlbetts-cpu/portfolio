// The stills: each live thing at rest, taken from its own canvas with nothing behind it. They are what a card shows until
// the live one is ready, and all it shows without WebGL2 or under reduced motion, so they are taken from the same drawing.
//   node stills.mjs <base url of the site> <folder for the PNGs> [names]      then:  python3 stills.py <folder>
import { createRequire } from 'node:module'; const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
import fs from 'node:fs';
const [, , base, out, only] = process.argv; fs.mkdirSync(out, { recursive: true });
const NAMES = (only || 'mic,slips,trunk,mime,masks,trifecta,improv,education,chair,circle,pull,scene,dance,cast,ghost,stars').split(',');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage({ viewport: { width: 1300, height: 1300 } });
await p.goto(base + '/404-not-here.html').catch(() => {}); 
const HUES = JSON.parse(fs.readFileSync(new URL('./hues.json', import.meta.url)));
for (const n of NAMES) {
  await p.goto(base + '/index.html?still'); await p.evaluate(() => { document.body.innerHTML = ''; document.documentElement.className = 'js'; });
  await p.addScriptTag({ url: base + '/js/things.js' });
  const shots = await p.evaluate(async ([n, h]) => {
    const f = document.createElement('div'); f.dataset.thing = n; f.dataset.brush = 'assets/things/brush.webp'; if (['circle', 'pull', 'scene', 'dance', 'cast'].includes(n)) f.dataset.cutout = ''; f.dataset.mesh = `assets/things/${n}.bin`; f.dataset.skin = `assets/things/${n}.webp`; f.dataset.ground = h[0]; f.dataset.sky = h[1]; f.style.cssText = 'position:absolute;left:0;top:0;width:' + (n === 'trifecta' ? 1200 : 900) + 'px'; f.innerHTML = '<canvas style="width:100%;display:block"></canvas>'; document.body.append(f);
    const t = window.DIThings.hang(f); if (!await t.load()) return []; t.n = 0.8; t.draw(); return [t.c.toDataURL('image/png')];
  }, [n, HUES[n]]);
  shots.forEach((s) => fs.writeFileSync(`${out}/${n}-still.png`, Buffer.from(s.split(',')[1], 'base64'))); console.log(n, shots.length);
}
await b.close();
