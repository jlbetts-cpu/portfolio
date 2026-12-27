/* The curtain is cloth. Its two halves are one hanging modelled and lit in Blender and painted down its folds
   (tools/models/cloth.py, tools/paint/cloth.py), laid on a fine mesh here and drawn as a stage's curtain is drawn:
   the leading edge is pulled, the folds behind it stand still until the bunch reaches them, and the hem comes late.
   Without WebGL2, or if the picture is not here in time, the same picture on two flat halves parts instead
   (components.css), so nobody waits on it. */
(() => {
  'use strict';
  const VS = `#version 300 es
precision highp float; layout(location=0) in vec2 g; uniform float uT, uO, uSide, uCrop; out vec2 vT; out float vQ, vS;
const float C=.17;                                         // how tightly a gathered fold packs
float ease(float x){ x=clamp(x,0.,1.); return x<.5?4.*x*x*x:1.-pow(-2.*x+2.,3.)*.5; }
void main(){ float u=g.x, v=g.y, late=.13*pow(v,1.7), t=uO-late;
  float p=ease(t/1.12), q0=ease((t-.02)/1.12), vel=(p-q0)*36.;
  float ub=(1.-p)*1.12-.06, s=.030, z=(u-ub)/s, sp=z>18.?z:log(1.+exp(z)), k=1./(1.+exp(-z));   // where the bunch has reached
  float x=u-(1.-C)*s*(sp-log(1.+exp((-ub)/s)));
  x-=ease((t-.66)/.98)*(C+.10);                            // and off, into the wings
  float hang=pow(v,1.4); float sway=sin(u*11.+uT*1.5+v*1.8)*.0035+sin(u*23.-uT*1.1)*.0016; x+=sway*hang*(1.-k); x+=vel*sin(u*34.-uO*13.)*.011*hang;
  float y=v-.014*k*hang*step(.001,uO)-.010*abs(vel)*hang;
  vS=cos(u*11.+uT*1.5+v*1.8)*.045*hang*(1.-k)+vel*.10*cos(u*34.-uO*13.)*hang; vQ=k*smoothstep(0.,.25,uO); vT=vec2(1.-(1.-u)*uCrop,v);
  gl_Position=vec4((x*1.024-1.012)*uSide, 1.-2.*y*1.012+.006, 0.,1.); }`;
  const FS = `#version 300 es
precision highp float; uniform sampler2D uTex; in vec2 vT; in float vQ, vS; out vec4 o;
void main(){ vec3 c=texture(uTex,vT).rgb; float l=dot(c,vec3(.4,.45,.15)); c*=1.+vS; c=mix(c,c*mix(.50,1.12,smoothstep(.16,.46,l)),vQ*.8); o=vec4(c,1.); }`;
  // hang(curtain) -> null, or { open(done) } once the cloth is up
  function hang(el) {
    const cv = document.createElement('canvas'); let gl; try { gl = cv.getContext('webgl2', { alpha: true, antialias: true, powerPreference: 'low-power' }); } catch { gl = null; } if (!gl) return null;
    const im = new Image(); im.decoding = 'async'; im.src = el.dataset.cloth; let ready = false, dead = false, opened = 0, done = null, raf = 0, wait = 0, asked = 0, late = 0, sway = 0, before = 0;
    const api = { ready: () => ready, open(cb) { opened = performance.now(); done = cb; clearTimeout(wait); cancelAnimationFrame(raf); raf = requestAnimationFrame(draw); } }; let draw = null;
    const start = () => {
      if (dead || opened) return; const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; }; const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return; gl.useProgram(pr);
      const NX = 150, NY = 36, P = new Float32Array((NX + 1) * (NY + 1) * 2), I = new Uint16Array(NX * NY * 6); let a = 0; for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { P[a++] = i / NX; P[a++] = j / NY; } a = 0; for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const k = j * (NX + 1) + i; I[a++] = k; I[a++] = k + 1; I[a++] = k + NX + 1; I[a++] = k + 1; I[a++] = k + NX + 2; I[a++] = k + NX + 1; }
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, P, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      const U = {}; for (const k of ['uT', 'uO', 'uSide', 'uCrop']) U[k] = gl.getUniformLocation(pr, k); const ratio = im.naturalWidth / im.naturalHeight; cv.className = 'curtain__cloth'; el.prepend(cv);
      const frame = (now) => {
        if (dead) return; const W = cv.clientWidth, H = cv.clientHeight, dpr = Math.min(devicePixelRatio || 1, 2, Math.max(1, Math.sqrt(2.6e6 / (W * H)))), w = Math.round(W * dpr), h = Math.round(H * dpr);
        // soft cloth, moving: 2.6 million points are plenty, and a big screen was drawing five. This note stood in front of the next line
        // until 2026-12-27 and silenced it: the cloth was drawn 300 by 150 and stretched over the window. tools/gates/curtain.mjs measures it now.
        if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; gl.viewport(0, 0, w, h); }
        const O = opened ? (now - opened) / 1000 : 0; gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); sway += Math.min(.1, before ? (now - before) / 1000 : 0); before = now; gl.uniform1f(U.uT, sway); gl.uniform1f(U.uO, Math.max(0, O)); gl.uniform1f(U.uCrop, Math.min(1, w / 2 / h / ratio)); for (const s of [1, -1]) { gl.uniform1f(U.uSide, s); gl.drawElements(gl.TRIANGLES, I.length, gl.UNSIGNED_SHORT, 0); }
        if (!ready) { ready = true; el.classList.add('is-cloth'); } if (O > 1.78) { dead = true; if (done) done(); return; }
        if (opened) { raf = requestAnimationFrame(frame); return; }
        // SHUT, IT MUST NOT TAKE THE MACHINE FROM THE SITE THAT IS LOADING BEHIND IT (2026-12-27). It sways, twenty times a second, and on a
        // machine that cannot keep up with that it hangs still until it opens. Drawn at the full rate on a computer without a graphics card
        // it held the site back from 2 seconds to 14.
        if (asked && performance.now() - asked > 110 && ++late > 1) return;
        asked = performance.now(); wait = setTimeout(() => { raf = requestAnimationFrame(frame); }, 50);
      };
      draw = frame; frame(performance.now());
    };
    (im.decode ? im.decode() : new Promise((r, j) => { im.onload = r; im.onerror = j; })).then(start, () => { dead = true; });
    api.drop = () => { dead = true; cancelAnimationFrame(raf); const x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); }; return api;
  }
  window.DICurtain = { hang };
})();
