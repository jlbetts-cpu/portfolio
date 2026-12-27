/* The things on the page are real: modelled in Blender, their light baked into their skins, their skins painted
   (tools/models/live.py), and drawn here so they can be turned. They look at the pointer, and each does its own thing
   when you reach for it: the slips fly out of the hat, the masks turn, the mime finds the wall, the class hops.
   And then they are PAINTED, every frame, after they are drawn (2026-12-27: "make sure the 3D models have the painted effect
   over them after"). It is the landscapes' own hand (tools/paint/hand.py), on the card: a few thousand touches of the same
   brush, broad ones first, each the colour of what is under it, lying the way the form runs, stopping at an edge. Each touch
   belongs to a spot on the thing's skin, so the paint turns with it and never swims.
   NOTHING IS DRAWN UNTIL YOU REACH FOR IT (2026-12-27, Jayden: "fix the lags please and loading to be more optimized"). Each
   thing used to turn a little as the page went by, and one trip down the page repainted them with 22.8 million touches of the
   brush. The still under each canvas is the same drawing at rest, so now that is what stands there while the page moves. A
   thing is made ready only once the page has come to rest with it on the screen: fetched, unpacked and given its touches in
   a worker, handed to the graphics card in the quiet, and first drawn for a pointer or a finger. It is let go when it leaves.
   One drawing surface is shared by all of them. Without WebGL2, or with reduced motion, the still is what is seen. */
