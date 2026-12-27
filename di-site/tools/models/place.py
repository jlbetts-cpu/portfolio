# The places: hills, a meadow of real blades, flowers, trees and what stands in them, modelled and lit here, painted after (tools/paint/hand.py).
# python3 place.py <layer> <hour> <out.png> [wide] [high]
import sys, os, math, time, numpy as np
import kit
from kit import *
from things import paintby, L, ss, mixc, star4
THINGS = os.environ.get('THINGS', '/home/user/strata/Strata/Resources/Things/')      # his own models from Some Wins, read only
# meadow inks from deep shade to sun, the far hills', the air; and the light: sun colour, strength, where it stands, the sky's own colour and strength
HOURS = dict(
 morning=dict(near=('#1F5B49', '#3E8F55', '#8FBF5A', '#EAE48C'), far=('#5F9B93', '#86B79A', '#B9D49C', '#EBE7B4'), haze='#E9CFE0', sun=('#FFE2C0', 3.1, (-6, -5, 6.5)), sky=('#C9CCFF', .95)),
 noon=dict(near=('#1D5F3C', '#36923F', '#84C247', '#DDEB74'), far=('#4E9F7E', '#75BB77', '#A9D67D', '#DAEC98'), haze='#BFE0F2', sun=('#FFF4DC', 3.6, (-5, -5, 9)), sky=('#BFDFFF', 1.0)),
 golden=dict(near=('#3F6148', '#7F9345', '#CDB347', '#FFE487'), far=('#7F7480', '#AE9070', '#E0B46C', '#FFDD94'), haze='#FBB38E', sun=('#FFC88A', 3.9, (-7, -4.5, 3.8)), sky=('#E3C2EA', .95)),
 dusk=dict(near=('#1C2C5A', '#38507A', '#75709A', '#E39EA0'), far=('#4A4284', '#74589A', '#AE749E', '#F0A29C'), haze='#D0719B', sun=('#FF9F92', 1.9, (-7, -3, 3.0)), sky=('#9A8AEA', .78)))
TAU = 2*math.pi; H = HOURS['morning']; rng = np.random.default_rng(5)
def vnoise(x, y, seed=0):
    """Smooth value noise, about -.5 to .5."""
    f = lambda i, j: (np.sin(i*127.1+j*311.7+seed*74.7)*43758.5453) % 1; i, j = np.floor(x), np.floor(y); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); return (f(i, j)*(1-u)+f(i+1, j)*u)*(1-v)+(f(i, j+1)*(1-u)+f(i+1, j+1)*u)*v-.5
ink = lambda t, k: np.stack([np.interp(t, [0, .36, .7, 1.], [srgb(h)[i] for h in H[k]]) for i in range(3)], -1)
def tinted(rough=.7, coat=0., sss=.0, name='meadow'):
    if name in D.materials: return D.materials[name]
    m = mat('#ffffff', rough, coat, sss, name=name); t = m.node_tree; q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'tint'; b = t.nodes['Principled BSDF']; t.links.new(q.outputs['Color'], b.inputs['Base Color']); return m
def mesh(name, V, F, C, m=None, smooth=True):
    me = D.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); k = F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k)); me.polygons.foreach_set('loop_total', np.full(len(F), k)); me.update(calc_edges=True)
    a = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.materials.append(m or tinted()); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    return o
def sheet(name, x0, x1, y0, y1, nx, ny, h, col, m=None):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = h(X, Y); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = (np.arange(ny-1)[:, None]*nx+np.arange(nx-1)).ravel(); return mesh(name, V, np.c_[i, i+1, i+nx+1, i+nx], col(X.ravel(), Y.ravel()), m)
def blades(name, x, y, h, tall, wide, k='near', tone=0., lean=(.25, .1), haze=0.):
    """One blade a point: a bent strip, dark at the root and lit at the tip."""
    n = len(x); z = h(x, y); a = rng.uniform(-.9, .9, n); dx, dy = np.cos(a), np.sin(a); T = tall*rng.uniform(.55, 1.35, n)*(1+.5*vnoise(x*.9, y*.9, 3)); W = wide*rng.uniform(.6, 1.3, n); wind = vnoise(x*.35, y*.35, 9)*1.6; bx = (lean[0]+wind+rng.normal(size=n)*.35)*T; by = (lean[1]+rng.normal(size=n)*.25)*T
    V = []; C = []; sun = np.clip(.5+vnoise(x*.28, y*.28, 21)*1.3, 0, 1); tn = rng.normal(size=n)*.10
    for u, w in ((0, 1.), (.38, .9), (.72, .6)):
        cx, cy, cz = x+bx*u**1.9, y+by*u**1.9, z+T*u*(1-.10*u); c = np.clip(.10+.62*u+.26*(sun-.5)+tn+tone, 0, 1)
        for s in (-1, 1): V.append(np.c_[cx+s*dx*W*w/2, cy+s*dy*W*w/2, cz]); C.append(ink(c, k))
    V.append(np.c_[x+bx, y+by, z+T*.9]); C.append(ink(np.clip(.80+.30*(sun-.5)+tn+tone, 0, 1), k)); V = np.stack(V, 1).reshape(-1, 3); C = np.stack(C, 1).reshape(-1, 3)
    if haze: C = C*(1-haze)+L(H['haze'])*haze
    b = np.arange(n)[:, None]*7; F = np.concatenate([b+np.array(q) for q in ((0, 1, 3, 2), (2, 3, 5, 4))]); F3 = b+np.array((4, 5, 6)); o = mesh(name, V, np.concatenate([F, np.c_[F3, F3[:, 2]]]) if False else F, C, tinted(.75)); mesh(name+'t', V, F3, C, tinted(.75)); return o
