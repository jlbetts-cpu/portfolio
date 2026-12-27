/* The breeze (2026-12-27, Jayden: "I would like the grass and trees to blow with the breeze").
   Each land layer that has grass or trees in it comes with a small second picture, its wind map, rendered from the same
   Blender scene (tools/models/place.py, sway): red is how far a point may move, nothing at a blade's root and all of it
   at its tip, nothing at a trunk's foot and most of it at the crown; green is leaves, which also tremble. The painting is
   then drawn through one small shader that leans it with a gust that travels across the field. Nothing that stands still in
   life is red, so the stage and the schoolhouse do not move.
   One WebGL2 surface for every layer, copied to a canvas in each. Only what is on screen is drawn, at 30 frames a second,
   and never under reduced motion, under the page's pause, or in a hidden tab. Without WebGL2 the paintings are still. */
(() => {
  'use strict';
  const root = document.documentElement, layers = [...document.querySelectorAll('[data-sway]')].map((el) => ({ el, on: false }));
  if (!layers.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, preserveDrawingBuffer: true, powerPreference: 'low-power' });
  if (!gl) return;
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
  const make = (t, s) => { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); return h; };
  const prog = gl.createProgram(); gl.attachShader(prog, make(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, make(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
  const U = {}; ['uC', 'uM', 'uT', 'uCut', 'uHigh', 'uFar'].forEach((k) => { U[k] = gl.getUniformLocation(prog, k); });
  gl.useProgram(prog); gl.uniform1i(U.uC, 0); gl.uniform1i(U.uM, 1); gl.bindVertexArray(gl.createVertexArray()); gl.disable(gl.BLEND);
  const texture = (img) => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t;
  };
  let raf = 0, last = 0, lost = false, prev = 0, pace = 16, drawn = 0;
  const still = () => { lost = true; layers.forEach((q) => q.el.classList.remove('is-blowing')); };
  const t0 = performance.now() - 4000;
  const draw = (q, t) => {
    const w = q.w, h = q.h; if (cv.width < w || cv.height < h) { cv.width = Math.max(cv.width, w); cv.height = Math.max(cv.height, h); }
    gl.viewport(0, cv.height - h, w, h); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, q.colour); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, q.map);
    gl.uniform1f(U.uT, (t - t0) / 1000); gl.uniform1f(U.uCut, q.cut); gl.uniform1f(U.uHigh, h / w * q.cut); gl.uniform1f(U.uFar, q.far); gl.drawArrays(gl.TRIANGLES, 0, 3);
    q.ctx.clearRect(0, 0, w, h); q.ctx.drawImage(cv, 0, 0, w, h, 0, 0, w, h);
  };
  // nothing blows behind an open photograph, menu or form: nobody can see it and it takes the frames the opening needs
  const calm = () => lost || document.hidden || document.querySelector('dialog[open]') || root.classList.contains('motion-paused') || root.classList.contains('curtaining') && !document.querySelector('.curtain.is-open');
  const frame = (t) => {
    raf = 0; const on = layers.filter((q) => q.on && q.live); if (!on.length || document.hidden || lost) { prev = 0; return; }
    // a machine that cannot keep up (under some 18 frames a second, thirty frames running) is given the still painting, for good: a
    // page that scrolls smoothly is worth more than grass that moves
    if (!calm() && prev && t - prev < 1500) { pace += (t - prev - pace) * .1; if (++drawn > 30 && pace > 55) { still(); return; } } prev = t;
    if (!calm() && t - last > 30) { last = t; on.forEach((q) => draw(q, t)); }
    raf = requestAnimationFrame(frame);
  };
  const go = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const ready = async (q) => {
    if (q.asked || lost) return; q.asked = true;
    const img = q.el.querySelector('img'); img.loading = 'eager';
    try {
      if (!img.complete || !img.naturalWidth) await new Promise((ok, no) => { img.addEventListener('load', ok, { once: true }); img.addEventListener('error', no, { once: true }); });
      const map = new Image(); map.src = q.el.dataset.sway; await Promise.all([map.decode(), img.decode()]);
      q.colour = texture(img); q.map = texture(map);
    } catch (e) { return; }
    // a phone has the middle of the land, cut out; the map is always the whole of it
    const c = document.createElement('canvas'), wide = img.naturalWidth / img.naturalHeight, whole = +img.getAttribute('width') / +img.getAttribute('height');
    q.cut = wide < whole * .8 ? wide / whole : 1; q.w = c.width = Math.min(img.naturalWidth, Math.round(img.clientWidth * Math.min(devicePixelRatio || 1, 2)) || img.naturalWidth); q.h = c.height = Math.round(q.w / wide);
    q.far = +q.el.dataset.far || .0034; q.ctx = c.getContext('2d'); c.className = 'scene__wind'; draw(q, performance.now()); img.closest('picture').after(c); q.el.classList.add('is-blowing'); q.live = true; go();
  };
  cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); still(); });
  const near = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { near.unobserve(e.target); ready(layers.find((q) => q.el === e.target)); } }), { rootMargin: '60% 0px' });
  const seen = new IntersectionObserver((es) => { es.forEach((e) => { layers.find((q) => q.el === e.target).on = e.isIntersecting; }); go(); });
  // the hero's paintings are worth waiting for; the breeze is not worth making anyone wait
  const start = () => layers.forEach((q) => { near.observe(q.el); seen.observe(q.el); });
  if (document.readyState === 'complete') start(); else addEventListener('load', start, { once: true });
  document.addEventListener('visibilitychange', go); new MutationObserver(go).observe(root, { attributes: true, attributeFilter: ['class'] });
})();
