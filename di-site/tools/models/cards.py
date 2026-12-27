# The ideas as objects: each a real thing standing in the grass of a place painted in its own colour.
# python3 cards.py <name> <out.png> [wide] [high]      the object, its grass and its light, cut out; card.sh puts the painted sky behind and the brush over all of it
import sys, os, math, time, numpy as np
import place as pl, kit
from place import *
def col(o, a, b=None, hi=None, z0=None, z1=None):
    """A colour with its own shade low and light high."""
    bpy.context.view_layer.update(); P = [(o.matrix_world@Vector(c))[2] for c in o.bound_box]; z0, z1 = min(P) if z0 is None else z0, max(P) if z1 is None else z1; return paintby(o, lambda x, y, z: mixc(mixc(np.repeat(L(a)[None], len(x), 0), L(b or a), .8*ss(.45, 0, (z-z0)/(z1-z0+1e-6))), L(hi or a), .7*ss(.6, 1, (z-z0)/(z1-z0+1e-6))))
def group(names, at=(0, 0, 0), rot=(0, 0, 0), s=1.):
    e = D.objects.new('g', None); bpy.context.scene.collection.objects.link(e)
    for n in names:
        for o in PARTS.get(n, {}).get('obs', []):
            if o.parent is None: o.parent = e
        PARTS.pop(n, None)
    e.location = at; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s, s, s); return e
shiny = lambda c, r=.25, coat=.6, metal=0.: (lambda m: (m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].__setattr__('default_value', metal), m)[1])(mat(c, r, coat, .05, name=f'{c}{r}{coat}{metal}'))
GOLD = lambda: shiny('#F0B43A', .28, .5, .55)
def megaphone():
    out = [(.10, 0), (.115, .10), (.14, .26), (.19, .52), (.27, .80), (.38, 1.02), (.50, 1.16), (.545, 1.20), (.55, 1.225), (.53, 1.235)]; inn = [(.50, 1.20), (.36, 1.02), (.25, .80), (.17, .52), (.10, .26), (.02, .16)]
    o = lathe('g', out, None, 96); paintby(o, lambda x, y, z: mixc(np.repeat(L('#F2F0EA')[None], len(x), 0), L('#F0702E'), ss(.62, .66, z))); lathe('g', inn, shiny('#C94A16', .5, .1), 96); lathe('g', [(.543, 1.19), (.575, 1.205), (.58, 1.23), (.555, 1.25), (.52, 1.235)], shiny('#FFB13D', .3, .5), 96)
    lathe('g', [(.02, -.17), (.10, -.17), (.135, -.14), (.14, -.02), (.10, .01)], shiny('#4B3357', .4, .3), 64); lathe('g', [(.142, .22), (.158, .24), (.164, .30), (.17, .34), (.155, .36)], shiny('#4B3357', .4, .3), 64)
    tube('g', [(0, .14, .30), (0, .36, .28), (0, .44, .42), (0, .40, .60), (0, .20, .62)], .040, shiny('#4B3357', .4, .3)); group(['g'], (-.50, .10, .20), (0, 71, -34), 1.12)
def jackbox():
    s = .74
    for i, (x, y, r) in enumerate(((0, -s/2, 0), (s/2, 0, 90), (0, s/2, 0), (-s/2, 0, 90))):
        o = box((x, y, s/2), (s, .05, s), None, r, .018); paintby(o, lambda X, Y, Z, r=r: mixc(np.repeat(L('#7F6BFF')[None], len(X), 0), L('#5A43DE'), .8*ss(.5, .0, Z/s)))
        for t in (-1, 1): e = box((x+(0 if r else t*(s/2-.03)), y+(t*(s/2-.03) if r else -.012*(1 if y < 0 else -1)), s/2), (.075, .075, s+.02), None, 0, .012); col(e, '#F9C93C', '#E89A22')
        for zz in (.03, s-.03): e = box((x, y, zz), (s+.02, .085, .07), None, r, .012); col(e, '#F9C93C', '#E89A22')
    P = star4(.24, .32); o = puff('box', [P], .05, .07, None, vox=.008, at=(0, -s/2-.035, s/2)); col(o, '#FFD84A', '#F2A92A', '#FFF2B0'); lid = box((0, s/2+.20, s+.32), (s+.04, .05, s+.02), None, 0, .018, tilt=(24, 0)); col(lid, '#8F7CFF', '#6650E8')
    T = np.linspace(0, 1, 170); tube('box', [(.17*math.cos(t*6.5*2*math.pi)*(1-.15*t), .17*math.sin(t*6.5*2*math.pi)*(1-.15*t), .12+t*1.14+.02*math.sin(t*9)) for t in T], .021, shiny('#D9DCE8', .2, .5, .6), res=5)
    P = star4(.52, .42); o = puff('box', [P], .16, .22, None, vox=.013, at=(.02, -.02, 1.66)); col(o, '#FFC92E', '#F09A1E', '#FFF0A0'); k = shiny('#2A1D30', .15, .8)
    for x in (-.09, .13): ball('box', (x, -.170, 1.71), (.034, .02, .046), k, 20); ball('box', (x-.01, -.188, 1.728), .011, mat('#ffffff', .2, .6), 10)
    tube('box', [(-.055+.02, -.176, 1.60), (.02, -.180, 1.572), (.095, -.176, 1.60)], .012, k); group(['box'], (0, 0, 0), (0, 0, -24), 1.)