PETAL = ('#FFF8EE', '#FFD34F', '#F58BC4', '#9A86FF', '#FF8A55', '#E45BDD')
def flowers(name, x, y, h, tall, size, pick=None, haze=0.):
    n = len(x); z = h(x, y)+tall*rng.uniform(.6, 1.15, n); r = size*rng.uniform(.7, 1.25, n); kind = pick if pick is not None else rng.choice(len(PETAL), n, p=[.34, .20, .17, .15, .07, .07]); P = np.array([srgb(c) for c in PETAL]); V = []; C = []; F = []; F2 = []; base = 0
    tilt = rng.uniform(-.5, .5, (n, 2)); np_ = 6
    ax = np.c_[np.ones(n), 0*x, tilt[:, 0]*.5]; ax /= np.linalg.norm(ax, axis=1)[:, None]; nm = np.c_[tilt[:, 0]*.5, -np.full(n, .72), .70+tilt[:, 1]*.4]; nm -= (nm*ax).sum(1)[:, None]*ax; nm /= np.linalg.norm(nm, axis=1)[:, None]; ay = np.cross(nm, ax); c0 = np.c_[x, y, z]; ph = rng.uniform(0, 1, n)
    for p in range(np_):
        a = (p+ph)*2*math.pi/np_; d = ax*np.cos(a)[:, None]+ay*np.sin(a)[:, None]; e = np.cross(nm, d); R = r[:, None]
        Q = [c0+d*R*.12, c0+d*R*.62+e*R*.34+nm*R*.10, c0+d*R*1.0+nm*R*.02, c0+d*R*.62-e*R*.34+nm*R*.10]; col = P[kind]*(1+rng.normal(size=(n, 1))*.06)
        for q, s in zip(Q, (.72, 1., 1., 1.)): V.append(q); C.append(np.clip(col*s, 0, 1))
        F.append(np.arange(n)[:, None]+np.array([base, base+n, base+2*n, base+3*n])); base += 4*n
    for i in range(8): a = i*math.pi/4; V.append(c0+(ax*math.cos(a)+ay*math.sin(a))*r[:, None]*.27+nm*r[:, None]*.12); C.append(np.where((kind == 1)[:, None], srgb('#E8862A'), srgb('#FFC83A')))
    F.append(np.arange(n)[:, None]+base+n*np.array([0, 1, 2, 3])); F.append(np.arange(n)[:, None]+base+n*np.array([0, 3, 4, 7])); F.append(np.arange(n)[:, None]+base+n*np.array([4, 5, 6, 7])); V = np.concatenate(V); C = np.concatenate(C)
    if haze: C = C*(1-haze)+L(H['haze'])*haze
    mesh(name, V, np.concatenate(F), C, tinted(.6), smooth=False); blades(name+'s', x, y, lambda a, b: h(a, b), 0*x+tall*.95, .012+size*.05, lean=(0, 0))
def tree(x, y, z, high, *a, **k_):
    before = set(D.objects); _tree(x, y, z, high, *a, **k_)
    for o in D.objects:
        if o not in before: o['stands'] = (float(z), float(high))
def _tree(x, y, z, high, k='near', haze=0., tone=0., seed=0, blossom=False):
    """A real crown: a trunk that forks into limbs, a branch out to every spray, and leaves on the sprays, so sky shows
    between them and the light falls through. Not a ball with leaves stuck on it (Jayden: "less clay like")."""
    r = np.random.default_rng(seed+100); tr = mat('#5E4236' if not haze else '#8A7280', .9, 0, 0, name=f'bark{haze}'); th = high*.30; at = np.array([x, y, z]); far = haze > 0
    lean = r.uniform(-.03, .03); T = lambda q: at+np.array(q)*high; tube('t', [T((0, 0, -.05)), T((lean*.4, 0, .12)), T((lean, 0, .30))], [high*.040, high*.026, high*.022], tr, res=5, caps=False)
    n = 120 if far else 330; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; rad = r.random(n)**.36; ph = r.uniform(0, 6.28, 6); lump = 1+.16*np.sin(3*np.arctan2(d[:, 1], d[:, 0])+ph[0]+4*d[:, 2])+.13*np.sin(5*d[:, 0]+ph[1])*np.cos(4*d[:, 2]+ph[2])
    C = d*rad[:, None]*lump[:, None]*[.33, .29, .30]; C[:, 2] = np.where(C[:, 2] < 0, C[:, 2]*.80, C[:, 2]*1.10)+.64; C[:, 0] += lean; K = 6; limbs = [np.array([lean+math.cos(i*2.4+seed)*.15, math.sin(i*2.4+seed)*.13, .52+.045*i]) for i in range(K)]
    for q in limbs: m_ = (np.array([lean, 0, .28])+q)/2+[0, 0, -.03]; tube('t', [T((lean, 0, .27)), T(m_), T(q)], [high*.017, high*.011, high*.006], tr, res=3, caps=False)
    if not far:
        for c in C[::2]: q = min(limbs, key=lambda p: np.linalg.norm(p-c)); tube('t', [T(q-(0, 0, .04)), T((q+c)/2+[0, 0, .012]), T(c)], [high*.0042, high*.0028, high*.0012], tr, res=1, caps=False)
    per = 46 if far else (190 if blossom else 125); tuft = high*r.uniform(.034, .062, n)*(1.25 if far else 1); o = np.repeat(np.arange(n), per); e = r.normal(size=(n*per, 3))*.62; e[:, 2] *= .62; e[:, 2] -= .30*np.hypot(e[:, 0], e[:, 1])**1.5; V = T(C[o])+e*tuft[o][:, None]; m = len(V)
    Nn = r.normal(size=(m, 3))*.8+[0, 0, .9]; Nn /= np.linalg.norm(Nn, axis=1)[:, None]; ax = np.cross(Nn, r.normal(size=(m, 3))); ax /= np.linalg.norm(ax, axis=1)[:, None]; bx = np.cross(Nn, ax); L_ = high*(.024 if far else .0092 if blossom else .0135)*r.uniform(.6, 1.3, (m, 1)); wd = .46 if not blossom else .9
    Q = np.stack([V-ax*L_, V+bx*L_*wd-Nn*L_*.12, V+ax*L_, V-bx*L_*wd-Nn*L_*.12], 1).reshape(-1, 3); out = np.clip(rad[o]*1.05, 0, 1); t = np.clip(.16+.44*out**2+.26*e[:, 2]+.16*d[o][:, 2]-.10*d[o][:, 0]+r.normal(size=m)*.10+r.normal(size=n)[o]*.05+tone, 0, 1)
    if blossom: c = np.stack([np.interp(t, [0, .30, .62, 1], [srgb(q)[i] for q in ('#A8487E', '#E58ABB', '#F9BCD8', '#FFF1F6')]) for i in range(3)], -1)
    else: c = ink(t, k); w = (r.random(m) < .10)[:, None]*.5; c = c*(1-w)+c*[1.5, 1.12, .7]*w
    if haze: c = c*(1-haze)+L(H['haze'])*haze
    mesh('crown', Q, np.arange(m*4).reshape(-1, 4), np.repeat(np.clip(c, 0, 1), 4, 0), tinted(.55, sss=.0, name='leaf'), smooth=False)
