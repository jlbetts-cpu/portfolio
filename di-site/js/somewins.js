/* What the page takes from Some Wins (Jayden, 2026-11-17: "just like the materials and like structurally I feel like
   somewins is stronger ... adding the fades and like just making it feel more like the somewins app but obviously
   developmental improv"). Two parts, and only the second is here:

   1. THE LIQUID, the ring round the main action. It was painted in every visitor's browser and never changed, so it is a
      picture now, the same shader's: tools/ring.mjs, assets/ring.webp, components.css (2026-12-27).

   2. THE SCROLL. Some Wins' two scroll-linked moves, one pass a frame, only while scrolling and only for what is on the
      screen: the China film grows the last 8% into its place as it comes up, and the closing line's words light up one after
      another as it is read. Under reduced motion neither runs and both simply sit in place. */
(function () {
  'use strict';
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var film = document.querySelector('.watch .film');
  var lead = document.querySelector('.close__lead');
  var words = [];
  if (lead) {
    // plain spans: a screen reader still reads the line as one sentence (a label on a <p> is not allowed, axe)
    lead.innerHTML = lead.textContent.trim().split(/\s+/).map(function (w) {
      return '<span>' + w.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span>';
    }).join(' ');
    words = [].slice.call(lead.querySelectorAll('span'));
  }
  function between(top, from, to) {
    // 0 when the element's top is `from` of the way down the screen, 1 at `to` (Some Wins' own)
    return Math.min(1, Math.max(0, (from - top / window.innerHeight) / (from - to)));
  }
  var near = new Map(), queued = false;
  function move() {
    queued = false;
    // both boxes are read before either is written, so the page lays itself out once at most
    var a = film && near.get(film) ? film.getBoundingClientRect().top : null, b = words.length && near.get(lead) ? lead.getBoundingClientRect().top : null;
    if (a !== null) film.style.setProperty('--p', between(a, 1, 0.35).toFixed(3));
    if (b !== null) {
      var lit = between(b, 0.85, 0.35) * (words.length + 2);
      for (var i = 0; i < words.length; i++) words[i].style.setProperty('--lit', Math.min(1, Math.max(0, lit - i)).toFixed(2));
    }
  }
  function ask() { if (!queued) { queued = true; requestAnimationFrame(move); } }
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { near.set(e.target, e.isIntersecting); }); ask(); }, { rootMargin: '20% 0px' });
  [film, lead].forEach(function (el) { if (el) { near.set(el, true); io.observe(el); } });
  window.addEventListener('scroll', ask, { passive: true });
  window.addEventListener('resize', ask);
  move();
})();