def suitcase():
    w, d, h = 1.34, .46, .92; o = box((0, 0, h/2+.03), (w, d, h), None, 0, .09); paintby(o, lambda x, y, z: mixc(np.repeat(L('#8B78F4')[None], len(x), 0), L('#6450DC'), np.clip(.45+.9*vnoise(x*6, z*6, 4)+.35*ss(.5, .05, z), 0, 1)))
    lea = '#8A4B2C'
    for x in (-.40, .40): e = box((x, 0, h/2+.03), (.115, d+.03, h+.03), None, 0, .03); col(e, '#B0683C', lea); e = box((x, -d/2-.026, h*.62), (.15, .025, .13), None, 0, .01); e.data.materials.clear(); e.data.materials.append(GOLD())
    for x in (-1, 1):
        for z in (.10, h-.04): e = ball('box', (x*(w/2-.055), -d/2+.055, z), (.105, .105, .105), None, 24); col(e, '#B0683C', lea)
    e = box((0, -.004, h*.60), (w+.012, d+.012, .022), GOLD(), 0, .006); tube('box', [(-.21, 0, h+.05), (-.20, 0, h+.17), (0, 0, h+.20), (.20, 0, h+.17), (.21, 0, h+.05)], .034, mat(lea, .5, .2)); yf = -d/2-.012
    # the stickers: where it has been and what it kept
    def disc(x, z, r, a, b): o = puff('box', [np.c_[np.cos(np.linspace(0, 6.283, 48, endpoint=False)), np.sin(np.linspace(0, 6.283, 48, endpoint=False))]*r], .010, .02, mat(b, .6, .1), at=(x, yf, z)); o = puff('box', [np.c_[np.cos(np.linspace(0, 6.283, 48, endpoint=False)), np.sin(np.linspace(0, 6.283, 48, endpoint=False))]*r*.80], .008, .02, mat(a, .6, .1), at=(x, yf-.008, z))
    disc(.02, .30, .165, '#FF8FC6', '#FFF6EC'); o = puff('box', [heartpoly(.088)+np.array([0, .01])], .014, .02, mat('#E7315E', .5, .2), at=(.02, yf-.016, .30)); disc(-.17, .72, .125, '#FFD04A', '#FFF6EC'); o = puff('box', [star4(.085, .4)], .014, .02, mat('#FF7A3E', .5, .2), at=(-.17, yf-.016, .72)); disc(.18, .74, .105, '#4FD0F5', '#FFF6EC'); disc(-.20, .20, .08, '#4FD08A', '#FFF6EC'); disc(.565, .42, .075, '#FF9A52', '#FFF6EC'); group(['box'], (0, 0, 0), (0, 0, -22), 1.08)