def his(name, at, tall=None, turn=0., scale=1., glow=.16):
    """One of his own models, its baked light kept, standing here."""
    import pillow_heif; from PIL import Image; pillow_heif.register_heif_opener(); tmp = os.environ.get('TMPDIR', '/tmp')+f'/his-{name}.png'
    if not os.path.exists(tmp): Image.open(THINGS+f'Thing-{name}.heic').convert('RGB').save(tmp)
    before = set(D.objects); bpy.ops.wm.usd_import(filepath=THINGS+f'Thing-{name}.usdc'); new = [o for o in D.objects if o not in before]; m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; im = t.nodes.new('ShaderNodeTexImage'); im.image = D.images.load(tmp); t.links.new(im.outputs[0], b.inputs['Base Color']); t.links.new(im.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; b.inputs['Roughness'].default_value = .6
    e = D.objects.new(name, None); bpy.context.scene.collection.objects.link(e); ms = [o for o in new if o.type == 'MESH']
    for o in ms: o.data.materials.clear(); o.data.materials.append(m)
    bpy.context.view_layer.update(); P = np.array([o.matrix_world@Vector(c) for o in ms for c in o.bound_box]); s = scale if tall is None else tall/np.ptp(P[:, 2]); c = (P.max(0)+P.min(0))/2
    for o in new:
        if o.parent is None: o.parent = e
    M = Matrix.Translation(at)@Matrix.Rotation(math.radians(turn), 4, 'Z')@Matrix.Scale(s, 4)@Matrix.Translation((-c[0], -c[1], -P[:, 2].min())); e.matrix_world = M; return e
def box(at, size, m, turn=0., soft=.02, tilt=(0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))) for v in bm.verts]; bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(soft, min(size)*.4), segments=3, profile=.6, affect='EDGES'); me = D.meshes.new('box'); bm.to_mesh(me); bm.free(); o = D.objects.new('box', me); o.location = at; o.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(turn)); add(o, 'box', m); return o
def wood(o, a='#C98B55', b='#9A5F36', run=0, seed=0):
    """Sawn timber: rings drawn out along the grain, darker pores in them, each board its own cut, and the grain felt as well as seen."""
    m = D.materials.new('wood'); m.use_nodes = True; t = m.node_tree; N, K = t.nodes, t.links; p = N['Principled BSDF']; co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); sc = [7., 7., 7.]; sc[run] = .55; mp.inputs['Scale'].default_value = sc; mp.inputs['Location'].default_value = (seed*3.71 % 9, seed*1.93 % 7, seed*5.17 % 11); K.new(co.outputs['Object'], mp.inputs[0])
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6; n1.inputs['Detail'].default_value = 5; n1.inputs['Distortion'].default_value = 1.2; K.new(mp.outputs[0], n1.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 11; n2.inputs['Detail'].default_value = 3; K.new(mp.outputs[0], n2.inputs['Vector'])
    w = N.new('ShaderNodeMath'); w.operation = 'PINGPONG'; w.inputs[1].default_value = .085; K.new(n1.outputs[0], w.inputs[0]); g = N.new('ShaderNodeMapRange'); g.inputs[2].default_value = .085; K.new(w.outputs[0], g.inputs[0]); mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .62; K.new(g.outputs[0], mx.inputs[0]); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .55; K.new(n2.outputs[0], q.inputs[0]); K.new(q.outputs[0], mx.inputs[2])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; f = .90+.20*((seed*.618) % 1); dk = [c*.62 for c in srgb(b)]; e[0].position = .10; e[0].color = (*dk, 1); e[1].position = .92; e[1].color = (*[min(1, c*1.12*f) for c in srgb(a)], 1); z = e.new(.42); z.color = (*[c*f for c in srgb(b)], 1); K.new(mx.outputs[0], r.inputs[0]); K.new(r.outputs[0], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .28; bp.inputs['Distance'].default_value = .012; K.new(mx.outputs[0], bp.inputs['Height']); K.new(bp.outputs[0], p.inputs['Normal']); p.inputs['Roughness'].default_value = .62; o.data.materials.clear(); o.data.materials.append(m); return o
def drape(x0, x1, y, top, foot, side, colour=('#D22B5E', '#8E1244', '#FF6B8E'), tie=.42, folds=9, gather=.34, tied=True):
    """A real curtain: pleats that run down it, drawn in and tied back to one side."""
    nu, nv = 240, 120; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); w = x1-x0; g = np.exp(-((v-(1-tie))/.30)**2) if tied else 0*v; low = ss(1-tie, 1., v) if tied else 0*v; k = 1-(1-gather)*np.clip(g+low*.35, 0, 1)
    X = (x0+u*w*k) if side < 0 else (x1-(1-u)*w*k); amp = .075*(1+.5*g); ph = u*folds*2*math.pi; Y = y+amp*np.sin(ph+.5*np.sin(v*3+u*4))*(.55+.45*v)+.025*np.sin(ph*2.3+v*5); Z = top-(top-foot)*v; Z += .02*np.sin(ph)*v
    V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = (np.arange(nv-1)[:, None]*nu+np.arange(nu-1)).ravel(); t = .5-.5*np.sin(ph+.5*np.sin(v*3+u*4)); c = mixc(np.repeat(L(colour[0])[None], V.shape[0], 0), L(colour[1]), .75*ss(.55, .0, t.ravel())); c = mixc(c, L(colour[2]), .45*ss(.72, 1., t.ravel())); c = mixc(c, L('#F4BE3C'), ss(.945, .955, v.ravel())*(v.ravel() < .985)); m = tinted(.62, .0, 0, 'velvet'); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .5; o = mesh('drape', V, np.c_[i, i+1, i+nu+1, i+nu], c, m)
    if tied: zc = foot+(top-foot)*tie; xa = x0 if side < 0 else x1; r = w*gather*.58; cx = xa+(r if side < 0 else -r); P = [(cx+r*1.06*math.cos(a), y+.19*math.sin(a), zc-.03*math.cos(a)*side) for a in np.linspace(0, 2*math.pi, 13)]; tube('tie', P, .035, mat('#F2B735', .35, .4, name='gold'), caps=False)
    return o
def bulbs(P, sag, n, on, r=.055):
    """A string of lamps from post to post."""
    q = []; [q.extend([np.array(a)*(1-t)+np.array(b)*t-np.array([0, 0, sag*4*t*(1-t)]) for t in np.linspace(0, 1, n, endpoint=False)]) for a, b in zip(P, P[1:])]; q.append(np.array(P[-1])); tube('wire', [tuple(v) for v in q], .009, mat('#3A2A44', .6, 0, name='wire'), res=3, caps=False); m = D.materials.new('bulb'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb('#FFE9A8'), 1); b.inputs['Emission Color'].default_value = (*srgb('#FFCF6B'), 1); b.inputs['Emission Strength'].default_value = 9 if on else 1.0
    for v in q[1::1]: ball('bulb', (v[0], v[1], v[2]-r*1.1), (r*.85, r*.85, r*1.1), m, 14)
def light(hour, elev=None):
    s = bpy.context.scene
    for o in [o for o in D.objects if o.type == 'LIGHT']: D.objects.remove(o)
    c, p, at = H['sun']; l = D.lights.new('sun', 'SUN'); l.energy = p; l.color = srgb(c); l.angle = math.radians(5); o = D.objects.new('sun', l); o.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*srgb(H['sky'][0]), 1); b.inputs[1].default_value = H['sky'][1]
