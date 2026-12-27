/* The breeze (2026-12-27, Jayden: "I would like the grass and trees to blow with the breeze").
   Each land layer that has grass or trees in it comes with a small second picture, its wind map, rendered from the same
   Blender scene (tools/models/place.py, sway): red is how far a point may move, nothing at a blade's root and all of it
   at its tip, nothing at a trunk's foot and most of it at the crown; green is leaves, which also tremble. The painting is
   then drawn through one small shader that leans it with a gust that travels across the field. Nothing that stands still in
   life is red, so the stage and the schoolhouse do not move.

   WHAT IT MAY COST (2026-12-27, "fix the lags please"). Two drawing surfaces for the whole page, one for the middle of a place
   and one for the grass in front, and they go from place to place: they ARE the picture on the screen, where it used to be
   drawn once and then copied, layer by layer, thirty times a second. The wind drops while the page is being scrolled and picks
   up where it left off, so a scroll has the machine to itself. It starts from still, so nothing jumps. The clouds go with it: they were
   a stylesheet's animation that redrew the whole sky at the screen's full rate to move one pixel a second.
   Its pictures are decoded away from the page and handed over in the quiet (js/things.js). Only what is on screen is drawn, at
   30 frames a second, and never under reduced motion, under the page's pause, or in a hidden tab. Without WebGL2 it is still. */