def heartpoly(r, n=80): t = np.linspace(0, 2*math.pi, n, endpoint=False); return np.c_[16*np.sin(t)**3, 13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)]/16.*r
def magnifier():
    m = D.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.93, .98, 1, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['Roughness'].default_value = 0; b.inputs['IOR'].default_value = 1.45
    R = .56; H0 = np.linspace(-1, 1, 41); lathe('g', [(R*.965*math.cos(math.asin(np.clip(h, -1, 1)))**.35 if abs(h) < 1 else .004, h*.085) for h in H0], m, 96); tube('g', [(R*math.cos(a), R*math.sin(a), 0) for a in np.linspace(0, 2*math.pi, 60)], .062, GOLD(), res=10, caps=False)
    for z, r, l, c in ((0, .062, .13, None), (.10, .082, .10, '#2D3F9E'), (.20, .075, .72, '#1D8FE0'), (.90, .088, .09, '#2D3F9E')):
        o = lathe('h', [(.004, 0), (r*.9, .004), (r, .03), (r*1.05, l*.5), (r, l-.03), (r*.9, l-.004), (.004, l)], GOLD() if c is None else shiny(c, .3, .5), 48)
        o.rotation_euler = (0, math.radians(90), 0); o.location = (R+.04+z, 0, 0); PARTS['g']['obs'].append(o)
    PARTS.pop('h'); group(['g'], (-.06, 0, 1.16), (82, 52, 0), 1.0)
    # what it finds: a flower behind the glass, larger than it is
    o0 = (.02, .52, 1.10); tube('f', [(o0[0]-.05, .56, -.1), (o0[0]+.02, .54, .6), o0], .024, mat('#3C9A48', .6, .1)); [col(ball('f', (o0[0]+math.cos(a)*.155, o0[1]-.02, o0[2]+math.sin(a)*.155), (.115, .05, .115), None, 28), '#FF8AC4', '#E85AA2', '#FFC8E4') for a in np.linspace(0, 6.283, 7)[:-1]+.3]; col(ball('f', (o0[0], o0[1]-.05, o0[2]), (.10, .06, .10), None, 28), '#FFCB3A', '#F09A22')
def can(at, turn, c1, c2, tilt=0.):
    r, h = .25, .62; out = [(r*.96, 0), (r, .01), (r, .05)]+[(r-(.010 if i % 2 else 0), .06+i*.019) for i in range(27)]+[(r, h-.03), (r*1.05, h-.018), (r*1.05, h), (r*.97, h)]; o = lathe('c', out, None, 96); paintby(o, lambda x, y, z: mixc(np.repeat(L(c1)[None], len(x), 0), L('#E9ECF2'), np.clip(ss(.10, .085, z)+ss(h-.10, h-.085, z), 0, 1))); lathe('c', [(r*.97, h), (r*.92, h-.03), (r*.92, .03), (.003, .03)], shiny('#9AA2B4', .35, .3, .5), 64); lathe('c', [(.003, .0), (r*.97, .0)], shiny('#DDE1EA', .3, .4, .5), 64)
    o = puff('c', [heartpoly(.12)], .012, .02, mat('#FFF7EE', .6, .1), at=(0, -r-.002, .33)); return group(['c'], at, (tilt, 0, turn), 1.0)
def cans():
    can((-.34, .16, .27), -52, '#FF86C2', None, 86); can((.36, .16, .27), 48, '#28A9EE', None, 86)
    P = [(-.33, .17, .28), (-.22, .30, .34), (.04, .34, .56), (.20, .32, .92), (.02, .30, 1.16), (-.17, .30, .92), (-.02, .32, .56), (.22, .30, .34), (.35, .17, .28)]; tube('s', P, .019, mat('#FFF3CF', .8, 0, name='string'), res=5)

def brain(at, s=1.):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); me = D.meshes.new('brain'); bm.to_mesh(me); bm.free(); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); x, y, z = v.T
    w = lambda a, b, c: np.sin(a*3.1+1.7*np.sin(b*3.3+1)+c*2.2)+np.sin(b*4.1+1.9*np.sin(c*2.9)+a*1.3)+np.sin(c*4.4+1.5*np.sin(a*3.7+2)+b*1.7); f = np.abs(np.sin(w(x*1.25*np.sign(x+1e-6), y*1.25, z*1.25)*1.45)); fold = ss(.0, .55, f); mid = ss(.0, .11, np.abs(x)); r = 1+.115*fold-.16*(1-mid)*ss(-.6, .1, z)
    v2 = np.c_[x*r*.86, y*r*1.08, np.where(z > 0, z*r*.86, z*r*.62)]; me.vertices.foreach_set('co', v2.ravel()); me.update(); o = D.objects.new('brain', me); add(o, 'b'); t = np.clip(fold*mid, 0, 1); c = mixc(np.repeat(L('#C94F86')[None], len(x), 0), L('#FF9EC4'), t); a_ = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a_.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.materials.append(tinted(.35, .5, .1, 'brainskin')); col(ball('b', (0, .62, -.50), (.42, .36, .26), None, 32), '#F285B2', '#C94F86'); tube('b', [(0, .42, -.5), (0, .48, -.95)], [.17, .12], mat('#F09ABF', .4, .3)); return group(['b'], at, (0, 0, -34), s)
