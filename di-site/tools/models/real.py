# Real things, made of what they are made of: chrome, brass, glass, felt, wood, skin and wing. Nothing here is soft clay.
# Every surface is a grid P(v,u) with its own picture drawn in numpy, so grain, print and wear are drawn, not guessed.
import os, math, json, numpy as np
import place as pl, kit
from cards import *
from PIL import Image, ImageDraw, ImageFilter
CLS = ('matte', 'satin', 'gloss', 'chrome', 'brass', 'glass', 'candy', 'glow', 'lens', 'velvet', 'flame', 'photo')     # js/things.js reads these by number
TAU = 2*math.pi
def fbm(x, y, s=0, o=5): return sum(vnoise(x*2**i, y*2**i, s+i*13)/2**i for i in range(o))
def uv(w, h): return np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h)
def lay(c, d, k): return c*(1-k[..., None])+np.asarray(L(d) if isinstance(d, str) else d)*k[..., None]
flat = lambda c, w=8, h=8: np.repeat(np.repeat(L(c)[None, None], h, 0), w, 1)
def picture(name, a, colour=True):
    """A numpy picture, first row at v=0, as a Blender image."""
    h, w = a.shape[:2]; im = D.images.new(name, w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Linear Rec.709' if colour else 'Non-Color'
    a = a if a.ndim == 3 else np.repeat(a[..., None], 3, 2); im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); im.update(); return im
_n = [0]
def skin(colour, cls='satin', rough=.5, relief=None, deep=.02, sss=0., emit=0.):
    _n[0] += 1; m = D.materials.new(f'real{_n[0]}'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'
    if isinstance(colour, str): b.inputs['Base Color'].default_value = (*srgb(colour), 1)
    else: i = t.nodes.new('ShaderNodeTexImage'); i.image = picture(m.name, colour); t.links.new(u.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], b.inputs['Base Color'])
    if relief is not None: j = t.nodes.new('ShaderNodeTexImage'); j.image = picture(m.name+'r', relief, False); t.links.new(u.outputs[0], j.inputs[0]); p = t.nodes.new('ShaderNodeBump'); p.inputs['Distance'].default_value = deep; p.inputs['Strength'].default_value = 1; t.links.new(j.outputs[0], p.inputs['Height']); t.links.new(p.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.10, .05, .03); b.inputs['Subsurface Scale'].default_value = .5
    if emit: b.inputs['Emission Color'].default_value = (*srgb(colour if isinstance(colour, str) else '#FFFFFF'), 1); b.inputs['Emission Strength'].default_value = emit
    m['cls'] = CLS.index(cls); return m
def surf(part, P, m, UV=None, round_=True, face=None):
    """P: rows by columns by xyz. round_ closes the columns into a ring (the last column repeats the first).
    The light is baked on the side a face looks to, so a sheet says which way that is: face=(x,y,z). Anything closed looks out."""
    P = np.asarray(P, float)
    if round_: P = np.concatenate([P, P[:, :1]], 1)
    h, w = P.shape[:2]; U = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), -1) if UV is None else UV; i = (np.arange(h-1)[:, None]*w+np.arange(w-1)).ravel(); F = np.c_[i, i+1, i+w+1, i+w]
    me = D.meshes.new('surf'); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); l = me.uv_layers.new(name='src'); l.data.foreach_set('uv', U.reshape(-1, 2)[F.ravel()].astype(np.float32).ravel()); me.materials.append(m); o = D.objects.new('surf', me); bpy.context.scene.collection.objects.link(o)
    # weld the seam and the poles, keeping the picture's own corners
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if face is None: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:
        bm.normal_update()
        if sum((f.normal*f.calc_area() for f in bm.faces), Vector()).dot(Vector(face)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); PARTS.setdefault(part, dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o); return o