(() => {
  'use strict';
  const root = document.documentElement, T = window.DIThings; if (!T || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const places = [...document.querySelectorAll('[data-scene]')].map((el) => ({ el, seen: 0, cloud: el.querySelector('.scene__layer--cloud picture'), layers: [...el.querySelectorAll('[data-sway]')].map((e) => ({ el: e, front: e.classList.contains('scene__layer--front') })) }));
  const VS = `#version 300 es
  out vec2 v; void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); v = vec2(p.x, 1. - p.y); gl_Position = vec4(p * 2. - 1., 0., 1.); }`;
  // x runs across the whole land, 0 to 1, whichever cut of the picture a screen was given, so a gust is one gust everywhere
  const FS = `#version 300 es
  precision highp float; in vec2 v; out vec4 o; uniform sampler2D uC, uM; uniform float uT, uCut, uHigh, uFar;
  void main(){
    float x = .5 + (v.x - .5) * uCut, y = v.y * uHigh; vec2 m = texture(uM, vec2(x, v.y)).rg;
    float gust = .5 + .5 * sin(x * 7.5 - uT * .62 + 1.3 * sin(uT * .19 + x * 2.)); gust *= gust;
    float wave = sin(x * 46. - uT * 2.0 + y * 16.) * .6 + sin(x * 83. - uT * 3.1 - y * 27.) * .4;
    float grass = m.r * (.35 + 1.5 * gust + (.35 + .75 * gust) * wave);
    float tree = m.r * (.45 * sin(uT * .74 + x * 9.) + 1.35 * gust - .3);
    vec2 leaf = vec2(sin(x * 240. + uT * 2.7) * sin(y * 210. - uT * 2.1), sin(x * 190. - uT * 2.3) * sin(y * 260. + uT * 1.9)) * m.r * (.25 + .9 * gust);
    vec2 d = mix(vec2(grass, abs(grass) * -.16), vec2(tree, 0.) + leaf * .34, m.g) * uFar;
    o = texture(uC, v - vec2(d.x / uCut, d.y / uHigh));
  }`;
  // One surface: made once, hung in whichever place is on the screen.
  class Pane {
    async make() {
      const c = this.c = document.createElement('canvas'), gl = this.gl = c.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, powerPreference: 'low-power' }); if (!gl) throw 0; c.className = 'scene__wind';
      c.addEventListener('webglcontextlost', (e) => { e.preventDefault(); stop(); });
      const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); } gl.linkProgram(p);
      const x = gl.getExtension('KHR_parallel_shader_compile'); if (x) for (let i = 0; i < 400 && !gl.getProgramParameter(p, x.COMPLETION_STATUS_KHR); i++) await new Promise((r) => setTimeout(r, 12)); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw 0;
      this.U = {}; ['uC', 'uM', 'uT', 'uCut', 'uHigh', 'uFar'].forEach((k) => { this.U[k] = gl.getUniformLocation(p, k); }); gl.useProgram(p); gl.uniform1i(this.U.uC, 0); gl.uniform1i(this.U.uM, 1); gl.bindVertexArray(gl.createVertexArray()); return this;
    }
    texture(im) { const gl = this.gl, t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !im.close); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); if (im.close) im.close(); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; }
    hang(q) {
      if (this.q === q) return; if (this.q) this.q.el.classList.remove('is-blowing'); this.q = q; this.age = 0; this.fit();
      this.draw(0); q.img.closest('picture').after(this.c); this.draw(0); q.el.classList.add('is-blowing');
    }
    fit() { const q = this.q; if (!q) return; const w = Math.min(q.wide, Math.round(q.img.clientWidth * Math.min(devicePixelRatio || 1, 2) * fine) || q.wide), h = Math.round(w / q.shape); if (this.c.width !== w || this.c.height !== h) { this.c.width = w; this.c.height = h; this.gl.viewport(0, 0, w, h); } }
    draw(dt) {
      const gl = this.gl, q = this.q, U = this.U, c = this.c; this.age = Math.min(1, this.age + dt / 1.6); const k = this.age * this.age * (3 - 2 * this.age);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, q.colour); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, q.map); gl.uniform1f(U.uT, clock); gl.uniform1f(U.uCut, q.cut); gl.uniform1f(U.uHigh, c.height / c.width * q.cut); gl.uniform1f(U.uFar, q.far * k); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  }
  const panes = [null, null]; let raf = 0, last = 0, lost = false, prev = 0, pace = 16, drawn = 0, clock = 4, fine = 1, here = null;
  const stop = () => { lost = true; panes.forEach((p) => { if (p && p.q) p.q.el.classList.remove('is-blowing'); }); };
  // nothing blows behind an open photograph, menu or form: nobody can see it and it takes the frames the opening needs
  const calm = () => root.classList.contains('motion-paused') || document.querySelector('dialog[open]');
  const frame = (t) => {
    raf = 0; const on = panes.filter((p) => p && p.q && here && here.layers.includes(p.q)); if (!on.length || document.hidden || lost || T.moving() || root.classList.contains('curtaining')) { prev = 0; return; }
    if (calm()) prev = 0;
    else {
      // a machine that cannot keep up is given the picture at two thirds, and if that is not enough, the still painting for good: a
      // page that scrolls smoothly is worth more than grass that moves
      if (prev && t - prev < 1500) { pace += (t - prev - pace) * .1; if (++drawn > 30 && pace > (fine < 1 ? 50 : 36)) { if (fine < 1) { stop(); return; } fine = .66; drawn = 0; pace = 16; on.forEach((p) => p.fit()); } } prev = t;
      if (t - last > 30) { const dt = Math.min(.05, (t - last) / 1000); last = t; clock += dt; on.forEach((p) => p.draw(dt)); if (here.cloud) { here.drift = (here.drift || 0) + dt; here.cloud.style.transform = `translate3d(${(1.6 * Math.sin(here.drift / 15.3)).toFixed(3)}%,0,0)`; } }
    }
    raf = requestAnimationFrame(frame);
  };
  const go = () => { if (!raf && !lost) raf = requestAnimationFrame(frame); };
  // the file the page already has, decoded in the background; a browser that cannot is given the page's own picture
  const picture = async (url, el) => { if (window.createImageBitmap) try { const b = await (await fetch(url, { cache: 'force-cache' })).blob(); return await createImageBitmap(b, { premultiplyAlpha: 'premultiply', colorSpaceConversion: 'none' }); } catch {} const im = el || new Image(); if (!el) im.src = url; await im.decode(); return im; };
  const turn = (f) => new Promise((ok, no) => T.quiet(async () => { try { ok(await f()); } catch (e) { no(e); } }));
  const ready = (q) => lost ? null : q.asked || (q.asked = (async () => {
    const k = q.front ? 1 : 0;
    try {
      const pane = panes[k] || await turn(async () => panes[k] || (panes[k] = await new Pane().make()));
      const img = q.img = q.el.querySelector('img'); if (!img.complete || !img.naturalWidth) await new Promise((ok, no) => { img.addEventListener('load', ok, { once: true }); img.addEventListener('error', no, { once: true }); });
      const [a, b] = await Promise.all([picture(img.currentSrc, img), picture(q.el.dataset.sway)]); q.wide = a.width || img.naturalWidth; q.shape = q.wide / (a.height || img.naturalHeight);
      await turn(() => { q.colour = pane.texture(a); }); await turn(() => { q.map = pane.texture(b); });
      // a phone has the middle of the land, cut out; the map is always the whole of it
      const whole = +img.getAttribute('width') / +img.getAttribute('height'); q.cut = q.shape < whole * .8 ? q.shape / whole : 1; q.far = +q.el.dataset.far || .0034; q.live = true; await turn(settle);
    } catch (e) { if (e === 0) stop(); }
  })());
  // the page has come to rest: the two surfaces go to the place that has most of the screen, and it blows
  const settle = () => {
    here = places.reduce((m, p) => p.seen > (m ? m.seen : .02) ? p : m, null); if (!here || lost) return;
    here.layers.forEach((q) => { if (!q.live) { ready(q); return; } const p = panes[q.front ? 1 : 0]; if (p) p.hang(q); }); go();
  };
  const seen = new IntersectionObserver((es) => { es.forEach((e) => { places.find((p) => p.el === e.target).seen = e.isIntersecting ? e.intersectionRect.height / innerHeight : 0; }); if (!T.moving()) T.quiet(settle); }, { threshold: [0, .25, .5, .75, 1] });
  places.forEach((p) => seen.observe(p.el)); T.settled.add(settle);
  let sized = 0; addEventListener('resize', () => { clearTimeout(sized); sized = setTimeout(() => { panes.forEach((p) => { if (p && p.q) { p.fit(); p.draw(0); } }); }, 160); });
  document.addEventListener('visibilitychange', go); new MutationObserver(go).observe(root, { attributes: true, attributeFilter: ['class'] });
  // every place's land and its wind map on the card while the curtain is shut (js/main.js asks), so none is handed over on the way down
  window.DIBreeze = { stock: () => T.thrifty ? Promise.resolve() : Promise.allSettled(places.flatMap((p) => p.layers).map(ready)) };
})();