def heart(at, s=1.): o = puff('ht', [heartpoly(1., 120)], .44, .62, None, vox=.024); col(o, '#EE3560', '#B5143F', '#FF7F95'); o.data.materials[0] = tinted(.22, .7, .08, 'heartskin'); return group(['ht'], at, (0, 0, 14), s)
def compass(at, s=1.):
    lathe('k', [(.004, -.13), (.86, -.13), (.98, -.08), (1.0, 0), (.98, .09), (.90, .13), (.86, .10), (.85, .06)], GOLD(), 120); lathe('k', [(.004, .055), (.86, .055)], mat('#FFF6E2', .6, .1), 96)
    for i in range(24): a = i*math.pi/12; L_ = .13 if i % 6 == 0 else .07; o = box((math.cos(a)*(.80-L_/2), math.sin(a)*(.80-L_/2), .062), (L_, .026 if i % 6 == 0 else .015, .012), mat('#3B2B4A', .6, 0), math.degrees(a), .003); PARTS['box']['obs'].remove(o); PARTS['k']['obs'].append(o)
    for sg, c in ((1, '#E7315E'), (-1, '#3E6BE0')): Q = np.array([(-.10, 0), (0, .62*sg), (.10, 0)]) if sg > 0 else np.array([(-.10, 0), (.10, 0), (0, -.62)]); o = puff('nd', [np.concatenate([np.linspace(Q[i], Q[(i+1) % 3], 14, endpoint=False) for i in range(3)])], .035, .09, mat(c, .35, .4)); o.rotation_euler = (math.radians(-90), 0, math.radians(-32)); o.location = (0, 0, .115); PARTS['k']['obs'].append(o)
    PARTS.pop('nd'); ball('k', (0, 0, .13), (.075, .075, .05), GOLD(), 24); tube('k', [(math.cos(a)*.13, 1.13+math.sin(a)*.13, 0) for a in np.linspace(0, 2*math.pi, 24)], .035, GOLD(), caps=False); lathe('k2', [(.004, -.09), (.09, -.08), (.09, .08), (.004, .09)], GOLD(), 32, (0, 1.0, 0)); PARTS['k']['obs'] += PARTS.pop('k2')['obs']; return group(['k'], at, (74, 0, 10), s)
def trifecta():
    f = lambda x, y=0.: float(FLOOR(np.array([x]), np.array([y]))[0])
    for x, c in ((-1.95, '#5CC9F5'), (0, '#FF9CC8'), (1.95, '#FFCF52')): o = lathe('p', [(.004, .62), (.60, .62), (.66, .60), (.68, .56), (.68, -.3)], None, 96, (x, 0, 0)); col(o, c, None, None)
    brain((-1.95, 0, 1.08), .54); heart((0, 0, 1.22), .60); compass((1.95, .04, 1.17), .56)
def mask(kind, at, rot, s, a, b, hi):
    # a shell of a face: smiling or sorry
    n = 150; X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1.25, 1.12, n)); W = np.interp(Y, [-1.25, -1.0, -.6, 0, .6, 1., 1.12], [.02, .42, .74, .95, 1., .96, .90]); k = np.abs(X); inside = np.ones_like(X, bool); Xw = X*W; sg = 1 if kind == 'glad' else -1
    ey = .28; ex = .40; el = np.zeros_like(X, bool)
    for q in (-1, 1): dx, dy = (Xw-q*ex)/.235, (Y-ey-sg*.07*(1-((Xw-q*ex)/.235)**2))/.115; el |= dx**2+dy**2 < 1
    mo = (np.abs(Xw) < .52) & (np.abs(Y+.47-sg*(-.24+.95*Xw**2)*.9) < (.17*np.sqrt(np.clip(1-(Xw/.52)**2, 0, 1))+(.0))); hole = el | mo; Z = -.62*np.sqrt(np.clip(1-(X*.93)**2, 0, 1))*(1-.18*(Y)**2)-.20*np.exp(-(Xw/.13)**2-((Y+.02)/.26)**2)-.07*np.exp(-((np.abs(Xw)-.40)/.24)**2-((Y-.52+0*sg)/.09)**2)-.05*np.exp(-((np.abs(Xw)-.55)/.2)**2-((Y+.22)/.2)**2)*(sg > 0)
    V = np.c_[Xw.ravel(), Z.ravel(), Y.ravel()]; i = (np.arange(n-1)[:, None]*n+np.arange(n-1)).ravel(); Q = np.c_[i, i+1, i+n+1, i+n]; Q = Q[~hole.ravel()[Q].any(1)]; c = mixc(np.repeat(L(a)[None], len(V), 0), L(b), .75*ss(-.1, -1.1, V[:, 2])); c = mixc(c, L(hi), .6*ss(.3, 1., V[:, 2])); c = mixc(c, L(b), .5*ss(.85, 1., k.ravel())); o = mesh('mask', V, Q, c, tinted(.28, .6, .05, 'maskskin')); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .075; md.offset = 1; sm = o.modifiers.new('m', 'SMOOTH'); sm.iterations = 3
    PARTS.setdefault('mk', dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o); [tube('mk', [(q*.93, -.05, .35), (q*1.05, .12, .1), (q*(1.02), .10, -.5), (q*1.12, .02, -1.15), (q*1.02, -.05, -1.75)], .036, mat('#F4C23C' if kind == 'glad' else '#8E7BFF', .5, .2), res=5) for q in (-1, 1)]; return group(['mk'], at, rot, s)