def turned(part, prof, m, seg=72, at=(0, 0, 0), n=None, wob=None):
    """Turned on a lathe: (radius, height) from the foot up; n rounds the corners between the points."""
    p = np.array(prof, float)
    if n: d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, d[-1], n); p = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]; q = p.copy(); [q.__setitem__(slice(1, -1), (q[:-2]+2*q[1:-1]+q[2:])/4) for _ in range(3)]; p = q
    a = np.linspace(0, TAU, seg, endpoint=False); r = p[:, :1]*(1 if wob is None else wob(np.linspace(0, 1, len(p))[:, None], a[None])); return surf(part, np.stack([r*np.cos(a), r*np.sin(a), np.repeat(p[:, 1:], seg, 1)], -1)+np.array(at), m)
def along(part, C, R, m, seg=20, shape=None, up=(0, 1, 0)):
    """A pipe along the points C; R a number or one a point; shape(row, angle) scales it."""
    C = np.array(C, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; N = np.cross(T, up); N /= np.linalg.norm(N, axis=1)[:, None]+1e-9; B = np.cross(T, N); a = np.linspace(0, TAU, seg, endpoint=False); r = np.broadcast_to(np.asarray(R, float).reshape(-1, 1), (len(C), 1)); k = r*(1 if shape is None else shape(np.linspace(0, 1, len(C))[:, None], a[None]))
    return surf(part, C[:, None]+(k*np.cos(a))[..., None]*N[:, None]+(k*np.sin(a))[..., None]*B[:, None], m)
def curve(P, n=40):
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; from scipy.interpolate import CubicSpline; return CubicSpline(d, P)(np.linspace(0, d[-1], n))
def move(part, at=(0, 0, 0), rot=(0, 0, 0), s=1., about=(0, 0, 0)):
    M = Matrix.Translation(at)@Matrix.Translation(about)@Matrix.Rotation(math.radians(rot[2]), 4, 'Z')@Matrix.Rotation(math.radians(rot[1]), 4, 'Y')@Matrix.Rotation(math.radians(rot[0]), 4, 'X')@Matrix.Scale(s, 4)@Matrix.Translation(-Vector(about))
    for n in ([part] if isinstance(part, str) else part):
        for o in PARTS[n]['obs']: bpy.context.view_layer.update(); o.data.transform(M@o.matrix_world); o.matrix_world = Matrix()
# ---- What things are made of ---------------------------------------------------------------------------------------
CHROME = lambda: skin('#C9CDD6', 'chrome', .25); BRASS = lambda c='#D9A441': skin(c, 'brass', .3); BLACK = lambda: skin('#1B1A20', 'gloss', .35)
def grain(a, b, w=512, h=256, rings=9, seed=0):
    U, V = uv(w, h); q = V*rings+1.1*fbm(U*1.6+seed, V*3, 2+seed)+.18*fbm(U*3, V*40, 5+seed); k = .5+.5*np.sin(q*TAU); c = lay(flat(a, w, h), b, np.clip(.25+.6*k**1.6+.5*fbm(U*4, V*90, 8+seed), 0, 1)); return lay(c, '#3B2012', np.clip(fbm(U*5+3, V*140, 20+seed)-.28, 0, 1)*1.6), .5*k+fbm(U*4, V*90, 8+seed)
# ---- Things ---------------------------------------------------------------------------------------------------------
def apple(at, r=.17, part='apple'):
    U, V = uv(512, 256); t = 1-V; c = flat('#C3182B', 512, 256); streak = np.clip(.5+1.5*fbm(U*46, t*2.2, 3), 0, 1); c = lay(c, '#E9B64A', np.clip(1.25*ss(.50, .05, t)*streak+.20*streak*ss(.8, .3, t)-.04, 0, 1)); c = lay(c, '#6E0B1C', np.clip(.6*fbm(U*8, t*4, 9)+.25*ss(.5, 1., t), 0, .7)); c = lay(c, '#F6E3B0', (vnoise(U*150, t*70, 4) > .445)*.55); c = lay(c, '#9BA84A', ss(.085, .03, t)*.9)
    a = np.linspace(0, math.pi, 46); R = r*(np.sin(a)*(1+.10*np.cos(a))+.0); z = r*(.93*np.cos(a)-.42*np.exp(-(a/.30)**2)+.20*np.exp(-((math.pi-a)/.28)**2)); prof = np.c_[R, z][::-1]
    turned(part, prof, skin(c, 'gloss', .3, sss=.15), 56, wob=lambda v, u: 1+.030*np.cos(5*u)*(1-v)**1.5+.012*np.cos(2*u+1)); along(part, curve([(0, 0, r*.46), (r*.03, 0, r*.80), (r*.16, 0, r*1.16)], 12), np.linspace(r*.045, r*.075, 12), skin('#5B3A22', 'matte', .8), 10)
    s, w = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 9), indexing='ij'); wid = r*.26*np.sin(np.pi*s**.8)**.9; U, V = uv(128, 128); leaf = lay(lay(flat('#4E9A3B', 128, 128), '#2F6B2B', np.clip(.5+fbm(U*4, V*6, 2), 0, 1)), '#B9D97E', np.maximum(np.exp(-((U-.5)/.02)**2), .5*(np.abs(((V+np.abs(U-.5)*.7)*9) % 1-.5) < .06))); surf(part, np.stack([r*.10+s*r*.95, w*wid, r*.98+r*.42*np.sin(s*2.2)-np.abs(w)*wid*-.35], -1), skin(leaf, 'satin', .5), round_=False, face=(0, 0, 1)); move(part, at)
