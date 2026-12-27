/* The painted things. A thing is a model made in Blender, lit there, and painted: thousands of single brush strokes
   that lie on its surface, each one colour (tools/models/strokes.py). Here they are drawn back to front, so the paint
   turns with the thing. One stroke can also travel from one thing to the next: the caterpillar's paint is the
   butterfly's. No library. Where WebGL2 is missing the still picture under the canvas is what is seen. */
(() => {
  'use strict';
  const VS = `#version 300 es
precision highp float; precision highp sampler2D; precision highp usampler2D;
uniform usampler2D uA; uniform mat4 uView; uniform vec4 uProj; uniform float uMix, uTime, uDraw, uLife; uniform ivec3 uPair; uniform int uCols; uniform float uN;
layout(location=0) in vec2 corner; layout(location=1) in uint id;
out vec2 vUV; out vec3 vCol; flat out float vStamp; out float vLight;
vec3 un(vec2 e){ vec3 v=vec3(e,1.-abs(e.x)-abs(e.y)); if(v.z<0.) v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1., v.y>=0.?1.:-1.); return normalize(v); }
float s8(uint v){ return float(v>127u?int(v)-256:int(v))/127.; }
float s16(uint a,uint b){ int v=int(a|(b<<8)); return float(v>32767?v-65536:v)/32767.*1.6; }
struct S{ vec3 p,n,t,c; float l,w; int part,lv; };
S get(int m,int i){ int k=(m*int(uN)+i)*4; ivec2 q=ivec2(k%uCols,k/uCols); uvec4 a=texelFetch(uA,q,0),b=texelFetch(uA,q+ivec2(1,0),0),c=texelFetch(uA,q+ivec2(2,0),0),d=texelFetch(uA,q+ivec2(3,0),0);
  S s; s.p=vec3(s16(a.x,a.y),s16(a.z,a.w),s16(b.x,b.y)); s.n=un(vec2(s8(b.z),s8(b.w))); s.t=un(vec2(s8(c.x),s8(c.y))); s.l=pow(float(c.z)/255.,2.)*.55; s.w=pow(float(c.w)/255.,2.)*.16; s.c=vec3(d.xyz)/255.; s.lv=int(d.w&7u); s.part=int(d.w>>3); return s; }
vec3 rz(vec3 p,float a){ float c=cos(a),s=sin(a); return vec3(c*p.x-s*p.y,s*p.x+c*p.y,p.z); }
vec3 ry(vec3 p,float a){ float c=cos(a),s=sin(a); return vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z); }
// How each thing moves by itself: 0 still, 1 the caterpillar walks, 2 the cocoon hangs, 3 the butterfly's wings.
void live(inout S s,int kind){ if(uLife<=0.) return; float t=uTime;
  if(kind==1){ float w=sin(t*2.6-s.p.x*4.2)*.045*uLife; float k=smoothstep(-1.05,-.55,s.p.x); s.p.z+=w*k+sin(t*1.3)*.012*(1.-k)*uLife; s.p.x+=cos(t*2.6-s.p.x*4.2)*.016*k*uLife; if(s.part==0){ float a=sin(t*.9)*.05*uLife; vec3 o=vec3(-.72,0.,.17); s.p=ry(s.p-o,a)+o; s.n=ry(s.n,a); s.t=ry(s.t,a);} }
  if(kind==2&&s.part==0){ float a=sin(t*1.15)*.075*uLife; vec3 o=vec3(0.,0.,.74); s.p=ry(s.p-o,a)+o; s.n=ry(s.n,a); s.t=ry(s.t,a); }
  if(kind==3){ float f=(.30+.42*sin(t*3.1)+.12*sin(t*6.2+1.))*uLife; float sd=s.part==0?1.:s.part==1?-1.:0.; if(sd!=0.){ s.p=rz(s.p,-sd*f); s.n=rz(s.n,-sd*f); s.t=rz(s.t,-sd*f);} s.p.z+=sin(t*3.1+2.6)*.03*uLife; } }
float h(float n){ return fract(sin(n*127.1)*43758.5453); }
void main(){
  int i=int(id); S a=get(uPair.x,i); live(a,uPair.z&3); vec3 P=a.p,N=a.n,T=a.t,C=a.c; float len=a.l,wid=a.w,fl=1.; float r1=h(float(i)+.5),r2=h(float(i)+7.5);
  if(uMix>0.){ S b=get(uPair.y,i); live(b,uPair.z>>2); float g=clamp(uMix*1.7-r1*.45-.25*(a.p.x+1.)*.5,0.,1.); g=g*g*(3.-2.*g); float arc=sin(g*3.14159);
    P=mix(a.p,b.p,g); float sw=arc*(.55+.7*r2); float an=g*3.6+r1*6.283; P+=vec3(cos(an)*sw*.55,-arc*.25+sin(an)*sw*.3,sin(an)*sw*.42+arc*.10); N=normalize(mix(a.n,b.n,g)+1e-4); T=normalize(mix(a.t,b.t,g)+vec3(-sin(an),0.,cos(an))*arc*1.5+1e-4); C=mix(a.c,b.c,g); len=mix(a.l,b.l,g)*(1.-.25*arc); wid=mix(a.w,b.w,g); fl=arc; }
  vec3 p=(uView*vec4(P,1.)).xyz, n=mat3(uView)*N, t=mat3(uView)*T; float nv=n.z; float face=mix(smoothstep(-.02,.16,nv),1.,fl);
  // the brush goes over it once, broad strokes first
  float at=(float(a.lv)*.12+r1*.34)+.12*(a.p.x+1.); float dr=clamp((uDraw*1.35-at)*5.,0.,1.);
  vec3 sd=normalize(cross(t,vec3(0.,0.,1.))+1e-5); float half_w=wid*.62*face*mix(clamp(nv*1.3+.35,.45,1.),1.,fl)*step(.001,dr);
  vec2 q=corner; float along=mix(-1.,q.x,1.); along=-1.+(q.x+1.)*dr; vec3 v=p+t*len*.56*along+sd*half_w*q.y; v.z+=float(a.lv)*.004;
  float z=uProj.w-v.z; gl_Position=vec4(v.xy*uProj.xy*(uProj.w/z),-(v.z+.035)*.3*(uProj.w/z),1.);
  vUV=vec2((q.x+1.)*.5,(q.y+1.)*.5); vCol=C; vStamp=floor(r2*8.); vLight=(r1-.5)*.02;
}`;
  const BV = VS.slice(0, VS.indexOf('layout(location=0)')).replace('uniform float uMix','uniform float uSide; uniform float uMix') + `layout(location=2) in vec3 pos; layout(location=3) in vec4 col; out vec3 vCol; out vec3 vP; ` + VS.slice(VS.indexOf('struct S{'), VS.indexOf('S get(')) + VS.slice(VS.indexOf('vec3 rz('), VS.indexOf('float h(float')) + `
void main(){ S s; s.p=pos*1.6; s.n=s.t=vec3(0.,0.,1.); s.part=int(col.a*255.+.5); live(s,uSide<.5?uPair.z&3:uPair.z>>2); vec3 p=(uView*vec4(s.p,1.)).xyz; p.xy*=.996; float z=uProj.w-p.z; gl_Position=vec4(p.xy*uProj.xy*(uProj.w/z),-(p.z-.012)*.3*(uProj.w/z),1.); vCol=col.rgb; vP=pos*1.6; }`;
  const BF = `#version 300 es
precision highp float; uniform float uMix, uSide, uDraw; in vec3 vCol; in vec3 vP; out vec4 o; float h3(vec3 p){ return fract(sin(dot(floor(p*120.),vec3(12.9,78.2,37.7)))*43758.5); }
void main(){ float r=h3(vP); float gone=uSide<.5?clamp((uMix*1.7-.125*(vP.x+1.)-r*.30)*9.,0.,1.):1.-step(.84+r*.13,uMix); if(uMix<=0.) gone=uSide<.5?0.:1.; float at=(.62+r*.34+.12*(vP.x+1.)); if(uDraw*1.35<at) gone=1.; if(gone>.5) discard; o=vec4(vCol,1.); }`;
  const FS = `#version 300 es
precision highp float; uniform sampler2D uStamp; in vec2 vUV; in vec3 vCol; flat in float vStamp; in float vLight; out vec4 o;
void main(){ vec2 u=vec2(vUV.x,(vStamp+clamp(vUV.y,.02,.98))/8.); vec2 s=texture(uStamp,u).rg; float a=s.r; if(a<.02) discard; vec3 c=vCol*(1.+(s.g-.5)*.15+vLight); o=vec4(c*a,a); }`;

  // His brush, hair by hair (tools/paint/brush.py stamps, hand.py bristles): eight of them. Red is the paint, green its ridges.
  let stampData = null; const SW = 128, SH = 32, SN = 8;
  function stamps() {
    if (stampData) return stampData; let s = 50; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    const d = new Uint8Array(SW * SH * SN * 2), clamp = (v) => v < 0 ? 0 : v > 1 ? 1 : v, at = (a, t) => { const x = t * (a.length - 1), i = Math.min(a.length - 2, x | 0), f = x - i, g = f * f * (3 - 2 * f); return a[i] * (1 - g) + a[i + 1] * g; };
    for (let k = 0; k < SN; k++) {
      const hair = Array.from({ length: 15 }, rnd), ends = Array.from({ length: 9 }, rnd), rows = Array.from({ length: SH }, () => Array.from({ length: 5 }, rnd));
      for (let y = 0; y < SH; y++) for (let x = 0; x < SW; x++) {
        const v = y / (SH - 1) * 2 - 1, u = x / (SW - 1), av = Math.abs(v), hr = at(hair, y / (SH - 1)), al = at(rows[y], u), e = at(ends, y / (SH - 1));
        const body = clamp((1 - Math.pow(av, 2.6)) * 3.2) * clamp(u * 12) * clamp((1 - u + (hr - .5) * .42) * 5) * (.62 + .7 * hr) * (.8 + .4 * al);
        const q = clamp(1 - av * av * clamp((u - .55) * 2.2) - av * av * clamp((.18 - u) * 4) * .8) * clamp((1 - u - e * .22) * 4.5); const i = ((k * SH + y) * SW + x) * 2;
        d[i] = Math.round(clamp(body * 1.25 * Math.pow(q, .7)) * 255); d[i + 1] = Math.round(clamp(.25 + hr * .55 + (al - .5) * .3 + (v < -.55 ? .16 : v > .6 ? -.16 : 0)) * 255);
      }
    }
    return (stampData = d);
  }
  const cache = {};
  const load = (url) => cache[url] || (cache[url] = fetch(url).then((r) => { if (!r.ok) throw new Error(url); return r.arrayBuffer(); }).then((b) => {
    const h = new Uint32Array(b, 0, 2), n = h[0], m = h[1], sz = new Uint32Array(b, 8, m * 2), up = (x) => (x + 3) & ~3, cols = 2048, rows = Math.ceil(n * m * 4 / cols), px = new Uint8Array(cols * rows * 4), pos = new Float32Array(n * m * 4); let at = 8 + m * 8; const src = new Uint8Array(b, at), body = []; const each = up(n * 16);
    at += each * m; for (let k = 0; k < m; k++) { const nv = sz[k * 2], nt = sz[k * 2 + 1]; const p = new Int16Array(b, at, nv * 3); at += up(nv * 6); const c = new Uint8Array(b, at, nv * 4); at += nv * 4; const t = new Uint16Array(b, at, nt * 3); at += up(nt * 6); body.push({ p, c, t }); }
    const dv = new DataView(px.buffer);
    for (let k = 0; k < m; k++) for (let c = 0; c < 16; c++) { const o = k * each + c * n; for (let i = 0; i < n; i++) px[(k * n + i) * 16 + c] = src[o + i]; }
    for (let i = 0; i < n * m; i++) { for (let j = 0; j < 3; j++) pos[i * 4 + j] = dv.getInt16(i * 16 + j * 2, true) / 32767 * 1.6; pos[i * 4 + 3] = (px[i * 16 + 15] & 7) * .012; }
    return { n, m, cols, rows, px, pos, body };
  }));

  /* paint(canvas, url, {kinds, fov, lift}) -> { set({turn, tilt, mix, from, to, draw, life, scale}), draw(time), ok } */
  async function paint(canvas, url, opt) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: true, depth: true, powerPreference: 'low-power' }); if (!gl) return null;
    const data = await load(url); const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const NAMES = ['uA', 'uView', 'uProj', 'uMix', 'uTime', 'uDraw', 'uLife', 'uPair', 'uCols', 'uN', 'uStamp', 'uSide'];
    const make = (v, f) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (const k of NAMES) u[k] = gl.getUniformLocation(p, k); return { p, u }; };
    const paintP = make(VS, FS), bodyP = make(BV, BF), pr = paintP.p, U = paintP.u; gl.useProgram(pr);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8UI, data.cols, data.rows, 0, gl.RGBA_INTEGER, gl.UNSIGNED_BYTE, data.px); for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, p, gl.NEAREST);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, SW, SH * SN, 0, gl.RG, gl.UNSIGNED_BYTE, stamps()); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const bodies = data.body.map((q) => { const va = gl.createVertexArray(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, q.p, gl.STATIC_DRAW); gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.SHORT, true, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, q.c, gl.STATIC_DRAW); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 0, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, q.t, gl.STATIC_DRAW); return { va, n: q.t.length }; });
    const sva = gl.createVertexArray(); gl.bindVertexArray(sva); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const n = data.n, ids = new Uint32Array(n), key = new Uint16Array(n), count = new Uint32Array(4097); const ib = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, ib); gl.bufferData(gl.ARRAY_BUFFER, n * 4, gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(1); gl.vertexAttribIPointer(1, 1, gl.UNSIGNED_INT, 0, 0); gl.vertexAttribDivisor(1, 1);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.uniform1i(U.uA, 0); gl.uniform1i(U.uStamp, 1); gl.uniform1i(U.uCols, data.cols); gl.uniform1f(U.uN, n);
    const st = Object.assign({ turn: 0, tilt: .1, mix: 0, from: 0, to: 0, draw: 1, life: 0, scale: 1, x: 0, y: 0 }, opt); const V = new Float32Array(16);
    const api = { state: st, ok: true, strokes: n, set(s) { Object.assign(st, s); return api; },
      draw(time) {
        const w = canvas.width, h = canvas.height; if (!w || !h || gl.isContextLost()) return; const cy = Math.cos(st.turn), sy = Math.sin(st.turn), cx = Math.cos(st.tilt), sx = Math.sin(st.tilt);
        // Blender's ground is z up and the camera looks along +y: x right, z up, -y to the eye. Turn about z, then tilt.
        V[12] = st.x; V[13] = st.y; V[14] = 0; V[15] = 1;
        const X = [cy, -sy, 0], Y = [0, 0, 1], Z = [-sy, -cy, 0]; const row0 = X, row1 = [Y[0] * cx - Z[0] * sx, Y[1] * cx - Z[1] * sx, Y[2] * cx], row2 = [Y[0] * sx + Z[0] * cx, Y[1] * sx + Z[1] * cx, Y[2] * sx];
        for (let c = 0; c < 3; c++) { V[c * 4] = row0[c]; V[c * 4 + 1] = row1[c]; V[c * 4 + 2] = row2[c]; V[c * 4 + 3] = 0; }
        const P = data.pos, a = st.from * n * 4, b = st.to * n * 4, m = st.mix, r0 = row2[0], r1 = row2[1], r2 = row2[2]; count.fill(0);
        for (let i = 0; i < n; i++) { const j = a + i * 4; let x = P[j], y = P[j + 1], z = P[j + 2]; if (m > 0) { const k = b + i * 4; x += (P[k] - x) * m; y += (P[k + 1] - y) * m; z += (P[k + 2] - z) * m; } const d = ((x * r0 + y * r1 + z * r2 + P[j + 3] + 2) * 1000) | 0; const v = d < 0 ? 0 : d > 4095 ? 4095 : d; key[i] = v; count[v + 1]++; }
        for (let i = 0; i < 4096; i++) count[i + 1] += count[i]; for (let i = 0; i < n; i++) ids[count[key[i]]++] = i;
        gl.bindBuffer(gl.ARRAY_BUFFER, ib); gl.bufferSubData(gl.ARRAY_BUFFER, 0, ids);
        gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clearDepth(1); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); const f = st.scale * .82, asp = w / h, K = st.kinds || [0];
        const common = (u) => { gl.uniform4f(u.uProj, asp > 1 ? f / asp : f, asp > 1 ? f : f * asp, 0, 6.6); gl.uniformMatrix4fv(u.uView, false, V); gl.uniform1f(u.uMix, m); gl.uniform1f(u.uTime, time || 0); gl.uniform1f(u.uDraw, st.draw); gl.uniform1f(u.uLife, st.life); gl.uniform3i(u.uPair, st.from, st.to, (K[st.from] || 0) | ((K[st.to] || 0) << 2)); };
        // first the thing itself, then its paint over it
        gl.useProgram(bodyP.p); common(bodyP.u); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND);
        for (const side of m > 0 ? [0, 1] : [0]) { const q = bodies[side ? st.to : st.from]; gl.uniform1f(bodyP.u.uSide, side); gl.bindVertexArray(q.va); gl.drawElements(gl.TRIANGLES, q.n, gl.UNSIGNED_SHORT, 0); }
        gl.useProgram(pr); common(U); gl.bindVertexArray(sva); gl.enable(gl.BLEND); gl.depthMask(false); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n);
      } };
    return api;
  }
  window.DIPaint = { paint, load };
})();