def improv():
    """The two masks and a microphone, on the boards, before a curtain."""
    for i in range(19): o = box((0, -4.6+i*.34, -.05), (7, .33, .09), None, soft=.012); wood(o, '#D79A60', '#A5683A', 0, i)
    drape(-3.6, 3.6, 1.35, 4.9, .015, -1, ('#D8315F', '#8E1244', '#FF7C98'), tied=False, folds=16)
    lathe('m', [(.004, 0), (.30, 0), (.32, .03), (.28, .06), (.05, .09), (.03, .12), (.022, .2), (.022, 1.62), (.004, 1.63)], shiny('#5B4A68', .25, .6, .5), 64, (.92, -.25, 0)); o = lathe('m', [(.004, -.02), (.05, -.02), (.058, .05), (.075, .32), (.10, .36), (.10, .39), (.075, .42)], shiny('#3A2B44', .3, .5, .3), 48); o.location = (.90, -.33, 1.58); o.rotation_euler = (math.radians(38), math.radians(-14), 0)
    o = ball('m', (.83, -.63, 1.99), (.125, .125, .145), None, 48); col(o, '#C9CDD8', '#8D93A6', '#FFFFFF'); lathe('m', [(.118, -.014), (.134, -.01), (.134, .012), (.118, .016)], GOLD(), 48, (.835, -.61, 1.95)); PARTS.pop('m')
    mask('glad', (-.55, -.30, 1.22), (6, -9, 12), .60, '#FFC531', '#EE8A1E', '#FFF0A0'); mask('sad', (.26, .22, 1.56), (4, 12, -10), .56, '#8E7BFF', '#5340D0', '#D2C8FF')
def education():
    """A school desk in the grass, with what is on it."""
    f = FLOOR; z = float(f(np.array([0.]), np.array([0.]))[0]); o = box((0, 0, .98+z), (1.75, .84, .07), None, 0, .03); wood(o, '#E0A465', '#B0713F', 0, 3); o = box((0, .04, .86+z), (1.55, .66, .20), None, 0, .03); wood(o, '#C98B55', '#9A5F36', 0, 8)
    for x in (-.72, .72):
        for y in (-.30, .32): e = tube('box', [(x, y, .80+z), (x*1.05, y*1.15, z-.1)], .035, shiny('#4B73D9', .35, .5))
        tube('box', [(x*1.04, -.32, .24+z), (x*1.04, .34, .24+z)], .026, shiny('#4B73D9', .35, .5))
    t = 1.015+z; his('Books', (-.44, .02, t), .40, 24); apple((-.42, .0, t+.53), .135)
    # a globe, a pot of pencils, a paper plane
    gx = .42; lathe('q', [(.004, 0), (.20, 0), (.21, .02), (.05, .06), (.03, .12), (.03, .16)], GOLD(), 48, (gx, .06, t)); R = .285; c0 = (gx, .06, t+.475); o = ball('q', c0, R, None, 128); land = lambda x, y, z: vnoise(np.arctan2(y-c0[1], x-c0[0])*1.7+3, (z-c0[2])/R*2.1, 6)+.45*vnoise(np.arctan2(y-c0[1], x-c0[0])*4.1, (z-c0[2])/R*5, 8); paintby(o, lambda x, y, z: mixc(mixc(np.repeat(L('#2C9BEA')[None], len(x), 0), L('#1466C4'), .6*ss(.2, -.9, (z-c0[2])/R)), L('#5CCB63'), ss(.03, .06, land(x, y, z)))); tube('q', [(c0[0]+math.sin(a)*(R+.045), c0[1], c0[2]+math.cos(a)*(R+.045)) for a in np.linspace(.2, math.pi-.05, 24)], .020, GOLD())
    for i, (x, y, a, b, c) in enumerate(((-.02, -.10, -9, 5, '#FFC531'), (.04, -.12, 8, 9, '#FF6FB2'), (.0, -.06, 3, -8, '#31C678'), (.05, -.05, 15, -4, '#7F6BFF'))): o = lathe('q', [(.004, 0), (.028, 0), (.028, .34), (.020, .37), (.010, .405), (.004, .42)], None, 6, (x, y, t+.05)); o.rotation_euler = (math.radians(b), math.radians(a), 0); paintby(o, lambda X, Y, Z, c=c, z0=t+.05: mixc(mixc(np.repeat(L(c)[None], len(X), 0), L('#F0C795'), ss(.335, .345, Z-z0)), L('#3A2B44'), ss(.385, .395, Z-z0)))
    lathe('q', [(.004, 0), (.088, 0), (.095, .01), (.10, .20), (.092, .20), (.088, .02)], shiny('#FF8A4A', .4, .4), 48, (.02, -.08, t)); PARTS.pop('q')