def hat(at, r=.30, turn=0, part='hat'):
    felt = lambda: skin(lay(flat('#1E1C26', 256, 256), '#3A3746', np.clip(.35+1.2*fbm(uv(256, 256)[0]*30, uv(256, 256)[1]*30, 3), 0, 1)), 'velvet', .8, fbm(uv(256, 256)[0]*60, uv(256, 256)[1]*60, 5), .004)
    h = r*1.30; turned(part, [(r*1.62, r*.10), (r*1.66, r*.13), (r*1.60, r*.135), (r*1.3, r*.05), (r*1.04, r*.03), (r*.98, r*.10), (r*.94, h*.5), (r*.99, h*.96), (r*.96, h), (r*.5, h*1.012), (.001, h*1.012)], felt(), 64, n=60, wob=lambda v, u: 1+.03*np.cos(2*u)*ss(.35, .1, v)); turned(part, [(r*1.62, r*.095), (r*1.2, r*.02), (r*.95, 0)], felt(), 64); U, V = uv(256, 32); turned(part, [(r*1.0, r*.06), (r*.985, r*.09), (r*.965, r*.36), (r*.955, r*.38)], skin(lay(flat('#B3264C', 256, 32), '#7D1434', np.clip(.4+.5*np.sin(V*60)*.5+fbm(U*20, V*2, 3), 0, 1)), 'satin', .35), 64); move(part, at, (0, 0, turn))