def shoot(out, w, h, at, to, fov, spp):
    s = bpy.context.scene; k = s.camera; k.location = at; k.rotation_euler = (Vector(to)-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); k.data.sensor_fit = 'HORIZONTAL'; k.data.angle = math.radians(fov); s.render.resolution_x, s.render.resolution_y = w, h; s.cycles.samples = spp; s.cycles.max_bounces = 4; s.render.filepath = out; bpy.ops.render.render(write_still=True)
# ---- The stage in the meadow -------------------------------------------------------------------------------------
CAM, AIM = (0, -18.5, 1.90), (0, 0, 2.45)   # far enough back that the sky has the top half: the words live there
near_h = lambda x, y: .10*vnoise(x*.35, y*.35, 1)*2-.42+.05*np.clip(y+4, 0, 9)*.4+.035*np.abs(x)**1.35*ss(2, 9, np.abs(x))*.6-.16*ss(-3, -9, y)
def meadow(n, x0, x1, y0, y1, tall, wide, keep=lambda x, y: np.ones(len(x), bool), name='m'):
    e = rng.random(n); y = y0+(y1-y0)*e**1.25; hw = (y-CAM[1])*.50+.6; x = rng.uniform(-1, 1, n)*np.minimum(hw, max(abs(x0), abs(x1))); k = keep(x, y); return x[k], y[k]
def layer_far(hour):
    # Three ridges, each bluer and softer than the one before it. Far off, grass is a colour and not blades.
    for j, (y, base, amp, sc, hz) in enumerate(((60, 5.4, 4.6, .050, .50), (42, 2.9, 3.0, .075, .32), (28, 1.0, 1.7, .10, .14))):
        top = lambda X, base=base, amp=amp, sc=sc, j=j: base+amp*vnoise(X*sc+j*3.3+1.7, 0*X, 30+j)*1.6+amp*.25*vnoise(X*sc*2.6, 0*X, 40+j); f = lambda X, Y, y=y, top=top: top(X)-(np.abs(Y-y)/9.)**1.6*3.2
        sheet('hill%d' % j, -y*1.0, y*1.0, y-26, y+7, 320, 90, f, lambda X, Y, hz=hz, j=j, y=y: ink(np.clip(.56+.62*vnoise(X*.12, Y*.22, j+3)+.30*vnoise(X*.5, Y*.9, j+13)-.012*(y-Y), 0, 1), 'far')*(1-hz)+L(H['haze'])*hz)
        if j == 2: n = 30000; x = rng.uniform(-y*.8, y*.8, n); yy = rng.uniform(y-14, y+1.0, n); blades('hg%d' % j, x, yy, f, .22, .10, 'far', .06, haze=hz)
        for i in range((10, 9, 6)[j]):
            x = rng.uniform(-.62, .62)*y; x = x if abs(x) > y*(.05 if j < 2 else .24) else math.copysign(y*.3, x); t = rng.uniform(2.4, 4.0)*(1 if j else .9); tree(x, y-1.0, float(f(np.array([x]), np.array([y-1.0]))[0])-.1, t, 'far', hz, -.10, seed=i+j*10)
def stage(hour, lit):
    rose = ('#D8315F', '#8E1244', '#FF7C98')
    for i in range(13): o = box((0, -1.55+i*.262, .30), (5.6, .25, .09), None, soft=.012); wood(o, '#D79A60', '#A5683A', 0, i)
    for i in range(20): x = -2.66+i*.28; o = box((x, -1.60, .02), (.262, .07, .50), None, soft=.012); wood(o, '#B9774A', '#7C4A2E', 2, i+20)
    for s in (-1, 1): box((s*2.72, 1.0, 1.9), (.17, .17, 3.3), None); wood(PARTS['box']['obs'][-1], '#C58650', '#8E5733', 2, s+3); ball('post', (s*2.72, 1.0, 3.62), .13, mat('#F2B735', .3, .5, name='gold'), 24)
    o = box((0, 1.0, 3.38), (5.9, .19, .24), None); wood(o, '#C58650', '#8E5733', 0, 9)
    # THE DARK THE MARK STANDS IN (2026-12-27: "maybe like a dark space so the di can actually sit on something naturally"): a
    # stage's own black cloth, in the evening's plum, hung behind the rose curtains, with one warm lamp on it, and a round plinth
    drape(-2.62, 2.62, 1.34, 3.36, .345, -1, ('#1E1140', '#070318', '#38266E'), folds=17, tied=False); H['plinth'] = (0, -.30, .345)
    lathe('plinth', [(.001, .30), (1.10, .30), (1.12, .285), (1.12, .235), (1.10, .22), (1.10, .05), (1.16, .04), (1.16, 0), (.001, 0)][::-1], None, 72, H['plinth']); o = PARTS['plinth']['obs'][-1]; paintby(o, lambda x, y, z: mixc(mixc(np.repeat(L('#4A2A78')[None], len(x), 0), L('#2A1650'), np.clip(.5+.8*vnoise(x*3, y*3+z*4, 4), 0, 1)), L('#F0B63C'), ((z > .345+.232) & (z < .345+.288) & (np.hypot(x, y+.30) > 1.08)) | (z < .345+.045)))
    drape(-2.66, -.45, .93, 3.28, .37, -1, rose); drape(.45, 2.66, .93, 3.28, .37, 1, rose)
    # the pelmet: scallops along the beam
    nu, nv = 420, 26; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); sc = np.abs(np.sin(u*7*math.pi)); X = -2.75+u*5.5; Z = 3.44-v*(.30+.24*sc); Y = .82-.05*np.sin(u*7*math.pi*6)*v-.03; i = (np.arange(nv-1)[:, None]*nu+np.arange(nu-1)).ravel(); t = np.sin(u*7*math.pi*6).ravel()*.5+.5; c = mixc(np.repeat(L(rose[0])[None], nu*nv, 0), L(rose[1]), .6*ss(.6, 0, t)); c = mixc(c, L('#F4BE3C'), ss(.86, .9, v.ravel())); mesh('pelmet', np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[i, i+1, i+nu+1, i+nu], c, tinted(.62, 0, 0, 'velvet'))
    bulbs([(-2.72, .8, 3.62), (0, .75, 3.55), (2.72, .8, 3.62)], .16, 9, lit)
    # the steps up
    for i in range(2): o = box((0, -1.80-i*.30, .02-i*.18), (1.5, .32, .52-i*.02), None); wood(o, '#D79A60', '#A5683A', 0, 40+i)
