// The ring round the main action: Some Wins' PrimaryRing, its blue liquid held still, drawn once and shipped as a picture.
//   node tools/ring.mjs   ->  assets/ring.webp
// It used to be drawn in every visitor's browser: a second kind of WebGL, a shader compiled while the page was starting, and three pictures
// read back out of it as text, for a ring 2.33px wide that never changes (2026-12-27, "fix the lags please and loading to be more
// optimized"). The picture is that same shader's, a port of the app's `blockMesh` (Strata/Shaders/LiquidMesh.metal): the field warped by
// fBm noise, four colour points worked out from the app's blue (deeper, lighter, a step of hue either way) and mixed over it.
import { createRequire } from 'node:module'; import fs from 'node:fs'; import { execFileSync } from 'node:child_process';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright'); const root = new URL('..', import.meta.url).pathname;
const FS = `precision highp float;
uniform vec2 size; uniform vec3 base; uniform float seed, strength, dpr;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); float a=h(i),b=h(i+vec2(1,0)),c=h(i+vec2(0,1)),d=h(i+vec2(1,1)); vec2 u=f*f*(3.-2.*f); return mix(mix(a,b,u.x),mix(c,d,u.x),u.y); }
float fbm(vec2 p){ float v=0.,a=.5; for(int i=0;i<4;i++){ v+=a*n(p); p=p*2.+17.3; a*=.5; } return v; }
vec3 hue(vec3 c,float t){ mat3 Y=mat3(.299,.596,.211,.587,-.274,-.523,.114,-.322,.312), R=mat3(1.,1.,1.,.956,-.272,-1.106,.621,-.647,1.703); vec3 q=Y*c; float a=t*6.2831853,cs=cos(a),sn=sin(a); q.yz=vec2(q.y*cs-q.z*sn,q.y*sn+q.z*cs); return clamp(R*q,0.,1.); }
void main(){ vec2 pos=vec2(gl_FragCoord.x,size.y-gl_FragCoord.y); float unit=max(min(size.x,size.y),1.); vec2 uv=pos/unit,span=size/unit; float t=seed*13.7;
  vec2 q=vec2(fbm(uv*1.6+t+seed*3.1),fbm(uv*1.6+vec2(5.2,1.3)-t+seed*1.7)),w=uv+.45*(q-.5); vec3 cs[4]; cs[0]=base*.70; cs[1]=mix(base,vec3(1.),.32); cs[2]=hue(base,.055); cs[3]=hue(base,-.05); vec3 num=base*.35; float den=.35;
  for(int i=0;i<4;i++){ float fi=float(i); vec2 c=vec2(h(vec2(seed,fi)),h(vec2(fi,seed+3.)))*span; c+=.18*vec2(sin(t*(1.1+fi*.3)+fi),cos(t*(.9+fi*.25)+fi*1.7)); vec2 d=w-c; float wt=exp(-dot(d,d)*3.2); num+=cs[i]*wt; den+=wt; }
  vec3 col=mix(base,num/den,strength); float l=dot(col,vec3(.299,.587,.114)); col=mix(vec3(l),col,1.06); vec2 cell=floor(pos/dpr); col+=(h(cell)+h(cell+7.13)-1.)*.018*strength; gl_FragColor=vec4(clamp(col,0.,1.),1.); }`;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage();
const url = await p.evaluate(([FS, W, H]) => { const c = document.createElement('canvas'); c.width = W; c.height = H; const gl = c.getContext('webgl', { preserveDrawingBuffer: true }), pr = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'], [gl.FRAGMENT_SHADER, FS]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(pr, o); } gl.linkProgram(pr); gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'p'), 2, gl.FLOAT, false, 0, 0); gl.viewport(0, 0, W, H);
  const u = (k) => gl.getUniformLocation(pr, k); gl.uniform2f(u('size'), W, H); gl.uniform3f(u('base'), 0x36 / 255, 0x92 / 255, 0xED / 255); gl.uniform1f(u('seed'), .3); gl.uniform1f(u('strength'), .85); gl.uniform1f(u('dpr'), 2); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); return c.toDataURL('image/png'); }, [FS, 640, 108]);
await b.close(); const png = '/tmp/di-ring.png'; fs.writeFileSync(png, Buffer.from(url.split(',')[1], 'base64')); execFileSync('python3', ['-c', `from PIL import Image; Image.open('${png}').convert('RGB').save('${root}assets/ring.webp', quality=88, method=6)`]); console.log('assets/ring.webp', fs.statSync(root + 'assets/ring.webp').size, 'bytes');