def microphone(at, s=1.):
    """The fat chrome one every singer in a black and white photograph is holding."""
    w, d, h = .33, .25, .50; n = 2.7; U, V = uv(256, 256); weave = ((U*64 % 1 < .5) ^ (V*64 % 1 < .5)).astype(float); core = skin(lay(flat('#16151B', 256, 256), '#4A4852', weave*.8), 'matte', .7, weave, .004); sp = lambda q, e: np.sign(q)*np.abs(q)**e
    a = np.linspace(-math.pi/2, math.pi/2, 34)[:, None]; b = np.linspace(0, TAU, 48, endpoint=False)[None]; e = 2/n; P = lambda k: np.stack([w*k*sp(np.cos(a), e)*sp(np.cos(b), e), d*k*sp(np.cos(a), e)*sp(np.sin(b), e), h*k*sp(np.sin(a), e)*np.ones_like(b)], -1); surf('head', P(.90), core)
    ch = CHROME()
    for x in np.linspace(-.245, .245, 8):
        q = (1-np.abs(x/w)**n)**(1/n); t = np.linspace(-.38*math.pi, 1.38*math.pi, 54); C = np.c_[np.full(54, x), -d*q*sp(np.cos(t), e), h*q**.55*sp(np.sin(t), e)]; along('head', C, .0165, ch, 8, up=(1, 0, 0))
    def band(z0, z1, k, m, t=.022):
        aa = np.linspace(0, TAU, 72, endpoint=False); X, Y = w*sp(np.cos(aa), e), d*sp(np.sin(aa), e); rows = [(k, z0), (k+t, z0+.006), (k+t, z1-.006), (k, z1)]; zz = lambda z: (1-np.abs(z/h)**n)**(1/n); surf('head', np.stack([np.stack([X*zz(z)*q, Y*zz(z)*q, np.full(72, z)], -1) for q, z in rows]), m)
    band(-.075, .075, 1.0, ch, .045); band(-.055, .055, 1.047, skin('#23222A', 'gloss', .3), .006); band(-.40, -.30, 1.0, ch, .05); band(.235, .262, 1.0, ch, .05)
    o = puff('head', [star4(.062, .42)], .016, .02, None, vox=.0045, at=(0, -d-.022, 0)); o.data.materials.clear(); o.data.materials.append(BRASS('#F0BE3C')); o.modifiers.new('d', 'DECIMATE').ratio = .25
    turned('head', [(.001, -.60), (.07, -.60), (.085, -.575), (.10, -.52), (.17, -.485), (.22, -.44), (.20, -.40)], ch, 40, n=26); move('head', (0, 0, 1.76)); pv = (0, 0, 1.13)
    turned('stand', [(.001, 1.10), (.046, 1.10), (.05, 1.115), (.05, 1.15), (.03, 1.165), (.001, 1.17)], ch, 32); turned('stand', [(.021, .05), (.021, 1.10)], ch, 24); turned('stand', [(.030, .56), (.036, .565), (.036, .66), (.030, .665)], skin('#23222A', 'gloss', .4), 28, wob=lambda v, u: 1+.03*np.cos(16*u)); turned('stand', [(.001, 0), (.40, 0), (.415, .012), (.41, .035), (.33, .062), (.12, .085), (.06, .11), (.045, .15), (.024, .16)], skin(lay(flat('#26252D', 128, 128), '#46444F', np.clip(.3+fbm(uv(128, 128)[0]*30, uv(128, 128)[1]*30, 1), 0, 1)), 'gloss', .4), 72, n=40); turned('stand', [(.414, .008), (.424, .012), (.424, .026), (.414, .032)], ch, 72)
    along('stand', curve([(.0, .22, 1.27), (.05, .34, 1.12), (.12, .35, .75), (.14, .31, .36), (.09, .22, .12), (.03, .14, .05)], 70), .016, BLACK(), 8); move(['head', 'stand'], at, (0, 0, 0), s); return dict(head=[p*s+q for p, q in zip(pv, at)])
def bulb(at, s=1.):
    """An old carbon-filament lamp in a turned foot."""
    wd, wr = grain('#8A5230', '#5B3019', 512, 128, 5, 3); turned('lampfoot', [(.001, 0), (.27, 0), (.285, .02), (.28, .05), (.22, .075), (.20, .10), (.215, .125), (.19, .15), (.15, .165)], skin(wd, 'satin', .45, wr, .006), 64, n=44); br = BRASS(); turned('lampfoot', [(.150, .16), (.156, .17), (.150, .185), (.118, .20), (.118, .235)], br, 48)
    t = np.linspace(0, 1, 60); turned('lampfoot', np.c_[.112+.008*np.cos(t*TAU*4.5), .23+t*.17], br, 48); turned('glassbulb', [(.112, .39), (.118, .43), (.14, .50), (.20, .62), (.262, .76), (.285, .88), (.275, .99), (.225, 1.10), (.14, 1.175), (.06, 1.20), (.001, 1.203)], skin('#FFF4DC', 'glass', .05), 56, n=44); turned('lampfoot', [(.07, .39), (.06, .44), (.028, .54), (.022, .62), (.001, .63)], skin('#CFE0E0', 'candy', .1), 24)
    wire = skin('#8D7B62', 'chrome', .4); [along('lampfoot', curve([(sg*.018, 0, .60), (sg*.05, 0, .72), (sg*.09, 0, .80)], 10), .0045, wire, 6) for sg in (-1, 1)]; q = np.linspace(0, 1, 170); k = np.sin(q*math.pi)**.5; along('glow', np.c_[-.09*np.cos(q*math.pi)+.020*np.cos(q*TAU*7)*k, .020*np.sin(q*TAU*7)*k, .80+.17*np.sin(q*math.pi)], .0055, skin('#FFB547', 'glow', .5, emit=1.4), 6); move(['lampfoot', 'glassbulb', 'glow'], at, s=s); return dict(glow=(at[0], at[1], at[2]+.92*s))