def chair():
    """The director's chair: where Linda sits."""
    z = 0.; W_, D_ = .62, .40; legs = lambda x: [box((x, 0, .46), (.06, .055, 1.12), None, 0, .012, tilt=(t, 0)) for t in (44, -44)]
    for i, o in enumerate(legs(-W_)+legs(W_)): wood(o, '#D79A60', '#9A5F36', 2, i)
    for x in (-W_, W_):
        for (c_, s_) in (((x, 0, 1.13), (.085, 1.00, .055)), ((x, 0, .06), (.07, .94, .06)), ((x, .40, 1.36), (.06, .055, 1.14)), ((x, -.36, .97), (.06, .055, .34))): o = box(c_, s_, None, 0, .014); wood(o, '#D79A60', '#9A5F36', 1 if s_[1] > .5 else 2, x)
    for y, t in ((-.36, 0), (.36, 0)): o = box((0, y, .80), (W_*2, .05, .05), None, 0, .012); wood(o, '#C98B55', '#8E5733', 0, y)
    def cloth(at, w, h, turn, sag):
        u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 40)); d = sag*(1-u**2)+.008*np.sin(u*9+v*3); P = np.c_[(u*w).ravel(), (d if turn else v*h).ravel(), (v*h if turn else -d).ravel()]+np.array(at); i = (np.arange(39)[:, None]*60+np.arange(59)).ravel(); c = mixc(np.repeat(L('#F0457E')[None], u.size, 0), L('#B81F5C'), np.clip(.35*np.abs(u.ravel())**4+.35*(v.ravel() < -.86)+.35*(v.ravel() > .86)+.25*vnoise(u.ravel()*6, v.ravel()*6, 4), 0, 1)); o = mesh('box', P, np.c_[i, i+1, i+61, i+60], c, tinted(.75, 0, .02, 'canvas')); o.modifiers.new('s', 'SOLIDIFY').thickness = .022; PARTS.setdefault('box', dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o)
    cloth((0, .40, 1.72), W_+.05, .20, True, .05); cloth((0, 0, .84), W_-.02, .40, False, .09); P = star4(.17, .38); o = puff('box', [P], .012, .02, None, vox=.006, at=(0, .425-.02, 1.72)); col(o, '#FFD450', '#F2AA2A')
    group(['box'], (0, 0, 0), (0, 0, -26), 1.0); his('Trumpet', (1.02, -.30, .02), .34, 20)