def apple(at, r):
    H_ = [(.02, -.86), (.35, -.95), (.62, -.80), (.90, -.35), (1., .10), (.92, .52), (.66, .82), (.36, .86), (.14, .72), (.02, .60)]; t = np.linspace(0, len(H_)-1, 60); q = np.array(H_); P = np.c_[np.interp(t, range(len(q)), q[:, 0]), np.interp(t, range(len(q)), q[:, 1])]; o = lathe('apple', [(a*r, b*r) for a, b in P], None, 48, at); paintby(o, lambda x, y, z: mixc(mixc(np.repeat(L('#E2303F')[None], len(x), 0), L('#FF9A4A'), .6*ss(.3, .9, (z-at[2])/r)*ss(.2, -.6, (x-at[0])/r)), L('#A3142E'), .6*ss(.1, -.9, (z-at[2])/r)))
    o.data.materials[0] = tinted(.25, .6, .05, 'applish'); tube('apple', [(at[0], at[1], at[2]+r*.62), (at[0]+r*.1, at[1], at[2]+r*1.25)], r*.06, mat('#6B4636', .8, 0, name='stalk')); Q = smoothpoly([(-.24, 0), (-.05, .12), (.28, 0), (-.05, -.12)])*r*1.6+np.array([r*.42, r*1.12]); puff('apple', [Q], r*.06, r*.15, mat('#57B84A', .5, .2), at=at)
def layer_stage(hour):
    lit = hour in ('dusk', 'golden'); sheet('ground', -20, 20, -13, 9, 260, 180, near_h, lambda X, Y: ink(np.clip(.22+.4*vnoise(X*.5, Y*.5, 2), 0, 1), 'near')); stage(hour, lit)
    clear_ = lambda x, y: ~((np.abs(x) < 2.72) & (y > -1.62) & (y < 1.7)) & ~((np.abs(x) < .76) & (y > -2.27) & (y < 0))
    x, y = meadow(150000, -16, 16, -9.5, 8, 1, 1, clear_); blades('grass', x, y, near_h, .34+.0*x, .030)
    d = vnoise(x*.55, y*.55, 14); k = (d > .07) & (rng.random(len(x)) < .030) & (np.abs(x) > 1.0); flowers('fl', x[k], y[k], near_h, .30, .062)
    tree(-5.3, 3.6, -.2, 4.9, seed=3, blossom=True); tree(5.9, 4.4, -.1, 4.4, seed=8); tree(7.6, 6.0, 0., 3.6, seed=5); tree(-7.8, 5.5, 0., 3.5, seed=6); tree(-10.6, 4.4, .1, 4.6, seed=12); tree(10.4, 4.6, .1, 4.7, seed=13, blossom=True)
    if lit: l = D.lights.new('foot', 'AREA'); l.energy = 260; l.size = 2.4; l.color = srgb('#FFC98A'); o = D.objects.new('foot', l); o.location = (0, -1.2, 3.1); o.rotation_euler = (math.radians(14), 0, 0); bpy.context.scene.collection.objects.link(o)
    l = D.lights.new('lamp', 'SPOT'); l.energy = 420 if lit else 300; l.color = srgb('#FFD9B0'); l.spot_size = math.radians(46); l.spot_blend = 1; o = D.objects.new('lamp', l); o.location = (0, -3.6, 5.2); o.rotation_euler = (Vector((0, 1.0, 1.55))-Vector((0, -3.6, 5.2))).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def layer_seats(hour):
    """An open-air theatre at night with nobody in it: a round floor of boards, and the stone seats going up the hill behind. The lamp on the floor is not here; its light is (tools/models/folk.py s_ghost stands on the spot, live)."""
    cy = -.9; r_ = lambda x, y: np.hypot(x, y-cy); back = lambda x, y: ss(-.30, .30, (y-cy)/(r_(x, y)+1e-6)); g = lambda x, y: near_h(x, y)*(1-back(x, y)*ss(2, 3, r_(x, y)))-.10+.46*np.clip((r_(x, y)-3.0)/1.12, 0, 5.4)*back(x, y)
    sheet('ground', -20, 20, -13, 11, 300, 220, g, lambda X, Y: ink(np.clip(.22+.4*vnoise(X*.5, Y*.5, 2), 0, 1), 'near')); rows = [(3.42+1.12*i, .46*(.42+i)) for i in range(5)]; gaps = (60, 120)
    stone = lambda x, y, z, i: mixc(mixc(np.repeat(L('#F3E6D2')[None], len(x), 0), L('#B09A86'), np.clip(.30+.8*vnoise(x*2.6, y*2.6+z*5, 40+i), 0, 1)), L('#8A9A6A'), .5*ss(.10, .32, vnoise(x*1.1, y*1.1, 50+i)))
    for i, (r, z) in enumerate(rows):
        prof = [(r+.26, z-.7), (r+.26, z+.30), (r+.24, z+.325), (r-.235, z+.325), (r-.26, z+.30), (r-.26, z+.225), (r-.17, z+.20), (r-.17, z-.7)]
        for a0, a1 in zip((4,)+tuple(q+4.2-.35*i for q in gaps), tuple(q-4.2+.35*i for q in gaps)+(176,)):
            n = int((a1-a0)*2.2); a = np.radians(np.linspace(a0, a1, n)); k = len(prof); P = np.array([[(q*math.cos(b), cy+q*math.sin(b), h) for q, h in prof] for b in a]).reshape(-1, 3); j = (np.arange(n-1)[:, None]*k+np.arange(k)).ravel(); jn = (np.arange(n-1)[:, None]*k+(np.arange(k)+1) % k).ravel(); cap = np.array([(0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)]); F = np.concatenate([np.c_[j, jn, jn+k, j+k], cap[:, ::-1], cap+(n-1)*k]); mesh('seat', P, F, stone(P[:, 0], P[:, 1], P[:, 2], i), None, False)
    # the floor: boards, each its own brown, cut to a circle
    R = 2.45; nr, na = 110, 260; q, a = np.meshgrid(np.linspace(.001, R, nr), np.linspace(0, TAU, na, endpoint=False), indexing='ij'); X, Y = q*np.cos(a), q*np.sin(a); b = np.floor(X/.27); e = np.abs((X/.27) % 1-.5); c = mixc(mixc(np.repeat(L('#DDA468')[None], X.size, 0), L('#9A5F36'), np.clip(.35+.30*np.sin(b*12.9).ravel()+.7*vnoise(X.ravel()*7, Y.ravel()*.7+b.ravel()*3, 6), 0, 1)), L('#4A2A1C'), .8*ss(.44, .5, e.ravel())); i = (np.arange(nr-1)[:, None]*na+np.arange(na)).ravel(); j = (np.arange(nr-1)[:, None]*na+(np.arange(na)+1) % na).ravel(); mesh('floor', np.c_[X.ravel(), Y.ravel()+cy, 0*X.ravel()+.22], np.c_[i, i+na, j+na, j], c, None, True)
    lathe('rim', [(R-.02, -.6), (R+.05, -.6), (R+.05, .19), (R+.03, .225), (R-.02, .225)], mat('#8E5733', .6, 0, name='rim'), 128, (0, cy, 0))
    keep = lambda x, y: (r_(x, y) > R+.08) & ~((np.min([np.abs(r_(x, y)-r) for r, _ in rows], 0) < .30) & (y > cy+.1)); x, y = meadow(150000, -16, 16, -9.5, 9, 1, 1, keep); blades('grass', x, y, g, .30+0*x, .030); d = vnoise(x*.55, y*.55, 14); k = (d > .06) & (rng.random(len(x)) < .022); flowers('fl', x[k], y[k], g, .28, .060)
    for x, y, h, s_, bl in ((-8.3, 4.6, 5.0, 3, False), (8.5, 4.4, 4.8, 8, True), (-6.2, 8.4, 4.4, 5, True), (6.0, 8.6, 4.6, 6, False), (-11.2, 3.0, 4.8, 12, False), (11.4, 3.2, 4.8, 13, False), (-2.4, 9.6, 3.8, 21, False), (2.7, 9.8, 3.6, 22, True)): tree(x, y, float(g(np.array([x]), np.array([y]))[0])-.1, h, seed=s_, blossom=bl)
    l = D.lights.new('ghost', 'POINT'); l.energy = 620; l.shadow_soft_size = .16; l.color = srgb('#FFC078'); o = D.objects.new('ghost', l); o.location = (0, cy, 2.05); bpy.context.scene.collection.objects.link(o)