def heartglass(at, s=1.):
    """A heart of red glass, as heavy as a paperweight."""
    r = .40; o = puff('heart', [heartpoly(r)], .20, .30, None, vox=.0105, at=(0, 0, .62)); o.data.materials.clear(); o.data.materials.append(skin('#D3142F', 'candy', .08, sss=.35)); o.modifiers.new('s', 'SMOOTH').iterations = 14; o.modifiers.new('d', 'DECIMATE').ratio = .16; br = BRASS()
    turned('heartfoot', [(.001, 0), (.21, 0), (.22, .012), (.215, .03), (.12, .045), (.035, .07), (.026, .11), (.030, .15), (.07, .185), (.085, .20), (.06, .205), (.001, .19)], br, 56, n=40); move(['heart', 'heartfoot'], at, s=s); move(['heart'], rot=(0, 0, 0)); return dict(heart=(at[0], at[1], at[2]+.62*s))
def lin(im): a = np.asarray(im.convert('RGB'), float)/255; return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)[::-1]
def compassdial(n=1024):
    im = Image.new('RGB', (n, n), '#F6EBD3'); d = ImageDraw.Draw(im); c = n/2; q = lambda a, r: (c+math.sin(a)*r*c, c-math.cos(a)*r*c)
    for r, w in ((.93, 6), (.90, 3), (.66, 3)): d.ellipse([c-r*c, c-r*c, c+r*c, c+r*c], outline='#3A2A20', width=w)
    for i in range(72): a = i*TAU/72; d.line([q(a, .90), q(a, .82 if i % 6 == 0 else .855)], fill='#3A2A20', width=7 if i % 6 == 0 else 3)
    for i in range(8):
        a = i*TAU/8; R = .60 if i % 2 == 0 else .40
        for sg, f in ((-1, '#C2542E' if i % 2 == 0 else '#8D6B45'), (1, '#6E2A1B' if i % 2 == 0 else '#5C4630')): d.polygon([(c, c), q(a, R), q(a+sg*TAU/16, .15)], fill=f)
    for i in range(4): a = i*TAU/4; d.ellipse([q(a, .745)[0]-17, q(a, .745)[1]-17, q(a, .745)[0]+17, q(a, .745)[1]+17], fill='#C2542E' if i == 0 else '#3A2A20')      # no letters: "no text in the illustrations" (2026-12-27)
    U, V = uv(n, n); a = lin(im); return lay(a, '#C89A5C', np.clip(.10+.5*fbm(U*5, V*5, 3)+.6*np.clip(np.hypot(U-.5, V-.5)*2-.72, 0, 1), 0, .6))