(() => {
  'use strict';
  const still = matchMedia('(prefers-reduced-motion: reduce)'); const root = document.documentElement;
  /* THE QUIET. Work that would cost a frame (a file unpacked, a picture handed to the graphics card, a shader made) waits here
     until the page has loaded, the curtain is up and nothing has scrolled for a fifth of a second, and then goes one piece at a
     time. js/breeze.js waits in the same line, so two pieces never land on one frame.
     WHILE THE CURTAIN IS SHUT IT DOES NOT WAIT AT ALL (2026-12-27, Jayden: "the site should load when the curtains are closed so it
     doesnt lag load when you are in the site"). There is nobody to disturb yet, so the line runs straight through, with a breath
     between pieces for the cloth to be drawn, and stock() below puts everything the page has into it. */
  const REST = 200, line = [], settled = new Set(); let moved = -1e4, busy = false, timer = 0;
  let shut = root.classList.contains('curtaining'); document.addEventListener('di:open', () => { shut = false; });
  const calm = () => shut || document.readyState === 'complete' && !root.classList.contains('curtaining') && performance.now() - moved > REST;
  const idle = window.requestIdleCallback ? (f) => requestIdleCallback(f, { timeout: 600 }) : (f) => setTimeout(f, 30);
  const next = () => { if (busy || !line.length) return; if (!calm()) { if (!timer) timer = setTimeout(() => { timer = 0; next(); }, 120); return; } busy = true; (shut ? (f) => setTimeout(f, 0) : idle)(async () => { const job = calm() && line.shift(); if (job) try { await job(); } catch {} busy = false; next(); }); };
  const quiet = (job) => { line.push(job); next(); };
  let resting = 0; const watch = () => { const left = REST - (performance.now() - moved); if (left > 0) { resting = setTimeout(watch, left + 8); return; } resting = 0; settled.forEach((f) => f()); };
  addEventListener('scroll', () => { moved = performance.now(); if (!resting) resting = setTimeout(watch, REST + 8); }, { passive: true });
  const moving = () => performance.now() - moved < REST;
  const VS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec3 aPos; layout(location=1) in uvec2 aTag; layout(location=2) in vec2 aNor; layout(location=3) in vec2 aUV;
uniform vec3 uLo, uSize; uniform mat4 uPart[16]; uniform mat4 uVP, uObj; uniform vec4 uWalk; uniform int uWalker;
out vec3 vN, vP, vR; out vec2 vUV; flat out int vC;
vec3 un(vec2 e){ vec3 v=vec3(e,1.-abs(e.x)-abs(e.y)); if(v.z<0.) v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1., v.y>=0.?1.:-1.); return normalize(v); }
void main(){ int p=int(aTag.x); vec3 q=uLo+aPos*uSize, n=un(aNor); if(p==uWalker){ float s=q.x*uWalk.y-uWalk.z; q.z+=max(0.,sin(s))*uWalk.x; q.x+=cos(s)*uWalk.x*.35; }
  mat4 m=uObj*uPart[p]; vec4 w=m*vec4(q,1.); vP=w.xyz; vR=n; vN=mat3(m)*n; vUV=aUV; vC=int(aTag.y); gl_Position=uVP*w; }`;
  const FS = `#version 300 es
precision highp float; uniform sampler2D uSkin; uniform vec3 uEye, uGround, uSky; uniform float uGlow, uAlpha;
in vec3 vN, vP, vR; in vec2 vUV; flat in int vC; out vec4 o;
const vec3 L=vec3(-.476,-.571,.669);
float box(vec3 r, vec3 d, vec2 s, float k){ vec3 x=normalize(cross(d,vec3(0.,0.,1.))), y=cross(x,d); float f=dot(r,d); vec2 q=vec2(dot(r,x),dot(r,y))/max(f,.05); vec2 e=smoothstep(s+k,s-k,abs(q)); return e.x*e.y*step(.05,f); }
// The place, as a thing standing in it sees it: ground, sky, a dark line of trees between, the sun and one tall window of light.
vec3 around(vec3 r, float k){ float y=r.z; vec3 g=uGround*mix(.35,.95,smoothstep(-1.,0.,y)); vec3 s=mix(vec3(1.02,.98,.93),uSky,smoothstep(0.,.75,y)); vec3 c=mix(g,s,smoothstep(-.02-k,.02+k,y)); c*=1.-.46*exp(-pow((y+.07)/(.06+k*.6),2.))*(1.-k);
  c+=vec3(1.,.94,.84)*2.1*box(r,normalize(L),vec2(.42,.42),.03+k)*(1.-k*.7); c+=vec3(.86,.92,1.)*.9*box(r,normalize(vec3(.86,-.42,.30)),vec2(.13,.95),.03+k)*(1.-k*.7); c+=vec3(1.,.97,.92)*1.1*box(r,normalize(vec3(-.42,-.88,.16)),vec2(.10,.80),.04+k)*(1.-k*.6); return c; }
void main(){ vec3 n=normalize(vN), v=normalize(uEye-vP); bool glass=vC==5; if(dot(n,v)<0.) n=-n; float nv=clamp(dot(n,v),0.,1.), f=pow(1.-nv,5.); vec3 r=reflect(-v,n); vec3 c;
  if(glass){ vec3 e=around(r,.02); float a=clamp(.05+.55*f+.16*pow(1.-nv,2.),0.,1.); vec3 g=e*(.04+.9*f)+vec3(1.,.8,.45)*uGlow*.10; float hi=max(max(g.r,g.g),g.b); a=max(a,min(1.,hi)); o=vec4(sqrt(min(g+vec3(.72,.82,.88)*.04,1.)),1.)*vec4(vec3(1.),1.); o=vec4(o.rgb*a,a)*uAlpha; return; }
  vec3 b=texture(uSkin,vUV).rgb; b*=b; float turn=dot(n,L)-dot(normalize(vR),L); b*=1.+.42*clamp(turn,-.8,.8); float lum=dot(b,vec3(.3,.59,.11)); float open=smoothstep(.0,.22,lum);
  if(vC==3) c=mix(b,vec3(.90,.92,.96)*around(r,.05)*(.50+.50*open),.84);
  else if(vC==4){ vec3 h=b/(max(b.r,.001)); vec3 t=mix(vec3(1.,.68,.27),h,.45); c=mix(b,t*around(r,.10)*(.40+.68*open),.62)+vec3(1.,.8,.45)*.02; }
  else if(vC==6){ vec3 e=around(r,.02); c=b*(.72+.55*nv)+b*vec3(1.6,.5,.5)*pow(1.-nv,2.)*.5+e*(.05+.75*f); }
  else if(vC==8){ vec3 e=around(r,.02); float q=dot(r,vec3(.5,-.2,.8)); c=mix(vec3(.012,.014,.030),vec3(.16,.07,.30),smoothstep(.1,.9,q))+vec3(.02,.12,.16)*smoothstep(.6,-.4,q)+e*(.07+.5*f); }
  else if(vC==2) c=b+around(r,.05)*(.045+.55*f)*(.3+.7*open);
  else if(vC==1) c=b+around(r,.32)*(.022+.20*f)*(.3+.7*open);
  else if(vC==9) c=b*(1.+1.5*pow(1.-nv,2.5))+vec3(.05,.045,.07)*pow(1.-nv,3.);
  else if(vC==7) c=mix(b*.8,vec3(1.,.80,.42)*(1.+uGlow),clamp(uGlow,0.,1.));
  else if(vC==10){ float h=clamp((vP.z-.10)/1.0,0.,1.), g=pow(1.-nv,1.4); c=mix(vec3(1.,.86,.40),vec3(1.,.20,.012),clamp(h*.95+g*.75-.12,0.,1.))*(.92+.18*uGlow); c+=vec3(.5,.42,.2)*pow(nv,3.)*(1.-h)*.6; }
  else c=b;
  o=vec4(sqrt(clamp(c,0.,1.)),1.)*uAlpha; }`;
  // One touch of the brush. It finds its spot on the skin, looks at the picture just drawn, and is laid there if the spot can be seen.
  const BVS = `#version 300 es
precision highp float; precision highp int;
layout(location=0) in vec3 aPos; layout(location=1) in uvec2 aTag; layout(location=2) in vec2 aNor; layout(location=3) in vec4 aRnd;
uniform vec3 uLo, uSize, uEye; uniform mat4 uPart[16]; uniform mat4 uVP, uObj; uniform sampler2D uPic, uDeep; uniform vec2 uRes, uTouch; uniform float uLod, uLim, uKeep, uVary;
out vec2 vUV; out vec3 vC;
vec3 un(vec2 e){ vec3 v=vec3(e,1.-abs(e.x)-abs(e.y)); if(v.z<0.) v.xy=(1.-abs(v.yx))*vec2(v.x>=0.?1.:-1., v.y>=0.?1.:-1.); return normalize(v); }
float lin(float d){ return 30./(60.-d*59.5); }
vec4 pic(vec2 s, float l){ vec4 c=textureLod(uPic,s,l); return vec4(c.rgb/max(c.a,.004),c.a); }
const vec3 Y=vec3(.3,.59,.11);
void main(){ gl_Position=vec4(2.,2.,2.,1.); vUV=vec2(0.); vC=vec3(0.); int p=int(aTag.x); mat4 m=uObj*uPart[p]; vec4 w=m*vec4(uLo+aPos*uSize,1.); vec3 n=normalize(mat3(m)*un(aNor)); if(dot(n,normalize(uEye-w.xyz))<.04) return;
  vec4 c=uVP*w; vec2 s=c.xy/c.w*.5+.5; float d=c.z/c.w*.5+.5; if(any(lessThan(s,vec2(0.)))||any(greaterThan(s,vec2(1.)))) return; if(lin(d)>lin(textureLod(uDeep,s,0.).r)+.035) return;
  vec4 own=pic(s,uLod); if(own.a<.22) return; vec2 px=1./uRes; float e=uTouch.y*.9;
  // which way: along an edge where there is one, round the form everywhere else
  vec2 J=vec2(0.); for(int i=0;i<2;i++){ float q=e*(i==0?1.:2.4), l=uLod+float(i); vec4 a=pic(s+vec2(q,0.)*px,l), b=pic(s-vec2(q,0.)*px,l), f=pic(s+vec2(0.,q)*px,l), g=pic(s-vec2(0.,q)*px,l); vec2 k=vec2(dot(a.rgb,Y)*a.a+a.a*.6-dot(b.rgb,Y)*b.a-b.a*.6,dot(f.rgb,Y)*f.a+f.a*.6-dot(g.rgb,Y)*g.a-g.a*.6); J+=vec2(k.x*k.x-k.y*k.y,2.*k.x*k.y)/(dot(k,k)+.02); }
  vec4 nc=uVP*vec4(n,0.); vec2 k=nc.xy*uRes; k/=length(uVP[0].xy*uRes)+1e-4; J+=vec2(k.x*k.x-k.y*k.y,2.*k.x*k.y)*1.6; J-=vec2(cos(-.5),sin(-.5))*.16;
  float t=.5*atan(J.y,J.x)+1.5708+(aRnd.x-.5)*.34; vec2 u=vec2(cos(t),sin(t)), v=vec2(-u.y,u.x); vec2 z=uTouch*(.72+.56*aRnd.yz);
  float det=0.; { vec4 a=pic(s,max(uLod-1.,0.)), b=pic(s,uLod+2.2); det=max(max(abs(a.r-b.r),abs(a.g-b.g)),abs(a.b-b.b))+(1.-b.a)*.5; } if(uKeep>0.&&det<uKeep*(.4+aRnd.w)) return;
  // a stroke stops at an edge: shorter, thinner, or not made at all
  float fit=.26, thin=.34; for(int i=1;i<=3;i++){ float f=float(i)/3.; bool ok=true; for(int j=-1;j<=1;j+=2){ vec4 a=pic(s+u*z.x*.5*f*float(j)*px,1.); vec3 g=abs(a.rgb-own.rgb); ok=ok&&a.a>.55&&max(max(g.r,g.g),g.b)<uLim; } if(!ok) break; fit=f; }
  for(int i=1;i<=2;i++){ float f=float(i)*.5; bool ok=true; for(int j=-1;j<=1;j+=2){ vec4 a=pic(s+v*z.y*.5*f*float(j)*px,1.); vec3 g=abs(a.rgb-own.rgb); ok=ok&&a.a>.45&&max(max(g.r,g.g),g.b)<uLim*1.15; } if(!ok) break; thin=f; }
  if(uKeep==0.&&fit<.3&&thin<.4) return; z*=vec2(fit,thin);
  // its own colour: a little lighter or darker, a step round the wheel to a neighbour, never grey
  float lum=dot(own.rgb,Y), mid=.45+.75*sin(clamp(lum,.06,.94)*3.1416), o=(aRnd.w-.5)*2.; float turn=(aRnd.x+aRnd.y-1.)*.30*uVary; vec2 iq=vec2(dot(own.rgb,vec3(.596,-.274,-.322)),dot(own.rgb,vec3(.211,-.523,.312))); iq=mat2(cos(turn),sin(turn),-sin(turn),cos(turn))*iq*(1.08+(aRnd.z-.5)*.24); lum+=o*uVary*mid*.085;
  vC=clamp(vec3(lum+.956*iq.x+.621*iq.y,lum-.272*iq.x-.647*iq.y,lum-1.106*iq.x+1.703*iq.y),0.,1.);
  vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1); vUV=(vec2(floor(aRnd.x*1.999),floor(aRnd.z*3.999))+q)*vec2(.5,.25); q=q*2.-1.; vec2 at=s+(u*q.x*z.x*.5+v*q.y*z.y*.5)*px; gl_Position=vec4(at*2.-1.,0.,1.); }`;
  const BFS = `#version 300 es