def layer_meadow(hour):
    """An open meadow: where the milkweed grows that the caterpillar becomes the butterfly on."""
    f = lambda x, y: near_h(x, y)-.05; sheet('ground', -20, 20, -13, 9, 260, 180, f, lambda X, Y: ink(np.clip(.22+.4*vnoise(X*.5, Y*.5, 2), 0, 1), 'near'))
    x, y = meadow(150000, -16, 16, -9.5, 8, 1, 1); blades('grass', x, y, f, .36+.0*x, .030); d = vnoise(x*.55, y*.55, 14); k = (d > .02) & (rng.random(len(x)) < .034); flowers('fl', x[k], y[k], f, .31, .064)
    tree(-7.2, 3.6, -.1, 4.7, seed=3); tree(7.4, 4.0, 0., 4.9, seed=8, blossom=True); tree(9.8, 5.5, 0., 3.8, seed=5); tree(-9.9, 5.0, 0., 4.2, seed=6, blossom=True); tree(-12.6, 4.4, .2, 4.4, seed=12); tree(12.8, 4.6, .2, 4.6, seed=13)
def layer_school(hour):
    """A schoolhouse on its hill, and the path to its door."""
    import cards
    hill = lambda x, y: near_h(x, y)-.05+1.15*np.exp(-(x/5.2)**2-((y-4.2)/4.6)**2); way = lambda y: .55*np.sin((y+7)*.42)*np.clip((3.2-y)/6, 0, 1)+.02; wide = lambda y: .30+.05*np.clip(3-y, 0, 12)*.55
    pth = lambda X, Y: ss(1.0, .72, np.abs(X-way(Y))/wide(Y)+.18*vnoise(X*3, Y*3, 9))*(Y < 2.6); sheet('ground', -20, 20, -13, 9, 420, 260, hill, lambda X, Y: (lambda k: ink(np.clip(.22+.4*vnoise(X*.5, Y*.5, 2), 0, 1), 'near')*(1-k)+mixc(np.repeat(L('#F3CF9C')[None], X.size, 0), L('#D79A6C'), np.clip(.4+.8*vnoise(X*4, Y*4, 5), 0, 1).ravel()).reshape(X.shape+(3,))*k)(pth(X, Y)[..., None]))
    keep = lambda x, y: (np.abs(x-way(y)) > wide(y)*.95) | (y > 2.6); keep2 = lambda x, y: keep(x, y) & ~((np.abs(x) < 1.35) & (y > 2.6) & (y < 6)); x, y = meadow(150000, -16, 16, -9.5, 8, 1, 1, keep2); blades('grass', x, y, hill, .33+.0*x, .030); d = vnoise(x*.55, y*.55, 14); k = (d > .02) & (rng.random(len(x)) < .032); flowers('fl', x[k], y[k], hill, .30, .064)
    z = float(hill(np.array([0.]), np.array([3.4]))[0]); cards.schoolhouse((0, 4.2, z-.05), .72, hour in ('golden', 'dusk'))
    tree(-3.6, 5.6, .5, 4.2, seed=3); tree(3.9, 5.4, .45, 3.7, seed=8, blossom=True); tree(6.6, 4.4, .1, 4.6, seed=5); tree(-7.0, 4.6, .1, 4.8, seed=6, blossom=True); tree(-10.8, 5.0, .1, 4.4, seed=12); tree(10.6, 5.2, .1, 4.6, seed=13)
    for s in (-1, 1):
        for i in range(9): X = s*(1.9+i*.72); q = float(hill(np.array([X]), np.array([1.4]))[0]); o = box((X, 1.4, q+.34), (.07, .07, .74), None, 0, .015); wood(o, '#FFF3E2', '#D9B7A2', 2, i)
        for h in (.30, .56):
            for i in range(8): X = s*(2.26+i*.72); qa, qb = (float(hill(np.array([X+t*.36]), np.array([1.36]))[0]) for t in (-1, 1)); o = box((X, 1.36, (qa+qb)/2+h), (.76, .03, .075), None, 0, .012, tilt=(0, -math.degrees(math.atan2(qb-qa, .72)))); wood(o, '#FFF3E2', '#D9B7A2', 0, i)
