/* The places move, and the things in them answer (2026-12-27).
   1. DEPTH. Every painted landscape is five layers; scrolling pulls the far ones back and the pointer slides the near ones
      a few pixels, so the picture has room in it. The scroll's part is the browser's own, tied to the scroll itself in
      css/scene.css: a script hears of a scroll a frame after it has happened, and the layers shook against the page
      ("fix the lags please"). A desktop browser without scroll timelines has it from here; a phone without them has the
      picture, which is smooth. Only a place that is near has layers of its own on the graphics card.
   2. THE THINGS. js/things.js draws them; this hangs one in every place that has one. The breeze is js/breeze.js.
   Under reduced motion none of it runs: the places are pictures and the things are their stills. */
(() => {
  'use strict';
  const root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)'); if (still.matches) return;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), hovers = matchMedia('(hover: hover)').matches, tied = window.CSS && CSS.supports('animation-timeline: view()');
  const deep = (el) => parseFloat(getComputedStyle(el).getPropertyValue('--deep')) || 0;

  const places = [...document.querySelectorAll('[data-scene]')].map((el) => { const first = !!el.closest('.hero'), mark = first && document.querySelector('.hero__mark'), l = [...el.querySelectorAll('.scene__layer:not(.scene__layer--sky)')].map((e) => ({ e, by: (1 - deep(e)) * -14, far: deep(e) })); if (mark) l.push({ e: mark, by: -10, far: .28 }); const sky = el.querySelector('.scene__layer--sky'); return { el, first, near: false, l, all: sky ? [...l, { e: sky, far: deep(sky) }] : l }; });
  const near = new IntersectionObserver((es) => es.forEach((e) => { places.find((q) => q.el === e.target).near = e.isIntersecting; e.target.parentElement.classList.toggle('is-near', e.isIntersecting); }), { rootMargin: '30% 0px' }); places.forEach((q) => near.observe(q.el));

  // the pointer's part, on the layers themselves, eased, and only while there is some way to go
  if (hovers) {
    let mx = 0, tx = 0, busy = false; const move = () => { busy = false; mx += (tx - mx) * .09; if (Math.abs(tx - mx) < .002) mx = tx; for (const q of places) if (q.near) for (const k of q.l) k.e.style.transform = `translate3d(calc(-50% + ${(mx * k.by).toFixed(2)}px),0,0)`; if (mx !== tx) ask(); }, ask = () => { if (!busy) { busy = true; requestAnimationFrame(move); } };
    addEventListener('pointermove', (e) => { if (e.pointerType === 'touch' || root.classList.contains('motion-paused')) return; tx = clamp(e.clientX / innerWidth * 2 - 1, -1, 1); if (places.some((q) => q.near)) ask(); }, { passive: true });
    if (!tied) {
      let due = false; const scroll = () => { due = false; const vh = innerHeight, at = places.map((q) => q.near ? q.el.getBoundingClientRect() : null); places.forEach((q, i) => { const r = at[i]; if (!r) return; const y = q.first ? Math.max(0, -r.top) * .34 : clamp(-(r.top + r.height / 2 - vh / 2), -vh, vh) * .15; for (const k of q.all) k.e.style.translate = `0 ${(y * k.far).toFixed(1)}px`; }); };
      const on = () => { if (!due) { due = true; requestAnimationFrame(scroll); } }; addEventListener('scroll', on, { passive: true }); addEventListener('resize', on); on();
    }
  }

  if (!window.DIThings) return;
  document.querySelectorAll('[data-thing]').forEach((el) => window.DIThings.hang(el));
})();