def globe():
    """A globe standing in the grass, and a paper plane on its way round it."""
    R = .74; c0 = np.array([0, 0, 1.24]); lathe('g', [(.004, -.1), (.46, -.1), (.48, .02), (.44, .07), (.12, .13), (.06, .22), (.05, .36), (.004, .37)], GOLD(), 72); o = ball('g', tuple(c0), R, None, 340)
    land = lambda x, y, z: vnoise(np.arctan2(y, x)*1.55+3.4, z/R*1.9+.3, 6)+.45*vnoise(np.arctan2(y, x)*4.1, z/R*5, 8)+.2*vnoise(np.arctan2(y, x)*9, z/R*11, 3)
    paintby(o, lambda x, y, z: (lambda q: mixc(mixc(mixc(np.repeat(L('#2C9BEA')[None], len(x), 0), L('#1466C4'), .6*ss(.2, -.9, (z-c0[2])/R)), mixc(np.repeat(L('#5CCB63')[None], len(x), 0), L('#F2D06A'), ss(.18, .42, q)), ss(.02, .045, q)), L('#FFFFFF'), ss(.86, .90, np.abs(z-c0[2])/R)))(land(x-c0[0], y-c0[1], z-c0[2])))
    tilt = math.radians(-20); A = np.linspace(.06, math.pi-.06, 40); q = [Vector((math.sin(a)*(R+.095), 0, math.cos(a)*(R+.095))) for a in A]; M = Matrix.Rotation(tilt, 3, 'Y'); tube('g', [tuple(c0+np.array(M@v)) for v in q], .042, GOLD()); [ball('g', tuple(c0+np.array(M@Vector((0, 0, t*(R+.06))))), .055, GOLD(), 20) for t in (-1, 1)]
    b = c0+np.array(M@q[-1]); tube('g', [tuple(b), (b[0]*.55, 0, b[2]-.045), (0, 0, .34)], .042, GOLD())
    # the plane, and the thread of its flight
    T = np.linspace(-2.5, .55, 60); f = [(math.sin(t)*1.22, -math.cos(t)*1.05-.02, 1.55+.42*math.sin(t*1.1+.5)) for t in T]; [ball('dots', p, .017, mat('#FFFFFF', .6, .1, name='thread'), 10) for p in f[14:54:3]]
    V = np.array([(0, 0, 0), (-.95, .40, .06), (-.95, .05, 0), (-.95, -.05, 0), (-.95, -.40, .06), (-.92, 0, -.24)])*.60; F = [(0, 2, 1), (0, 4, 3), (0, 5, 2), (0, 3, 5)]; me = D.meshes.new('plane'); me.from_pydata([tuple(v) for v in V], [], F); o = D.objects.new('plane', me); add(o, 'plane'); o.modifiers.new('s', 'SOLIDIFY').thickness = .008; me.materials.append(mat('#FFFDF8', .6, .1, name='paper')); o.location = (.86, -.92, 1.98); o.rotation_euler = (math.radians(24), math.radians(-20), math.radians(24))
def schoolhouse(at, s=1., lit=False):
    w, d, h = 3.4, 3.0, 2.0
    for i in range(12): o = box((0, 0, .09+i*h/12), (w, d, h/12+.012), None, 0, .014); col(o, '#E4544B', '#B93440', '#F27D68')
    # gable, roof, porch, bell tower
    g = np.array([(-w/2, 0), (w/2, 0), (0, 1.35)]); o = puff('sc', [np.concatenate([np.linspace(g[i], g[(i+1) % 3], 30, endpoint=False) for i in range(3)])], d/2, .02, None, vox=.05, at=(0, 0, h)); col(o, '#E4544B', '#D0444A')
    for sg in (-1, 1): o = box((sg*.98, 0, h+.64), (2.36, d+.5, .12), None, 0, .03, tilt=(0, sg*38.5)); paintby(o, lambda x, y, z: mixc(np.repeat(L('#6A5BC8')[None], len(x), 0), L('#4A3C9E'), np.clip(.5+.5*np.sin(z*38)+.5*vnoise(x*9, y*9, 3), 0, 1)))
    white = '#FFF6EA'; bz = h+1.15; o = box((0, -.55, bz+.35), (.78, .78, 1.0), None, 0, .02); col(o, white, '#E2CFD6'); [box((x, y-.55, bz+1.05), (.09, .09, .62), mat(white, .6, .1), 0, .01) for x in (-.32, .32) for y in (-.32, .32)]; box((0, -.55, bz+1.38), (.92, .92, .09), mat(white, .6, .1)); lathe('sc', [(.70, 0), (.04, .72), (.004, .74)], shiny('#5C4DB8', .6, .1), 4, (0, -.55, bz+1.42)).rotation_euler = (0, 0, math.pi/4); lathe('sc', [(.23, 0), (.20, .05), (.13, .22), (.10, .33), (.004, .36)], GOLD(), 48, (0, -.55, bz+.88)); ball('sc', (0, -.55, bz+.86), .05, GOLD(), 16)
    yf = -d/2-.03; box((0, yf, .78), (.80, .07, 1.44), mat(white, .6, .1)); o = box((0, yf-.03, .74), (.62, .06, 1.30), None); col(o, '#3E7BE0', '#2A57B8'); ball('sc', (.20, yf-.08, .72), .035, GOLD(), 16); glass = D.materials.new('pane'); glass.use_nodes = True; b = glass.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb('#FFE19A' if lit else '#A9DCF4'), 1); b.inputs['Emission Color'].default_value = (*srgb('#FFC765' if lit else '#BFE6F7'), 1); b.inputs['Emission Strength'].default_value = 1.6 if lit else .25; b.inputs['Roughness'].default_value = .15
    for x in (-1.13, 1.13): box((x, yf, 1.12), (.72, .07, .98), mat(white, .6, .1)); box((x, yf-.025, 1.12), (.58, .05, .84), glass); box((x, yf-.055, 1.12), (.04, .03, .84), mat(white, .6, .1)); box((x, yf-.055, 1.12), (.58, .03, .04), mat(white, .6, .1)); box((x, yf-.06, .60), (.84, .16, .07), mat(white, .6, .1))
    o = puff('sc', [np.c_[np.cos(np.linspace(0, 6.283, 40, endpoint=False)), np.sin(np.linspace(0, 6.283, 40, endpoint=False))]*.30], .05, .05, mat(white, .6, .1), at=(0, yf, h+.62)); o = puff('sc', [star4(.20, .4)], .03, .05, mat('#F4BE3C', .4, .3), at=(0, yf-.06, h+.62))
    for i in range(2): o = box((0, yf-.22-i*.26, .06-i*.09), (1.3-.0*i, .30, .20), None); col(o, '#D8C6BC', '#A8949C')
    return group(['box', 'sc'], at, (0, 0, 22), s)