_blobs = None
def trees_on(i, X, Y, Z, steep, up, sa, thick, high, hz):
    """The forest on a tower: thousands of separate crowns, each its own size and green, lit on top and dark underneath, standing wherever the rock is not too steep to hold them."""
    global _blobs
    if _blobs is None:
        _blobs = []
        for q in range(6):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2 if q < 3 else 1, radius=1); o = bpy.context.object; v = np.array([p.co[:] for p in o.data.vertices]); f = np.array([p.vertices[:] for p in o.data.polygons]); D.objects.remove(o)
            v = v*(1+.85*vnoise(v[:, 0]*1.9+q*7, v[:, 1]*1.9+v[:, 2]*2.3, q+70))[:, None]*[1, 1, .92]; _blobs.append((v, f))
    d = X.shape; area = np.hypot(np.gradient(X, axis=1), np.gradient(Y, axis=1))*np.sqrt(np.gradient(X, axis=0)**2+np.gradient(Y, axis=0)**2+np.gradient(Z, axis=0)**2); p = area*(steep < .5)*(sa < .3)*(up > .012); p = p.ravel()/p.sum()
    big = .23 if hz < .3 else .33 if hz < .5 else .50; n = int(min(8000, 2.6*area[(sa < .3) & (steep < .5)].sum()/big**2)); at = rng.choice(p.size, n, p=p); s = big*rng.uniform(.62, 1.35, n); P = np.stack([X.ravel()[at], Y.ravel()[at], Z.ravel()[at]+s*.35], -1); tone = rng.normal(0, .13, n)+.35*vnoise(P[:, 0]*.5, P[:, 2]*.5, i+90)*2
    V, F, C, o = [], [], [], 0
    for q in range(3):
        v, f = _blobs[q if hz < .3 else q+3]; w = np.where(np.arange(n) % 3 == q)[0]; m = len(w); a = rng.uniform(0, TAU, m); c, z = np.cos(a), np.sin(a); R = np.stack([v[None, :, 0]*c[:, None]-v[None, :, 1]*z[:, None], v[None, :, 0]*z[:, None]+v[None, :, 1]*c[:, None], np.repeat(v[None, :, 2]*rng.uniform(.95, 1.25, m)[:, None], 1, 0)], -1)
        V.append((R*s[w][:, None, None]+P[w][:, None]).reshape(-1, 3)); F.append((f[None]+o+np.arange(m)[:, None, None]*len(v)).reshape(-1, 3)); o += m*len(v); lit = np.clip(.46+.40*R[..., 2]+tone[w][:, None], 0, 1).ravel()
        g = np.stack([np.interp(lit, (0, .35, .7, 1), [L(h)[k] for h in ('#12351F', '#2F6B2C', '#6FA63A', '#C3D860')]) for k in range(3)], -1); C.append(g)
    V, F, C = map(np.concatenate, (V, F, C)); k = np.clip(hz*.74+(1-hz)*.20*np.clip(1-V[:, 2]/high*3.2, 0, 1), 0, 1)[:, None]; mesh('wood%d' % i, V, F, C*(1-k)+L('#8FB0DE')*k, None, True)
def layer_river(hour):
    """The limestone hills and the river, for the tile about China: towers one behind the other in the morning air, still water, a boat, and the near bank."""
    w = mat('#5FB3B8', .09, .3, name='water'); w.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .9; t = w.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; m = t.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (.7, 3.2, 1); g = t.nodes.new('ShaderNodeTexCoord'); b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .22; b.inputs['Distance'].default_value = .12
    t.links.new(g.outputs['Object'], m.inputs[0]); t.links.new(m.outputs[0], n.inputs[0]); t.links.new(n.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], t.nodes['Principled BSDF'].inputs['Normal']); mesh('water', [(-90, -14, 0), (90, -14, 0), (90, 120, 0), (-90, 120, 0)], [(0, 1, 2, 3)], np.repeat(L('#5FB3B8')[None], 4, 0), w, False)
    #        across, how far, how high, how thick, how much air is in front of it
    T = [(-30, 74, 19, 7.5, .66), (-15, 80, 25, 7, .70), (2, 84, 18, 8, .72), (17, 78, 27, 7, .68), (33, 76, 20, 8, .66), (-23, 50, 16, 5.2, .42), (-9.5, 54, 12, 4.4, .46), (10, 52, 17, 4.8, .44), (24, 48, 13, 5.6, .40), (-14.5, 31, 9.6, 3.3, .20), (15.5, 30, 11.5, 3.6, .18), (20.5, 33, 7.5, 3.4, .22), (-19.5, 33, 7, 3.2, .22)]
    for i, (x0, y0, high, thick, hz) in enumerate(T):
        high *= .74      # low enough that the words over them have a sky to stand in
        # a tower: steep, shouldered, never round; trees all over it (crowns packed side by side, lit tops and dark gaps) and the bare cliff where it is too steep for them, streaked by the rain
        na, nr = (620, 300) if hz < .3 else (520, 200) if hz < .5 else (380, 140); a, r = np.meshgrid(np.linspace(0, TAU, na, endpoint=False), np.linspace(0, 1, nr)**.8); ca, sa = np.cos(a), np.sin(a); pw = (2.2, 3.0, 2.6, 3.6)[i % 4]; e = 1+.30*vnoise(ca*1.3+i*3, sa*1.3, i)*2+.10*np.sin(a*2+i*1.7)
        up = np.clip(1-r**pw, 0, 1)**(.80, .70, .92)[i % 3]; sh = .5+.5*np.sin(up*9+3*vnoise(ca*r*1.8+i, sa*r*1.8, i+60)*2+i); top = 1+.34*vnoise(ca*r*1.7+i*5, sa*r*1.7, i+9)*2*(1-r)
        arc = thick*a; puff_ = lambda q, k: 1-np.abs(vnoise(ca*r*thick*q+i*11, sa*r*thick*q+up*high*q*.8*r, k))*3.2; crown = np.clip(.62*puff_(.85, i+4)+.38*puff_(1.9, i+5), -.6, 1)
        steep = np.clip(1.6*(vnoise(ca*2.1+i*3, sa*2.1+up*1.4, i+20)*2+.16+.30*sh-.10), 0, 1)*np.clip(up*5-.3, 0, 1)*np.clip((1-up)*7, 0, 1); steep = ss(.38, .62, steep)
        R = thick*r*e*(1+.05*sh); X = x0+(R+.34*crown*(1-steep)-.30*steep)*ca; Y = y0+(R+.34*crown*(1-steep)-.30*steep)*sa; Z = high*up*top-.3+.40*crown*(1-steep)*np.clip(up*4, 0, 1)
        streak = vnoise(ca*thick*3.1, sa*thick*3.1+up*.5, i+31)*2; ledge = vnoise(ca*2+i, up*high*1.5, i+33)*2; crack = vnoise(ca*thick*6.5, up*high*.9, i+35)*2; rough = .16*crack+.13*ledge+.10*vnoise(ca*thick*2.4, up*high*3.1, i+36)*2; X = X+rough*steep*ca*min(1.6, thick/3.4); Y = Y+rough*steep*sa*min(1.6, thick/3.4)
        rock = mixc(np.repeat(L('#DCCDB2')[None], X.size, 0), L('#645F5A'), np.clip(.36+1.0*streak+.55*ledge+.5*crack, 0, 1).ravel()).reshape(X.shape+(3,)); c = np.repeat(L('#1F4A24')[None], X.size, 0).reshape(X.shape+(3,)); c = c*(1-steep[..., None])+rock*steep[..., None]
        k = np.clip(hz*.74+(1-hz)*.20*np.clip(1-up*3.2, 0, 1), 0, 1)[..., None]; c = c*(1-k)+L('#8FB0DE')*k
        h_, w_ = X.shape; j = (np.arange(h_-1)[:, None]*w_+np.arange(w_)).ravel(); jn = (np.arange(h_-1)[:, None]*w_+(np.arange(w_)+1) % w_).ravel(); trees_on(i, X, Y, Z, steep, up, sa, thick, high, hz); mesh('karst%d' % i, np.stack([X, Y, Z], -1).reshape(-1, 3), np.c_[j, j+w_, jn+w_, jn], c.reshape(-1, 3), None, True)
    his('Sailboat', (3.6, 7.0, -.62), 3.5, -28)   # sunk to its waterline: his stands on a cradle
    f = lambda x, y: .10*vnoise(x*.35, y*.35, 1)*2+.10-.34*ss(-4.6, -2.4, y+.55*np.sin(x*.5)+.12*np.abs(x)*(x < 0)); sheet('bank', -14, 14, -13, 0, 200, 90, f, lambda X, Y: ink(np.clip(.22+.4*vnoise(X*.5, Y*.5, 2), 0, 1), 'near')); keep = lambda x, y: f(x, y) > .0; x, y = meadow(110000, -12, 12, -11.5, -1.6, 1, 1, keep); blades('grass', x, y, f, .36+0*x, .030); d = vnoise(x*.55, y*.55, 14); k = (d > .04) & (rng.random(len(x)) < .030); flowers('fl', x[k], y[k], f, .31, .060)
    tree(-7.4, -2.9, .05, 4.6, seed=6, blossom=True); tree(8.4, -3.4, .05, 3.6, seed=8)
