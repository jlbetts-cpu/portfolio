/* The places move, and the things in them answer (2026-12-27).
   1. DEPTH. Every painted landscape is five layers; scrolling pulls the far ones back and the pointer slides the near ones
      a few pixels, so the picture has room in it. One pass a frame, and only for the places on screen.
   2. THE THINGS. js/things.js draws them; this hangs one in every place that has one. The breeze is js/breeze.js.
   Under reduced motion none of it runs: the places are pictures and the things are their stills. */
(() => {
  'use strict';
  const root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)'); if (still.matches) return;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  const places = [...document.querySelectorAll('[data-scene]')].map((el) => ({ el, on: false, first: !!el.closest('.hero') })), mark = document.querySelector('.hero__mark');
  let mx = 0, tx = 0, busy = false;
  const move = () => {
    busy = false; const vh = innerHeight; mx += (tx - mx) * .09; if (Math.abs(tx - mx) < .002) mx = tx;
    for (const q of places) {
      if (!q.on) continue; const r = q.el.getBoundingClientRect();
      // the hero's layers fall behind as it leaves; a place further down is level when it is in the middle of the screen
      const y = q.first ? Math.max(0, -r.top) * .34 : clamp(-(r.top + r.height / 2 - vh / 2), -vh, vh) * .15;
      q.el.style.setProperty('--py', y.toFixed(1) + 'px'); q.el.style.setProperty('--px', mx.toFixed(3));
      if (q.first && mark) { mark.style.setProperty('--py', y.toFixed(1) + 'px'); mark.style.setProperty('--px', mx.toFixed(3)); }
    }
    if (mx !== tx) ask();
  };
  const ask = () => { if (!busy) { busy = true; requestAnimationFrame(move); } };
  const io = new IntersectionObserver((es) => { es.forEach((e) => { const q = places.find((x) => x.el === e.target); q.on = e.isIntersecting; }); ask(); }, { rootMargin: '10% 0px' }); places.forEach((q) => io.observe(q.el));
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
  if (matchMedia('(hover: hover)').matches) addEventListener('pointermove', (e) => { if (root.classList.contains('motion-paused')) return; tx = clamp(e.clientX / innerWidth * 2 - 1, -1, 1); if (places.some((q) => q.on)) ask(); }, { passive: true });

  if (!window.DIThings) return;
  document.querySelectorAll('[data-thing]').forEach((el) => window.DIThings.hang(el));
})();