# name: what stands there, how far the camera is, how high it looks, the ink of its meadow, how tall the grass
FLOOR = lambda x, y: .05*vnoise(x*.6, y*.6, 2)*2-.02
W5 = lambda *q: dict(pl.HOURS['noon'], near=q)
WORLD = dict(dusk=W5('#1D2C66', '#33508E', '#5F7FC0', '#B9C6F2'), orange=W5('#B4562B', '#E07F3E', '#F8B063', '#FFE3A6'), yellow=W5('#A87C14', '#D8A524', '#F5D050', '#FFF3AE'), violet=W5('#5049B4', '#7D73E0', '#AEA5F7', '#E4DFFF'), sky=W5('#1F74B0', '#3FA3DC', '#80CBF2', '#D4F1FF'), green=W5('#1D6A40', '#379A48', '#84CB55', '#DDF08A'), rose=W5('#B4485A', '#E0707A', '#F8A7A0', '#FFE0D2'), peach=W5('#B4562B', '#E07F3E', '#F8B063', '#FFE3A6'), pink=W5('#B04E8C', '#DE7AB2', '#F8ABD1', '#FFE1EE'))
# name: what stands there, how far the camera is, how high it looks, the camera's own height, its world
SETS = dict(megaphone=(megaphone, 3.75, 1.06, 1.05, 'orange'), jackbox=(jackbox, 5.0, 1.52, 1.25, 'yellow'), suitcase=(suitcase, 4.15, 1.16, 1.1, 'violet'), magnifier=(magnifier, 4.3, 1.28, 1.1, 'sky'), cans=(cans, 3.9, 1.10, 1.05, 'green'), trifecta=(trifecta, 6.1, 1.42, 1.2, 'pink'), chair=(chair, 5.4, 1.62, 1.35, 'rose'), globe=(globe, 5.2, 1.70, 1.35, 'peach'), improv=(improv, 5.1, 1.36, 1.35, None), education=(education, 4.9, 1.38, 1.45, 'green'))
if __name__ == '__main__':
    n, out = sys.argv[1:3]; w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (450, 675); t0 = time.time(); fn, dist, aim, eye, hue = SETS[n]; pl.H.update(WORLD[hue or 'green']); pl.H.update(sun=('#FFF0DA', 3.4, (-5, -6, 7)), sky=('#D3DCFF', 1.0)); kit.SPP = 32; clear(); light('noon'); fn(); cy = -dist*1.25; sx = dict(chair=-1.05, globe=-1.0).get(n, 0.)   # these two stand to the right: their words are on the left
    if hue:
        N = 30000; y = cy+.9+(6-cy-.9)*pl.rng.random(N)**1.5; x = sx+pl.rng.uniform(-1, 1, N)*np.maximum(.9, (y-cy)*(.62 if w > h else .40)); sheet('gr', -9, 9, cy-.5, 9, 90, 90, FLOOR, lambda X, Y: ink(np.clip(.30+.4*vnoise(X, Y, 2), 0, 1), 'near')); clearing = 1-.55*np.exp(-(x/1.0)**2-((y+.75)/.7)**2); blades('g', x, y, FLOOR, .19*clearing, .0165); k = (pl.rng.random(N) < .0075) & ((np.abs(x) > .95) | (y > .9) | (y < -1.6)); flowers('fl', x[k], y[k], FLOOR, .17, .042)
    else: box((0, 1.75, 2), (9, .05, 5), mat('#5E0E30', .9, 0))
    shoot(out, w, h, (sx, cy, eye+.35), (sx, 0, aim), 32 if w < h else 40, int(os.environ.get('SPP', 28))); print(n, round(time.time()-t0, 1), 's')