def layer_front(hour):
    """The grass right in front: tall at the sides, low in the middle, with flowers. It stands before whatever is behind it."""
    f = lambda x, y: -.62+0*x+.03*np.abs(x)**1.4; n = 30000; x = rng.uniform(-3.3, 3.3, n); y = rng.uniform(-9.6, -8.4, n); sheet('g', -4, 4, -9.8, -8.2, 60, 20, lambda a, b: f(a, b)-.02, lambda a, b: ink(.12+0*a, 'near')); t = .24+.34*ss(.5, 2.4, np.abs(x)); blades('front', x, y, f, t, .017)
    k = rng.random(n) < .0058*(1+2.2*ss(.6, 2., np.abs(x))); k &= y < -8.7; flowers('ff', x[k], y[k], lambda a, b: f(a, b)+.18*ss(.5, 2.4, np.abs(a)), .27, .052)
def sway():
    """What the breeze moves, and how much: nothing at the root, all of it at the tip. Red is how far, green is leaves rather than grass (js/breeze.js)."""
    m = D.materials.new('sway'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'sway'; e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs['Color'], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0]); bpy.context.view_layer.update()
    for o in D.objects:
        if o.type not in ('MESH', 'CURVE'): continue
        if o.type == 'CURVE': o = _solid(o)
        me = o.data; n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); c = np.zeros((n, 4), np.float32); c[:, 3] = 1; k = o.name.split('.')[0]
        if 'stands' in o: z, high = o['stands']; W = o.matrix_world; Z = v@np.array(W)[2, :3]+W[2][3]; c[:, 0] = ss(.12, 1.05, (Z-z)/high); c[:, 1] = 1. if k == 'crown' else 0.
        elif k.rstrip('t') in ('grass', 'fron', 'front', 'fls', 'ffs') and n % 7 == 0: b = v.reshape(-1, 7, 3); hi = np.linalg.norm(b[:, 6]-b[:, 0], axis=1)/(.62 if k.startswith('fron') else .42); c[:, 0] = np.clip(np.array([0, 0, .16, .16, .55, .55, 1.])[None]*np.clip(hi, .4, 1.3)[:, None], 0, 1).ravel()
        elif k in ('fl', 'ff'): c[:, 0] = .8
        q = me.attributes.get('sway') or me.attributes.new('sway', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', c.ravel()); me.materials.clear(); me.materials.append(m)
    s = bpy.context.scene; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.view_settings.exposure = 0; s.view_settings.gamma = 1; s.cycles.use_denoising = False; kit.SPP = 12; os.environ['SPP'] = '12'
def _solid(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); n = D.objects.new(o.name, me); n.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(n)
    if 'stands' in o: n['stands'] = tuple(o['stands'])
    o.hide_render = True; return n
if __name__ == '__main__':
    lay, hour, out = sys.argv[1:4]; w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1200, 550); t0 = time.time(); H.update(HOURS[hour]); kit.SPP = 32; clear(); light(hour); globals()['layer_'+lay](hour); (sway() if 'sway' in sys.argv else None); print('built', round(time.time()-t0, 1), flush=True)
    if lay == 'front': shoot(out, w, h, (0, -13, .36), (0, -9, -.08), 50, int(os.environ.get('SPP', 32)))
    elif lay == 'river': shoot(out, w, h, (0, -16.5, 2.5), (0, 0, 4.75), 46, int(os.environ.get('SPP', 32)))
    else: shoot(out, w, h, CAM, AIM, 50, int(os.environ.get('SPP', 32)))
    print(lay, hour, round(time.time()-t0, 1), 's')