precision mediump float; uniform sampler2D uBrush; in vec2 vUV; in vec3 vC; out vec4 o; void main(){ float a=texture(uBrush,vUV).r; a=clamp(a*1.12,0.,1.)*.94; o=vec4(vC*a,a); }`;
  // The ground the touches go down on: the picture itself, softened. And, last, what no brush could say, left as it was.
  const QVS = `#version 300 es
out vec2 vS; void main(){ vS=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; gl_Position=vec4(vS*2.-1.,0.,1.); }`;
  const QFS = `#version 300 es
precision highp float; uniform sampler2D uPic; uniform float uLod, uLast; in vec2 vS; out vec4 o;
void main(){ vec4 a=textureLod(uPic,vS,0.); if(uLast<.5){ vec4 b=textureLod(uPic,vS,uLod); o=vec4(b.rgb/max(b.a,.004)*a.a,a.a); return; } vec4 b=textureLod(uPic,vS,uLod+2.4); vec3 g=abs(a.rgb/max(a.a,.004)-b.rgb/max(b.a,.004)); float k=smoothstep(.16,.42,max(max(g.r,g.g),g.b))*uLast; o=a*k; }`;
  // broad, middle, fine: how long and how wide on a picture 1024 across, how many deep, how far they look for an edge, how much there must be to say
  const HAND = [[72, 17, 2.8, .13, 0], [40, 9.5, 2.9, .15, 0], [20, 5, 1.8, .20, .085]];
  // Matrices, column by column, as the card reads them.
  const I = () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
  const at = (x, y, z) => { const m = I(); m[12] = x; m[13] = y; m[14] = z; return m; };
  const size = (x, y = x, z = x) => { const m = I(); m[0] = x; m[5] = y; m[10] = z; return m; };
  const spin = (a, x, y, z) => { const c = Math.cos(a), s = Math.sin(a), t = 1 - c, l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; return new Float32Array([t * x * x + c, t * x * y + s * z, t * x * z - s * y, 0, t * x * y - s * z, t * y * y + c, t * y * z + s * x, 0, t * x * z + s * y, t * y * z - s * x, t * z * z + c, 0, 0, 0, 0, 1]); };
  const about = (p, ...ms) => mul(mul(at(p[0], p[1], p[2]), ms.reduce(mul)), at(-p[0], -p[1], -p[2]));
  const nrm = (v) => { const l = Math.hypot(...v); return v.map((q) => q / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  function camera(c) { const f = nrm(c.to.map((v, i) => v - c.at[i])), s = nrm(cross(f, [0, 0, 1])), u = cross(s, f), e = c.at, x = 1 / Math.tan(c.fov * Math.PI / 360), y = x * c.w / c.h, n = .5, r = 60; const V = new Float32Array([s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, e), -dot(u, e), dot(f, e), 1]), P = new Float32Array([x, 0, 0, 0, 0, y, 0, 0, 0, 0, (r + n) / (n - r), -1, 0, 0, 2 * r * n / (n - r), 0]); return mul(P, V); }

  let gl = null, glc = null, U = null, dead = false, oil = null, begun = null; const rooms = new Map();
  // The shaders are asked for all at once and looked at only when the browser says they are done: asking sooner stops the page until they are.
  function program(vs, fs, names) {
    const p = gl.createProgram(), sh = (t, src) => { const o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); gl.attachShader(p, o); }; sh(gl.VERTEX_SHADER, vs); sh(gl.FRAGMENT_SHADER, fs); gl.linkProgram(p);
    return async () => { const x = gl.getExtension('KHR_parallel_shader_compile'); if (x) for (let i = 0; i < 400 && !gl.getProgramParameter(p, x.COMPLETION_STATUS_KHR); i++) await new Promise((r) => setTimeout(r, 12)); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = { p }; for (const k of names) u[k] = gl.getUniformLocation(p, k); return u; };
  }
  const begin = () => begun || (begun = (async () => {
    glc = document.createElement('canvas'); gl = glc.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' }); if (!gl) { dead = true; return false; }
    glc.addEventListener('webglcontextlost', () => { dead = true; gl = null; all.forEach((t) => t.fall()); });
    const el = document.querySelector('[data-brush]'), im = el ? picture(el.dataset.brush) : null, a = program(VS, FS, ['uLo', 'uSize', 'uPart', 'uVP', 'uObj', 'uWalk', 'uWalker', 'uSkin', 'uEye', 'uGround', 'uSky', 'uGlow', 'uAlpha']);
    const b = program(BVS, BFS, ['uLo', 'uSize', 'uPart', 'uVP', 'uObj', 'uEye', 'uPic', 'uDeep', 'uBrush', 'uRes', 'uTouch', 'uLod', 'uLim', 'uKeep', 'uVary']), q = program(QVS, QFS, ['uPic', 'uLod', 'uLast']);
    try { U = await a(); } catch (e) { dead = true; gl = null; return false; }
    try { oil = { b: await b(), q: await q(), bare: gl.createVertexArray(), brush: im ? texture(await im) : null }; } catch (e) { console.warn(e); oil = null; }
    gl.enable(gl.DEPTH_TEST); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); return true;
  })());
  // a picture, decoded away from the page where the browser can, so handing it to the card is only a copy
  async function picture(url, kept) {
    if (window.createImageBitmap) try { const b = kept || await (await fetch(url)).blob(); return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch {}
    const im = new Image(); im.src = url; await im.decode(); return im;
  }
  function texture(im) {
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); if (im.close) im.close(); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t;
  }
  // Where a thing is drawn before it is painted: smooth edges, its picture and how far off each point of it is. One for each size on the page, the last four kept.
  function room(W, H) {
    const key = W + 'x' + H; let r = rooms.get(key); if (r) { rooms.delete(key); rooms.set(key, r); return r; } if (rooms.size > 3) { const [k, o] = rooms.entries().next().value; rooms.delete(k); gl.deleteFramebuffer(o.ms); gl.deleteFramebuffer(o.fb); gl.deleteTexture(o.pic); gl.deleteTexture(o.deep); gl.deleteRenderbuffer(o.c); gl.deleteRenderbuffer(o.d); }
    const n = Math.min(4, gl.getParameter(gl.MAX_SAMPLES)); r = { ms: gl.createFramebuffer(), fb: gl.createFramebuffer(), pic: gl.createTexture(), deep: gl.createTexture(), c: gl.createRenderbuffer(), d: gl.createRenderbuffer() };
    gl.bindFramebuffer(gl.FRAMEBUFFER, r.ms); gl.bindRenderbuffer(gl.RENDERBUFFER, r.c); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.RGBA8, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, r.c); gl.bindRenderbuffer(gl.RENDERBUFFER, r.d); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, gl.DEPTH_COMPONENT24, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r.d); let ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER, r.fb); gl.activeTexture(gl.TEXTURE0); const tx = (t, lv, f, min) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, lv, f, W, H); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, min); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, lv > 1 ? gl.LINEAR : gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); };
    tx(r.pic, Math.floor(Math.log2(Math.max(W, H))) + 1, gl.RGBA8, gl.LINEAR_MIPMAP_LINEAR); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, r.pic, 0); tx(r.deep, 1, gl.DEPTH_COMPONENT24, gl.NEAREST); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, r.deep, 0); ok = ok && gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null); if (!ok) { oil = null; return null; } rooms.set(key, r); return r;
  }
  const hex = (h) => [1, 3, 5].map((i) => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v * v; });
  const ease = (x) => { x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }, clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

  // What each one does. t: seconds since you reached for it. h: how much you are there, 0 to 1. x, y: where the pointer is, -1 to 1.
  const ACTS = {
    mic: (T) => { T.part('head', spin(T.x * .55 * T.h, 0, 0, 1), spin(-T.y * .30 * T.h + Math.sin(T.t * 9) * .10 * Math.exp(-T.t * 2.4), 1, 0, 0)); },
    // people cut out of the class's own photographs: they hop, one after another, and come to rest on their feet
    cut: (T) => { for (let i = 0; i < 8; i++) { const t = T.t - .13 * i, q = clamp(t / .44); T.part('k' + i, at(0, 0, .42 * q * (1 - q)), spin(t > 0 ? Math.sin(t * 8.5) * .055 * Math.exp(-t * 2.1) : 0, 0, 1, 0)); } T.quiet = .4; T.rests = true; },
    slips: (T) => { T.part('hat', spin(Math.sin(T.t * 15) * .07 * Math.exp(-T.t * 3.2), 0, 1, 0)); for (let i = 0; i < 6; i++) { const q = clamp((T.t - .05 * i) / 1.25), up = 4 * q * (1 - q), w = T.n * 1.5 + i * 1.7, k = i - 2.5; T.part('s' + i, at(k * .15 * up + k * .05 * T.h, -.10 * up, (.46 + .09 * (i % 3)) * up + (.17 + .07 * (i % 3) + Math.sin(w) * .025) * T.h), spin(Math.sin(q * 9.4 + i) * .9 * up + Math.sin(w * .8) * .16 * T.h, .2, 1, 0), spin(ease(q) * 6.2832 * (i % 2 ? 1 : -1), 0, 0, 1)); } T.quiet = .5; },
    trunk: (T) => { T.part('lid', spin(-.20 * T.h - Math.sin(T.t * 12) * .05 * Math.exp(-T.t * 2.6), ...T.axis('lid'))); [['c0', .34, 0], ['c1', .56, .10], ['c2', .48, .24]].forEach(([k, z, o]) => { const q = clamp((T.t - o) / .92), up = 4 * q * (1 - q); T.part(k, at(0, 0, z * up + .05 * T.h), spin(ease(q) * 6.2832, k === 'c0' ? 0 : .5, .1, 1)); }); T.quiet = .5; },
    mime: (T) => { T.pane = .30 + 1.2 * T.h; const s = Math.sin(T.t * 3.1) * T.h; T.part('a', spin(s * .055, ...T.axis('a'))); T.also('ah', 'a', spin(-s * .16, 0, 0, 1)); [['al', 'am', 1], ['ar', 'as', -1]].forEach(([u, f, d]) => { T.also(u, 'a', spin(s * d * .16, 0, 1, 0)); const i = T.of[f]; if (i !== undefined) T.M[i] = T.M[T.of[u]]; }); T.quiet = .5; },
    masks: (T) => { const q = ease(clamp(T.t / .95)), r = ease(clamp((T.t - .16) / .95)); T.part('glad', at(0, 0, .05 * Math.sin(T.n * 2) * T.h), spin(q * 6.2832 + T.x * .22 * T.h, 0, 0, 1)); T.part('sad', at(0, 0, .05 * Math.sin(T.n * 2 + 2.4) * T.h), spin(-r * 6.2832 + T.x * .22 * T.h, 0, 0, 1)); T.quiet = .4; },
    ghost: (T) => { T.glow = 1 + .7 * T.h + Math.sin(T.t * 26) * .10 * Math.exp(-T.t * 2.4); T.quiet = .5; T.rests = true; },
    stars: (T) => { for (let i = 0; i < 5; i++) T.part('s' + i, spin(Math.sin(T.n * 1.25 + i * 1.9) * .035 * T.h, 0, 1, 0), spin(ease(clamp((T.t - .09 * i) / 1.15)) * 6.2832, 0, 0, 1)); T.quiet = .3; },
    trifecta: (T) => { T.glow = .25 + 1.1 * T.h + (T.h > .02 ? Math.sin(T.t * 31) * .05 * Math.exp(-T.t * 3) : 0); const b = (T.t * 1.25) % 1, p = (Math.exp(-Math.pow((b - .10) / .055, 2)) + .7 * Math.exp(-Math.pow((b - .30) / .07, 2))) * T.h; T.part('heart', size(1 + .075 * p)); const a = T.near('needle'); T.part('needle', spin(a * T.h + Math.sin(T.t * 6) * .35 * Math.exp(-T.t * 1.5), ...T.axis('needle'))); T.quiet = .45; },
    improv: (T) => { T.part('left', spin(.30 * T.h, 0, 0, 1)); T.part('right', spin(-.30 * T.h, 0, 0, 1)); const q = clamp(T.t / .95), up = 4 * q * (1 - q); T.also('hat', 'left', at(0, 0, .52 * up), spin(ease(q) * 6.2832, .25, .1, 1)); T.quiet = .5; T.rests = true; },
    education: (T) => { const q = clamp(T.t / .62), up = 4 * q * (1 - q), q2 = clamp((T.t - .62) / .34), u2 = 4 * q2 * (1 - q2); T.part('apple', at(0, 0, .34 * up + .07 * u2), spin(ease(q) * 6.2832, 0, 0, 1)); ['b0', 'b1', 'b2', 'b3'].forEach((n, i) => T.part(n, spin([.05, -.11, .13, -.20][i] * T.h, 0, 0, 1))); T.part('lamp', spin(-.16 * T.h, 0, 0, 1)); T.quiet = .5; T.rests = true; },
    chair: (T) => { const k = Math.exp(-T.t * 2) * T.h, q = clamp(T.t / .42); T.lift = 4 * q * (1 - q) * .10; T.shake = Math.sin(T.t * 11) * .075 * k; T.part('back', spin(Math.sin(T.t * 8 + .6) * .20 * k, ...T.axis('back'))); T.part('seat', size(1, 1, 1 + .35 * Math.sin(T.t * 10) * k)); },
  };
  ACTS.circle = ACTS.pull = ACTS.scene = ACTS.dance = ACTS.cast = ACTS.cut;
  // how fine the brush is, for a thing with small parts on a wide card
  const FINE = { trifecta: .62, stars: .5, ghost: .8, slips: .85, trunk: .8, education: .8 };
  // A computer has room for all of them on the card at once, so one reached for is there; a phone keeps the last three and the rest as they were sent.
  const roomy = matchMedia('(hover: hover)').matches && (navigator.deviceMemory || 8) >= 4, thrifty = !!navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
  const all = new Set(), KEEP = roomy ? 99 : 3; let warm = false, frame = 0, fineness = 2, share = 1;
  // MADE READY, away from the page. A model comes packed (tools/models/squeeze.py): gzipped, each point as its step from the last.
  // This lays it out again the way the graphics card reads it, sixteen bytes a point and then the triangles, and throws the brush's
  // touches over its skin so that every bit of it gets its share, then stirred so no side is painted last. It uses nothing from
  // outside itself: its own words are what the worker is given. A browser that cannot unzip keeps the still picture.
  // The bytes are handed straight to the unzipper. They went by way of a Blob until 2026-12-27, and Safari will not let a worker read one when
  // the page was opened from a folder, so not one of the sixteen things answered there ("a lot of the animations dont work from the opened verison").
  async function ready(zip, hand, fine) {
    const un = new DecompressionStream('gzip'), into = un.writable.getWriter(); into.write(zip).catch(() => {}); into.close().catch(() => {});
    const b = new Uint8Array(await new Response(un.readable).arrayBuffer()), jl = new DataView(b.buffer).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + jl))), n = h.n, m = h.all;
    const buf = new ArrayBuffer(n * 16 + m * 2), P = new Uint16Array(buf, 0, n * 8), N = new Int16Array(buf, 0, n * 8), B = new Uint8Array(buf), F = new Uint16Array(buf, n * 16); let o = 8 + jl;
    for (const [k, s] of [[0, 2], [1, 2], [2, 2], [4, 6], [5, 6], [6, 3], [7, 3]]) { for (let i = 0, v = 0; i < n; i++) { const z = b[o + i] | b[o + n + i] << 8; v += z >> 1 ^ -(z & 1); P[i * 8 + k] = v << s; } o += 2 * n; }
    for (const k of [6, 7]) { for (let i = 0, v = 0; i < n; i++) B[i * 16 + k] = v += b[o + i]; o += n; }
    for (let i = 0, top = 0; i < m; i++) { const c = b[o + i] | b[o + m + i] << 8; F[i] = top - c; if (!c) top++; }
    if (!hand) return { buf, h, touches: [] };
    const f = h.solid / 3, S = [0, 1, 2].map((i) => (h.hi[i] - h.lo[i]) / 65535), sum = new Float64Array(f + 1);
    for (let i = 0; i < f; i++) { const a = F[i * 3] * 8, c = F[i * 3 + 1] * 8, d = F[i * 3 + 2] * 8, ax = (P[c] - P[a]) * S[0], ay = (P[c + 1] - P[a + 1]) * S[1], az = (P[c + 2] - P[a + 2]) * S[2], bx = (P[d] - P[a]) * S[0], by = (P[d + 1] - P[a + 1]) * S[1], bz = (P[d + 2] - P[a + 2]) * S[2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx; sum[i + 1] = sum[i] + Math.sqrt(x * x + y * y + z * z) / 2; }
    const k = h.cam, far = Math.hypot(k.at[0] - k.to[0], k.at[1] - k.to[1], k.at[2] - k.to[2]), one = 1024 / (2 * far * Math.tan(k.fov * Math.PI / 360) * Math.min(1, k.h / k.w * .75)), whole = sum[f]; let seed = 7; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const touches = hand.map(([L, W, deep]) => {
      const m = Math.min(14000, Math.round(deep * whole * one * one / (L * W * fine * fine))), out = new ArrayBuffer(m * 16), op = new Uint16Array(out), on = new Int16Array(out), ob = new Uint8Array(out), order = new Uint32Array(m); for (let i = 0; i < m; i++) order[i] = i; for (let i = m - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)), q = order[i]; order[i] = order[j]; order[j] = q; }
      for (let i = 0, t = 0; i < m; i++) { const to = (i + r()) / m * whole; while (t < f - 1 && sum[t + 1] < to) t++; const v0 = F[t * 3], v1 = F[t * 3 + 1], v2 = F[t * 3 + 2], e = Math.sqrt(r()), g = r(), w0 = 1 - e, w1 = e * (1 - g), w2 = e * g, d = order[i] * 8; for (let q = 0; q < 3; q++) op[d + q] = P[v0 * 8 + q] * w0 + P[v1 * 8 + q] * w1 + P[v2 * 8 + q] * w2; ob[d * 2 + 6] = B[v0 * 16 + 6]; ob[d * 2 + 7] = B[v0 * 16 + 7]; const a = w0 > w1 && w0 > w2 ? v0 : w1 > w2 ? v1 : v2; on[d + 4] = N[a * 8 + 4]; on[d + 5] = N[a * 8 + 5]; for (let q = 12; q < 16; q++) ob[d * 2 + q] = r() * 255; }
      return { m, buf: out };
    });
    return { buf, h, touches };
  }
  let hired; const asked = new Map(); let ticket = 0;
  function away(zip, hand, fine) {
    if (hired === undefined) try {
      hired = new Worker(URL.createObjectURL(new Blob([`const ready=${ready};onmessage=async({data:[id,z,h,f]})=>{try{const o=await ready(z,h,f);postMessage([id,o],[o.buf,...o.touches.map((t)=>t.buf)])}catch(e){postMessage([id,null])}}`], { type: 'text/javascript' })));
      hired.onmessage = ({ data: [id, o] }) => { const q = asked.get(id); asked.delete(id); if (o) q.ok(o); else ready(q.zip, q.hand, q.fine).then(q.ok, q.no); };      // a worker that may not is not the end of it: the page does it itself
      hired.onerror = () => { hired = null; asked.forEach((q) => ready(q.zip, q.hand, q.fine).then(q.ok, q.no)); asked.clear(); };
    } catch { hired = null; }
    return hired ? new Promise((ok, no) => { const id = ++ticket; asked.set(id, { ok, no, zip, hand, fine }); hired.postMessage([id, zip, hand, fine]); }) : ready(zip, hand, fine);
  }
  class Thing {
    constructor(el) { this.el = el; this.c = el.querySelector('canvas'); this.x2 = this.c.getContext('2d'); this.name = el.dataset.thing; this.photo = 'cutout' in el.dataset; this.act = ACTS[this.name]; this.host = el.closest('[data-thing-host]') || el; this.x = this.y = this.tx = this.ty = 0; this.yaw = this.pitch = this.vy = this.vp = 0; this.h = this.vh = 0; this.over = false; this.t = 99; this.n = 0; this.p = 0; this.on_ = false; this.live = false; this.ang = 0; all.add(this); }
    // its two files, as they were sent: three and a half megabytes for everything on the page, so they are kept
    bring() { return this.brought || (this.brought = Promise.all([this.el.dataset.mesh, this.el.dataset.skin].map((u, i) => fetch(u, { priority: this.now ? 'auto' : 'low' }).then((r) => { if (!r.ok) throw new Error('no thing'); return i ? r.blob() : r.arrayBuffer(); }))).catch((e) => { this.brought = null; throw e; })); }
    // fetched and unpacked at once if somebody has reached for it (now), and otherwise a piece at a time in the quiet
    load(now) {
      if (now) this.now = true; if (this.asked) return this.asked; const turn = (f) => this.now ? f() : new Promise((ok, no) => quiet(() => { try { ok(f()); } catch (e) { no(e); } }));
      return (this.asked = (async () => {
        if (!await begin() || !gl) return false; const [zip, blob] = await this.bring(), [made, skin] = await Promise.all([away(zip, oil && !this.photo ? HAND.map((q) => q.slice(0, 3)) : null, FINE[this.name] || 1), picture(this.el.dataset.skin, blob)]);
        await turn(() => { if (!gl) return; const { buf, h } = made; this.d = h; this.ib = gl.UNSIGNED_SHORT; this.ibn = 2; this.kept = []; const keep = (o) => { this.kept.push(o); return o; };
          this.va = gl.createVertexArray(); gl.bindVertexArray(this.va); gl.bindBuffer(gl.ARRAY_BUFFER, keep(gl.createBuffer())); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(buf, 0, h.n * 16), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, keep(gl.createBuffer())); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(buf, h.n * 16), gl.STATIC_DRAW);
          for (let i = 0; i < 4; i++) gl.enableVertexAttribArray(i); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 16, 0); gl.vertexAttribIPointer(1, 2, gl.UNSIGNED_BYTE, 16, 6); gl.vertexAttribPointer(2, 2, gl.SHORT, true, 16, 8); gl.vertexAttribPointer(3, 2, gl.UNSIGNED_SHORT, true, 16, 12); gl.bindVertexArray(null);
          this.brushes = made.touches.map(({ m, buf }) => { const va = gl.createVertexArray(); gl.bindVertexArray(va); gl.bindBuffer(gl.ARRAY_BUFFER, keep(gl.createBuffer())); gl.bufferData(gl.ARRAY_BUFFER, buf, gl.STATIC_DRAW); for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); } gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, true, 16, 0); gl.vertexAttribIPointer(1, 2, gl.UNSIGNED_BYTE, 16, 6); gl.vertexAttribPointer(2, 2, gl.SHORT, true, 16, 8); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 16, 12); gl.bindVertexArray(null); return { va, m }; }); });
        await turn(() => { if (!gl) return; this.tex = texture(skin); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 4); });
        const h = this.d; this.of = {}; h.parts.forEach((q, i) => { if (!(q.n in this.of)) this.of[q.n] = i; }); this.M = h.parts.map(I); this.vp_ = camera(h.cam); this.ground = hex(this.el.dataset.ground || '#7fae6a'); this.sky = hex(this.el.dataset.sky || '#cfe2f6');
        // drawn once behind the still, so the first touch of a hand finds it warm
        await turn(() => { this.live = !!gl; if (this.now || !warm || (roomy && this.on_)) { warm = true; this.draw(); if (!this.on_) this.c.width = this.c.height = 0; } }); return this.live;
      })().catch(() => false)); }
    // off the screen it gives its canvas back, and the card its models but for the last few
    rest() { this.awake = this.over = false; this.el.classList.remove('is-live'); this.c.width = this.c.height = 0; if (!this.live) return; all.delete(this); all.add(this); const held = [...all].filter((t) => t.live && !t.on_); held.slice(0, Math.max(0, held.length - KEEP)).forEach((t) => t.drop()); }
    drop() { if (gl && this.live) { this.kept.forEach((o) => gl.deleteBuffer(o)); this.brushes.forEach((q) => gl.deleteVertexArray(q.va)); gl.deleteVertexArray(this.va); gl.deleteTexture(this.tex); } this.live = this.now = false; this.asked = null; this.el.classList.remove('is-live'); }
    paint(rm, W, H, m, obj) {
      const h = this.d, k = h.cam, P = Math.min(W, H * .75) / 1024 * (FINE[this.name] || 1), q = oil.q, b = oil.b, lod = (px) => Math.max(0, Math.log2(px * P * .55)); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, rm.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, rm.fb); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.disable(gl.DEPTH_TEST); gl.clear(gl.COLOR_BUFFER_BIT); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, rm.deep); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, oil.brush); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, rm.pic); gl.generateMipmap(gl.TEXTURE_2D);
      gl.useProgram(q.p); gl.bindVertexArray(oil.bare); gl.uniform1i(q.uPic, 0); gl.uniform1f(q.uLod, this.photo ? 0 : lod(5)); gl.uniform1f(q.uLast, 0); gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); if (this.photo) { gl.bindVertexArray(null); gl.enable(gl.DEPTH_TEST); return; } gl.enable(gl.BLEND);      // nobody's face is painted over
      gl.useProgram(b.p); gl.uniform1i(b.uPic, 0); gl.uniform1i(b.uDeep, 1); gl.uniform1i(b.uBrush, 2); gl.uniform3fv(b.uLo, h.lo); gl.uniform3f(b.uSize, h.hi[0] - h.lo[0], h.hi[1] - h.lo[1], h.hi[2] - h.lo[2]); gl.uniformMatrix4fv(b.uPart, false, m); gl.uniformMatrix4fv(b.uVP, false, this.vp_); gl.uniformMatrix4fv(b.uObj, false, obj); gl.uniform3fv(b.uEye, k.at); gl.uniform2f(b.uRes, W, H);
      HAND.forEach(([L, B, , lim, keep], i) => { const t = this.brushes[i]; gl.uniform2f(b.uTouch, L * P, B * P); gl.uniform1f(b.uLod, lod(B)); gl.uniform1f(b.uLim, lim); gl.uniform1f(b.uKeep, keep); gl.uniform1f(b.uVary, [.8, 1, .8][i]); gl.bindVertexArray(t.va); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, Math.round(t.m * share)); });
      gl.useProgram(q.p); gl.bindVertexArray(oil.bare); gl.uniform1f(q.uLod, lod(5)); gl.uniform1f(q.uLast, .55); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); gl.bindVertexArray(null); gl.enable(gl.DEPTH_TEST);
    }
    fall() { this.live = false; this.el.classList.remove('is-live'); }
    pivot(k) { return this.d.parts[this.of[k]].p || [0, 0, 0]; } axis(k) { return this.d.parts[this.of[k]].a || [0, 0, 1]; }
    part(k, ...m) { const i = this.of[k]; if (i !== undefined && i < 16) this.M[i] = about(this.pivot(k), ...m); }
    also(k, on, ...m) { const i = this.of[k]; if (i !== undefined) this.M[i] = mul(this.M[this.of[on]], about(this.pivot(k), ...m)); }
    hide(k) { const i = this.of[k]; if (i !== undefined) this.M[i] = size(0); }
    near(k) { const q = this.spot(k), w = Math.atan2(this.x - q[0], this.y - q[1]); let d = w - this.ang; d -= Math.round(d / 6.2832) * 6.2832; this.ang += d * .14; return this.ang; }                        // the way from a part to the pointer, as a needle turns
    spot(k) { const p = this.pivot(k), m = this.vp_, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; return [(m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w, (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w]; }
    step(dt) {
      this.x += (this.tx - this.x) * Math.min(1, dt * 9); this.y += (this.ty - this.y) * Math.min(1, dt * 9); this.t += dt; this.n += dt; const q = this.quiet || 1, goY = this.over ? this.x * .34 * q : 0, goP = this.over ? -this.y * .13 * q : 0;
      this.vh += ((this.over ? 1 : 0) - this.h) * 130 * dt - this.vh * 17 * dt; this.h += this.vh * dt; this.vy += (goY - this.yaw) * 90 * dt - this.vy * 12 * dt; this.yaw += this.vy * dt; this.vp += (goP - this.pitch) * 90 * dt - this.vp * 12 * dt; this.pitch += this.vp * dt;
      // a thing whose move comes to an end (T.rests) comes to rest under a pointer that is not moving, and is drawn again when it does
      const on = this.over ? 1 : 0; return (on && !this.rests) || this.t < 2.6 || Math.abs(this.vy) + Math.abs(this.vp) + Math.abs(this.vh) + Math.abs(goY - this.yaw) + Math.abs(on - this.h) + (on ? Math.abs(this.tx - this.x) + Math.abs(this.ty - this.y) : 0) > .004;
    }
    draw() {
      if (!this.live || !gl) return; const c = this.c, r = this.w || (this.w = c.clientWidth), dpr = Math.min(devicePixelRatio || 1, fineness); let W = Math.round(r * dpr), H = Math.round(W * this.d.cam.h / this.d.cam.w); if (!W) return; if (H > 1500) { W = Math.round(W * 1500 / H); H = 1500; }
      if (c.width !== W || c.height !== H) { c.width = W; c.height = H; } if (glc.width < W || glc.height < H) { glc.width = Math.max(glc.width, W); glc.height = Math.max(glc.height, H); }
      this.shake = this.lift = this.glow = 0; this.walk = [0, 0, 0, 0]; if (this.act) this.act(this);
      const h = this.d, k = h.cam, obj = mul(at(0, 0, this.lift), about([0, 0, k.to[2] * .6], spin(this.yaw, 0, 0, 1), spin(this.pitch, 1, 0, 0), spin(this.shake, 0, 1, 0)));
      const rm = oil && (this.photo || oil.brush && this.brushes) ? room(W, H) : null; gl.useProgram(U.p); gl.bindFramebuffer(gl.FRAMEBUFFER, rm ? rm.ms : null); gl.viewport(0, 0, W, H); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.bindVertexArray(this.va); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.uniform1i(U.uSkin, 0);
      gl.uniform3fv(U.uLo, h.lo); gl.uniform3f(U.uSize, h.hi[0] - h.lo[0], h.hi[1] - h.lo[1], h.hi[2] - h.lo[2]); const m = new Float32Array(256); this.M.slice(0, 16).forEach((q, i) => m.set(q, i * 16)); gl.uniformMatrix4fv(U.uPart, false, m); gl.uniformMatrix4fv(U.uVP, false, this.vp_); gl.uniformMatrix4fv(U.uObj, false, obj); gl.uniform4fv(U.uWalk, this.walk); gl.uniform1i(U.uWalker, this.of.cat === undefined ? -1 : this.of.cat);
      gl.uniform3fv(U.uEye, k.at); gl.uniform3fv(U.uGround, this.ground); gl.uniform3fv(U.uSky, this.sky); gl.uniform1f(U.uGlow, this.glow); gl.uniform1f(U.uAlpha, 1); gl.disable(gl.BLEND); gl.drawElements(gl.TRIANGLES, h.solid, this.ib, 0);
      const x = this.x2; x.globalCompositeOperation = 'copy'; if (h.all > h.solid) { gl.enable(gl.BLEND); gl.depthMask(false); gl.uniform1f(U.uAlpha, this.pane === undefined ? 1 : this.pane); gl.drawElements(gl.TRIANGLES, h.all - h.solid, this.ib, h.solid * this.ibn); gl.depthMask(true); } gl.bindVertexArray(null); if (rm) this.paint(rm, W, H, m, obj);
      x.drawImage(glc, 0, glc.height - H, W, H, 0, 0, W, H); x.globalCompositeOperation = 'source-over';
      const light = (at_, rad, col, a) => { const s = [(at_[0] + 1) / 2 * W, (1 - at_[1]) / 2 * H], g = x.createRadialGradient(s[0], s[1], 0, s[0], s[1], rad * W); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(.35, `rgba(${col},${a * .35})`); g.addColorStop(1, `rgba(${col},0)`); x.fillStyle = g; x.fillRect(0, 0, W, H); };
      if (this.glow > .02 && 'glow' in this.of) light(this.spot('glow'), .15 + .09 * this.glow, '255,214,130', Math.min(.72, this.glow * .42));
    }
  }
  // A machine that cannot keep up with the one thing in hand is given it a little less fine, twice at most, before it is given a slow one.
  // And while the page moves it waits, wherever it has got to: a scroll has the machine to itself.
  settled.add(() => { if ([...all].some((t) => t.awake && t.live && t.on_)) { last = performance.now(); wake(); } });
  let last = 0, pace = 16, run = 0; function tick(now) { frame = 0; if (moving()) return; const gap = now - last, dt = Math.min(.25, gap / 1000 || .016), n = Math.ceil(dt / .034); last = now; let more = false; if (run++ > 2) pace += (Math.min(gap, 120) - pace) * .12; if (run > 16 && pace > 27 && fineness > 1.1) { fineness = fineness > 1.5 ? 1.5 : 1; share *= .8; run = 0; pace = 16; }
    all.forEach((t) => { if (!t.live || !t.on_ || !t.awake) return; for (let i = 0; i < n; i++) t.awake = t.step(dt / n); t.draw(); t.el.classList.add('is-live'); more = more || t.awake; }); if (more) wake(); }
  function wake(t) { if (t) t.awake = true; if (!frame) { if (t) { last = performance.now(); run = 0; } frame = requestAnimationFrame(tick); } }

  function hang(el) {
    if (still.matches) return null; const t = new Thing(el), host = t.host, hovers = matchMedia('(hover: hover)').matches;
    const place = (e) => { const r = t.c.getBoundingClientRect(); t.tx = clamp((e.clientX - r.left) / r.width * 2 - 1, -1.2, 1.2); t.ty = clamp(1 - (e.clientY - r.top) / r.height * 2, -1.2, 1.2); };
    // reached for. Its move begins when it is here to make it, which on a quiet page is at once
    const reach = (fresh) => { t.over = true; t.on_ = true; if (t.live) { if (fresh) t.t = 0; wake(t); return; } t.load(true).then((ok) => { if (ok && t.over) { t.t = 0; wake(t); } }); };
    // a card carried under a pointer by the scroll has not been reached for; if it is still there when the page stops, it has
    let carried = null; const enter = (e) => { place(e); if (!t.over) reach(t.t > .7); };
    settled.add(() => { if (carried && host.matches(':hover')) enter(carried); carried = null; });
    host.addEventListener('pointerenter', (e) => { if (e.pointerType === 'touch') return; if (moving()) carried = e; else enter(e); }); host.addEventListener('pointermove', (e) => { if (e.pointerType === 'touch') return; if (t.over) { place(e); wake(t); } else if (!moving()) enter(e); }, { passive: true }); host.addEventListener('pointerleave', () => { carried = null; if (!t.over) return; t.over = false; wake(t); });
    host.addEventListener('click', (e) => { if (e.target.closest('a,button,input')) return; place(e); t.x = t.tx; t.y = t.ty; reach(true); clearTimeout(t.off); if (!hovers) t.off = setTimeout(() => { t.over = false; wake(t); }, 1600); });
    new IntersectionObserver((es) => { const e = es[es.length - 1]; t.on_ = e.isIntersecting; if (!e.isIntersecting) { t.rest(); return; } if (!thrifty && e.intersectionRatio > .3) quiet(() => { if (t.on_) t.load(); });/* not waited for: it stands in the same line */ }, { threshold: [0, .35] }).observe(el);
    new ResizeObserver(() => { t.w = t.c.clientWidth; if (t.live && t.on_ && t.el.classList.contains('is-live')) t.draw(); }).observe(t.c); return t;
  }
  // Everything there is, brought in while the curtain is shut (js/main.js asks). On a computer each is unpacked, painted for and on the
  // card before it opens. A phone gets the files, the shaders and one object to warm them on, and the one in front of you is unpacked when you stop at it.
  const stock = () => still.matches || thrifty ? Promise.resolve() : Promise.allSettled([begin(), ...[...all].map((t, i) => roomy || !i ? t.load() : t.bring())]);
  window.DIThings = { hang, wake, all, quiet, calm, moving, settled, stock, thrifty };
})();