def disc(part, r, m, z, seg=64, rings=6): a = np.linspace(0, TAU, seg, endpoint=False); k = np.linspace(0.002, 1, rings)[:, None]; P = np.stack([k*r*np.cos(a), k*r*np.sin(a), np.full((rings, seg), z)], -1); P2 = np.concatenate([P, P[:, :1]], 1); return surf(part, P2, m, UV=np.stack([P2[..., 0]/r*.5+.5, P2[..., 1]/r*.5+.5], -1), round_=False, face=(0, 0, 1))
def compass_(at, s=1.):
    br = BRASS(); r = .40; turned('case', [(.001, 0), (r*.9, 0), (r, .02), (r*1.01, .05), (r*1.01, .10), (r*1.03, .115), (r*1.03, .135), (r*.96, .145), (r*.93, .135), (r*.92, .10), (r*.92, .075)], br, 96, n=56); disc('case', r*.925, skin(compassdial(), 'matte', .7), .078); turned('case', [(.001, .118), (.016, .118), (.02, .10), (.02, .078)], br, 20)
    for sg, c in ((1, '#C7251F'), (-1, '#30343E')): V = np.array([[(-.034, 0, .098), (0, 0, .110), (.034, 0, .098)], [(-.012, sg*.27, .098), (0, sg*.29, .102), (.012, sg*.27, .098)]]); surf('needle', V, skin(c, 'gloss', .3), round_=False, face=(0, 0, 1))
    a = np.linspace(0, 1, 9); turned('glassdial', np.c_[r*.93*np.cos(a*math.pi/2), .128+.035*np.sin(a*math.pi/2)], skin('#F4FBFF', 'glass', .03), 64); q = np.linspace(0, TAU, 40); along('case', np.c_[.085*np.cos(q), r*1.03+.10+.085*np.sin(q), .07+0*q], .014, br, 10, up=(0, 0, 1)); turned('case', [(.03, 0), (.034, .01), (.034, .06), (.02, .07)], br, 20); PARTS['case']['obs'][-1].data.transform(Matrix.Translation((0, r*1.0, .07))@Matrix.Rotation(-math.pi/2, 4, 'X'))
    names = ['case', 'needle', 'glassdial']; move(names, rot=(64, 0, 0)); move(names, (0, 0, .395)); wd, wr = grain('#8A5230', '#5B3019', 256, 128, 4, 7); o = box((0, .02, .045), (.62, .34, .09), None, 0, .015); PARTS['box']['obs'].remove(o); PARTS['case']['obs'].append(o); o.data.materials.clear(); o.data.materials.append(skin('#6E3C20', 'satin', .45)); o = box((0, .19, .22), (.40, .05, .34), None, 0, .015, tilt=(-26, 0)); PARTS['box']['obs'].remove(o); PARTS['case']['obs'].append(o); o.data.materials.clear(); o.data.materials.append(skin('#6E3C20', 'satin', .45))
    move(names, at, s=s); M = Matrix.Rotation(math.radians(64), 3, 'X'); c = M@Vector((0, 0, .10)); ax = M@Vector((0, 0, 1)); return dict(needle=([at[0]+c[0]*s, at[1]+c[1]*s, at[2]+(c[2]+.395)*s], list(ax)))
# ---- Linda's chair -----------------------------------------------------------------------------------------------------
def bar(part, a, b, w, t, tone=0, up=(0, 0, 1)):
    """A planed wooden bar from a to b, w wide and t thick, its edges just broken; the grain runs along it."""
    A, B = np.array(a, float), np.array(b, float); d = (B-A)/np.linalg.norm(B-A); e = np.array([0, .012, .03, .5, .97, .988, 1]); C = A+(B-A)*e[:, None]; q = np.array([.86, .97, 1, 1, 1, .97, .86]); n = np.cross(d, up); n = np.cross(d, (0, 1, 0)) if np.linalg.norm(n) < .1 else n; n /= np.linalg.norm(n); m = np.cross(n, d)
    v = np.linspace(0, TAU, 28, endpoint=False); k = (np.abs(np.cos(v))**7+np.abs(np.sin(v))**7)**(-1/7); P = C[:, None]+(q[:, None]*k*np.cos(v))[..., None]*n*w/2+(q[:, None]*k*np.sin(v))[..., None]*m*t/2; cap = lambda c: np.repeat(c[None, None], 28, 1); P = np.concatenate([cap(C[0]), P, cap(C[-1])]); U, V = np.meshgrid(np.linspace(0, .5, 29), np.r_[0, e, 1]*np.linalg.norm(B-A)*1.1+tone*.37)
    return surf(part, P, _beech(), np.stack([V % 1.0001 if V.max() <= 1 else V/V.max(), U], -1))
_b = {}
def _beech():
    if 'm' not in _b or _b['m'].name not in D.materials: c, r = grain('#E0AE74', '#B97F49', 1024, 256, 5, 3); _b['m'] = skin(c, 'satin', .42, r, .004)
    return _b['m']
def canvas(w=1024, h=512, ink='#2358C9'):
    """Heavy cotton: a weave you can see close to, and a hem sewn twice."""
    U, V = uv(w, h); weave = .5+.25*np.sin(U*w*.42)*1+.25*np.sin(V*h*.42); c = lay(flat(ink, w, h), '#16397F', np.clip(.16+.5*fbm(U*3, V*3, 4)+.24*(weave-.5), 0, 1)); hem = np.minimum(V, 1-V); st = (np.abs(hem-.075) < .006) & ((U*70 % 1) < .62); c = lay(c, '#12306C', np.exp(-((hem-.095)/.012)**2)*.5); c = lay(c, '#F4F0E4', st*.9); rel = .5*weave+.4*np.exp(-((hem-.085)/.02)**2)
    return c, rel
def directorschair():
    """The folding kind: crossed legs, flat arms, a canvas seat that has been sat in. No name on the back: there are no words in the pictures."""
    X, Y = .50, .27; z0, zs, za, zt = .06, .86, 1.17, 1.76
    for y in (-Y, Y):
        for k, (a, b) in enumerate((((-X, y-.022, z0+.03), (X, y-.022, zs)), ((X, y+.022, z0+.03), (-X, y+.022, zs)))): bar('legs', a, b, .040, .062, k, (0, 1, 0))
        turned('legs', [(.001, -.032), (.020, -.032), (.020, .032), (.001, .032)], BRASS(), 20, n=None); move_last('legs', (0, y, (z0+.03+zs)/2), (90, 0, 0))
    for x in (-X, X):
        bar('legs', (x, -Y-.11, z0), (x, Y+.11, z0), .050, .062, 2); bar('legs', (x, -Y-.06, zs), (x, Y+.06, zs), .046, .060, 3); bar('legs', (x, -Y, zs), (x, -Y, za), .040, .052, 4, (0, 1, 0)); bar('legs', (x, Y, zs), (x, Y+.07, zt), .040, .052, 5, (0, 1, 0)); bar('legs', (x, -Y-.13, za), (x, Y+.10, za), .098, .034, 6)
    c, r = canvas(); u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 40)); sag = lambda u, v: -.075*(1-u**2)*(1-.35*v**2)+.006*np.sin(u*9+v*3)*(1-u**2); top = np.stack([u*(X+.028), v*(Y+.035), zs+.034+sag(u, v)], -1)
    surf('seat', top, skin(c, 'matte', .85, r, .002), np.stack([(v+1)/2, (u+1)/2], -1)[..., ::1], round_=False, face=(0, 0, 1)); low = top-np.array([0, 0, .016]); surf('seat', low, skin(c*.8, 'matte', .85), np.stack([(v+1)/2, (u+1)/2], -1), round_=False, face=(0, 0, -1)); rim = np.concatenate([top[0], top[1:, -1], top[-1, ::-1][1:], top[::-1, 0][1:]]); rl = rim-np.array([0, 0, .016]); surf('seat', np.stack([rim, rl]), skin('#1D489F', 'matte', .85), None, round_=False, face=None)
    # the back goes round both uprights: a flat sleeve, bowed a little, the name on its front
    n = 96; s = np.linspace(0, TAU, n, endpoint=False); cx = np.sign(np.cos(s))*np.abs(np.cos(s))**.42; cy = np.sign(np.sin(s))*np.abs(np.sin(s))**.55; hs = np.linspace(0, 1, 30); z = 1.30+hs*.44; lean = Y+.07*(z-zs)/(zt-zs); bow = .055*(1-cx[None]**2)*(.8+.4*np.sin(hs*math.pi))[:, None]; P = np.stack([np.repeat((cx*(X+.040))[None], 30, 0), lean[:, None]+cy[None]*.030+bow+.004*np.sin(cx[None]*7+hs[:, None]*5), np.repeat(z[:, None], n, 1)+.006*np.sin(cx[None]*3)], -1)
    cb, rb = canvas(); front = np.stack([np.repeat(((np.r_[cx, cx[:1]]+1)/2)[None], 30, 0), np.repeat(hs[:, None], n+1, 1)], -1); back = np.r_[cy, cy[:1]] > .02; front[:, back, 0] = .02; surf('back', P, skin(cb, 'matte', .85, rb, .002), front)
    return dict(seat=(0, 0, zs), back=(0, lean.mean(), 1.52))
def move_last(part, at, rot):
    o = PARTS[part]['obs'][-1]; o.data.transform(Matrix.Translation(at)@Matrix.Rotation(math.radians(rot[0]), 4, 'X'))
