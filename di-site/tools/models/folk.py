# Improv, as things: wooden people playing the games Linda teaches, and what a player reaches for. All of it is made here, for this
# site ("the phases are things from some wins and they don't accurately depict improv", 2026-12-27), and none of it carries a word.
from real import *
PINK, SKY, GOLD, VIOLET, GREEN, ORANGE = '#E8447C', '#1FA9E0', '#EDB42B', '#7356D6', '#4FAE55', '#F0752A'       # the logo's people
N_ = lambda v: np.asarray(v, float)/np.linalg.norm(v)
def beech(seed=3): c, r = grain('#E6BD8C', '#C08C58', 512, 192, 7, seed); return skin(np.swapaxes(c, 0, 1), 'satin', .4, r.T, .004)
def shirt(colour, seed=1, stripes=None):
    """Painted wood: the grain shows through, and it has worn off at the ends."""
    c, r = grain('#E6BD8C', '#C08C58', 512, 192, 7, seed); c = np.swapaxes(c, 0, 1); r = r.T; h, w = r.shape; U, V = uv(w, h); p = lay(flat(colour, w, h), '#FFFFFF', np.clip(.10*fbm(U*5, V*3, seed), 0, 1)); p = p*(1-.10*np.clip(r, 0, 1))[..., None]
    if stripes: p = lay(p, stripes, ss(.40, .48, np.abs((V*6.5) % 1-.5)*2)*1.)
    return skin(lay(c, p, np.clip(ss(.012, .030, np.minimum(V, 1-V)+.012*fbm(U*7, V*20, seed+2)), 0, 1)), 'satin', .38, r, .003)
def egg(part, at, r, m, M=None, seg=30, n=2.):
    a = np.linspace(-math.pi/2, math.pi/2, 22)[:, None]; b = np.linspace(0, TAU, seg, endpoint=False)[None]; sp = lambda q: np.sign(q)*np.abs(q)**(2/n); P = np.stack([r[0]*np.cos(a)*np.cos(b), r[1]*np.cos(a)*np.sin(b), r[2]*sp(np.sin(a))*np.ones_like(b)], -1); return surf(part, (P if M is None else P@np.asarray(M).T)+np.asarray(at), m)
def limb(part, A, B, R, m, up=(0, 1, 0), thin=1., seg=22, bend=None):
    """A turned piece from A to B, its ends round. R: (how far along, how thick). thin: how flat, across `up`."""
    A, B = np.asarray(A, float), np.asarray(B, float); d = N_(B-A); up = np.asarray(up, float); up = up if np.linalg.norm(np.cross(d, up)) > .15 else np.array([1., 0, 0]); q = (1-np.cos(np.linspace(0, math.pi, 30)))/2; R = np.asarray(R, float); r = np.interp(q, R[:, 0], R[:, 1]); [r.__setitem__(slice(1, -1), (r[:-2]+2*r[1:-1]+r[2:])/4) for _ in range(3)]; L_ = np.linalg.norm(B-A); e = min(.5, .9*R[0, 1]/L_), min(.5, .9*R[-1, 1]/L_); r = r*np.sqrt(np.clip(1-np.clip((e[0]-q)/e[0], 0, 1)**2, 1e-5, 1))*np.sqrt(np.clip(1-np.clip((q-1+e[1])/e[1], 0, 1)**2, 1e-5, 1)); C = A+(B-A)*q[:, None]
    if bend is not None: C = C+np.asarray(bend)[None]*(4*q*(1-q))[:, None]
    return along(part, C, r, m, seg, None if thin == 1 else (lambda v, a: 1/np.sqrt(np.cos(a)**2+(np.sin(a)/thin)**2)*np.ones_like(v)), up)
def person(k, at, turn=0., colour=PINK, arms=((0, 0, -1), (0, 0, -1), (0, 0, -1), (0, 0, -1)), legs=((.10, 0, -1), (.02, 0, -1), (-.10, 0, -1), (-.02, 0, -1)), lean=(0, 0, 1), look=(0, 0), sit=None, s=1., split=True, stripes=None, glove=None, seed=1, palms=None, toes=((.25, -1), (-.25, -1))):
    """An artist's jointed figure, 1.75 tall, facing the camera (-y) before it is turned; +x is its own left. arms, legs: which way each length points: left upper, left lower, right upper, right lower.
    split: its head and arms are parts of their own (k, kh, kl+km the left arm, kr+ks the right). split='arms': both arms together (ka)."""
    w = math.radians(turn); Z = np.array([[math.cos(w), -math.sin(w), 0], [math.sin(w), math.cos(w), 0], [0, 0, 1]]); at = np.asarray(at, float); wood_, shade_ = beech(seed+3), skin('#4A2C1B', 'matte', .8); top = shirt(colour, seed, stripes); hand = skin(glove, 'satin', .5) if glove else wood_
    L4 = [N_(v) for v in legs]; A4 = [N_(v) for v in arms]; up = N_(lean); U, D_ = .40, .385; ank = [L4[0]*U+L4[1]*D_, L4[2]*U+L4[3]*D_]; hz = sit if sit is not None else max(-ank[0][2], -ank[1][2])+.075; hip = np.array([0, 0, hz]); G = lambda v: at+s*(Z@np.asarray(v, float)); W = lambda v: Z@np.asarray(v, float)
    chest = hip+up*.30; neck = hip+up*.555; side = N_(np.cross(up, (0, 1, 0))) if abs(up[1]) < .9 else np.array([1., 0, 0]); side = side if side[0] > 0 else -side; fwd = W(N_(np.cross(side, up))); B_ = np.c_[W(side), -fwd*np.sign(np.dot(fwd, W((0, -1, 0)))) if False else W((0, 1, 0)), W(up)]
    pts = {}
    # the middle: hips, a ball at the waist, the chest, the neck
    egg(k, G(hip+np.array([0, 0, .02])), (.135*s, .098*s, .085*s), wood_, B_, n=2.4); egg(k, G(hip+up*.125), (.062*s,)*3, shade_); limb(k, G(hip+up*.13), G(hip+up*.52), ((0, .098*s), (.22, .112*s), (.62, .158*s), (.86, .165*s), (1, .105*s)), top, W((0, 1, 0)), .62, 34); limb(k, G(hip+up*.49), G(neck+up*.05), ((0, .046*s), (1, .042*s)), wood_)
    # the legs
    for i, sg in enumerate((1, -1)):
        h = hip+np.array([sg*.082, 0, -.02]); kn = h+L4[i*2]*U; an = kn+L4[i*2+1]*D_; egg(k, G(h), (.056*s,)*3, shade_); limb(k, G(h+L4[i*2]*.03), G(kn-L4[i*2]*.03), ((0, .068*s), (.35, .072*s), (1, .046*s)), wood_); egg(k, G(kn), (.044*s,)*3, shade_); limb(k, G(kn+L4[i*2+1]*.025), G(an-L4[i*2+1]*.02), ((0, .048*s), (.30, .055*s), (1, .030*s)), wood_); egg(k, G(an), (.032*s,)*3, shade_)
        t = N_((*toes[i], 0)); heel = an+np.array([0, 0, -.045])-t*.045; limb(k, G(heel), G(heel+t*.215), ((0, .040*s), (.45, .050*s), (1, .036*s)), wood_, W((0, 0, 1)), .62)
    # the head: an egg, chin down, looking somewhere
    hk = k+'h' if split is True else k; hc = neck+up*.05; yaw, nod = (math.radians(v) for v in look); R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])@np.array([[1, 0, 0], [0, math.cos(nod), -math.sin(nod)], [0, math.sin(nod), math.cos(nod)]]); egg(hk, G(hc), (.038*s,)*3, shade_); a = np.linspace(-math.pi/2, math.pi/2, 26)[:, None]; b = np.linspace(0, TAU, 34, endpoint=False)[None]; z = np.sin(a); r = np.cos(a)*(1+.16*z); P = np.stack([.108*r*np.cos(b), .122*r*np.sin(b)-.012*(z < 0)*z, .150*z*np.ones_like(b)+.150], -1); B2 = np.c_[side, np.cross(up, side), up]; surf(hk, np.asarray(G((0, 0, 0)))+s*((P@R.T@B2.T+hc)@Z.T), wood_); pts[hk] = dict(p=G(hc).tolist()); pts['_top'+k] = G(hc+B2@R@np.array([0, 0, .27])); pts['_way'+k] = Z@B2@R
    # the arms
    for i, sg in enumerate((1, -1)):
        u_, f_ = (k+'lr'[i], k+'ms'[i]) if split is True else (k+'a', k+'a') if split else (k, k); sh = neck-up*.075+side*sg*.175; el = sh+A4[i*2]*.255; wr = el+A4[i*2+1]*.235; egg(u_, G(sh), (.050*s,)*3, shade_); limb(u_, G(sh+A4[i*2]*.02), G(el-A4[i*2]*.02), ((0, .050*s), (.4, .046*s), (1, .034*s)), top if stripes else wood_); egg(f_, G(el), (.035*s,)*3, shade_); limb(f_, G(el+A4[i*2+1]*.015), G(wr-A4[i*2+1]*.012), ((0, .036*s), (.35, .040*s), (1, .024*s)), top if stripes else wood_); egg(f_, G(wr), (.024*s,)*3, shade_)
        way = N_(palms[i][0]) if palms else A4[i*2+1]; pn = np.asarray(palms[i][1], float) if palms else np.cross(way, (0, 0, 1.)) if abs(way[2]) < .9 else np.array([0, 1., 0]); limb(f_, G(wr+way*.008), G(wr+way*.165), ((0, .024*s), (.45, .050*s), (.8, .044*s), (1, .026*s)), hand, W(pn), .40); th = N_(np.cross(way, pn))*(-sg); limb(f_, G(wr+way*.045+th*.030), G(wr+way*.100+th*.074), ((0, .017*s), (1, .013*s)), hand, W(pn), .8, 12); pts[u_] = dict(p=G(sh).tolist()); pts[f_] = dict(p=G(el).tolist()) if f_ != u_ else dict(p=G(neck-up*.075).tolist()); pts['_hand'+k+'lr'[i]] = G(wr+way*.10)
    pts[k] = dict(p=G((0, 0, hz if sit is not None else .05)).tolist(), a=W((0, 1, 0)).tolist()); return pts
real_ = lambda d: {k: v for k, v in d.items() if k[0] != '_'}
# ---- The three phases -------------------------------------------------------------------------------------------------
# ---- The pillars ------------------------------------------------------------------------------------------------------
def s_slips():
    """Spontaneity: slips in a hat. Pull one, and that is the scene."""
    r = .43; h = r*1.18; felt = lambda: skin(lay(flat('#211E2B', 256, 256), '#413C52', np.clip(.35+1.2*fbm(uv(256, 256)[0]*30, uv(256, 256)[1]*30, 3), 0, 1)), 'velvet', .8, fbm(uv(256, 256)[0]*60, uv(256, 256)[1]*60, 5), .004); z0 = .60; out = {}
    # a three-legged stool, turned
    c, rel = grain('#C98A52', '#8E5630', 512, 128, 5, 4); w_ = skin(c, 'satin', .42, rel, .006); turned('stool', [(.001, .52), (.36, .52), (.385, .535), (.39, .56), (.38, .585), (.36, .597), (.001, .600)], w_, 72, n=44); U, V = uv(512, 512); q = np.hypot(U-.5, V-.5)*2; disc('stool', .365, skin(lay(flat('#D79A60', 512, 512), '#8E5630', np.clip(.5+.5*np.sin((V*9+.6*fbm(U*2, V*5, 4))*TAU), 0, 1)*.7), 'satin', .4), .6005)
    for a in (90, 210, 330): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); limb('stool', (x*.20, y*.20, .53), (x*.36, y*.36, .0), ((0, .030), (.3, .042), (.55, .030), (.62, .040), (.70, .028), (1, .026)), beech(5))
    # the hat stands on its crown: outside, brim, band, and the lining you look down into
    turned('hat', [(.001, 0), (r*.9, 0), (r*.965, r*.03), (r*.93, h*.45), (r*.97, h*.86), (r*1.06, h*.95), (r*1.34, h*.985), (r*1.56, h*1.05), (r*1.60, h*1.075), (r*1.55, h*1.075), (r*1.30, h*1.015), (r*1.02, h*.985), (r*.94, h*.93)], felt(), 80, (0, 0, z0), n=84, wob=lambda v, u: 1+.028*np.cos(2*u)*ss(.45, .9, v)); U, V = uv(256, 32); turned('hat', [(r*.965, h*.62), (r*.975, h*.63), (r*.995, h*.86), (r*.985, h*.875)], skin(lay(flat('#C22A54', 256, 32), '#7D1434', np.clip(.4+.25*np.sin(V*60)+fbm(U*20, V*2, 3), 0, 1)), 'satin', .35), 72, (0, 0, z0))
    a = np.linspace(0, TAU, 60, endpoint=False); prof = np.array([(r*.955, h*.945), (r*.90, h*.80), (r*.86, h*.55), (r*.84, h*.30), (r*.5, h*.24), (.002, h*.235)]); U, V = uv(256, 128); surf('hat', np.stack([prof[:, :1]*np.cos(a), prof[:, :1]*np.sin(a), np.repeat(prof[:, 1:], 60, 1)+z0], -1), skin(lay(flat('#A81F47', 256, 128), '#5C0D28', np.clip(.35+.5*np.cos(U*TAU*18)*.5+.2*V, 0, 1)), 'satin', .4), face=(0, 0, 1))
    pl.rng = np.random.default_rng(4)
    for i, (x, y, lean, tw, tall, tint) in enumerate(((-.20, -.05, -20, 24, .56, '#FFF7E6'), (.02, .10, -4, -14, .66, '#FFE3EA'), (.21, -.02, 19, 12, .58, '#FFF7E6'), (-.06, -.17, -10, -30, .44, '#DDF1FB'), (.13, -.16, 12, 34, .42, '#FFF0C4'), (-.12, .13, -13, 8, .62, '#FFF7E6'))):
        s_, w = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 11), indexing='ij'); W_ = .085; U, V = uv(128, 256); pc = lay(flat(tint, 128, 256), '#C9B48C', np.clip(.10+.25*fbm(U*6, V*9, i)+.55*np.exp(-((V-.55)/.012)**2), 0, .7)); P = np.stack([w*W_, .045*np.sin(s_*3.0+i)*s_+.10*np.maximum(s_-.55, 0)+.014*np.abs(w), s_*tall-.06*np.maximum(s_-.55, 0)], -1)
        for off, f in ((0., (0, -1, 0)), (.007, (0, 1, 0))): surf('s%d' % i, P+np.array([0, off, 0]), skin(pc, 'matte', .8), round_=False, face=f)
        move('s%d' % i, (x, y, z0+h*.62), (0, lean, tw)); out['s%d' % i] = dict(p=[x, y, z0+h*.7])
    out['hat'] = dict(p=[0, 0, z0]); return out
def slab(part, at, size, m, soft=.012, tilt=(0, 0, 0), about=None):
    me = D.meshes.new('slab'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(soft, min(size)*.45), segments=3, profile=.6, affect='EDGES'); l = bm.loops.layers.uv.new('src'); big = max(size)
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); j = [i for i in range(3) if i != ax]
        for lo in f.loops: v = lo.vert.co; lo[l].uv = ((v[j[0]]/big+.5), (v[j[1]]/big+.5))
        f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new('slab', me); bpy.context.scene.collection.objects.link(o); M = Matrix.Translation(at)@Matrix.Rotation(math.radians(tilt[2]), 4, 'Z')@Matrix.Rotation(math.radians(tilt[1]), 4, 'Y')@Matrix.Rotation(math.radians(tilt[0]), 4, 'X'); me.transform(M); PARTS.setdefault(part, dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o); return o
def leather(a, b, seed=1): U, V = uv(512, 512); g = fbm(U*26, V*26, seed); return skin(lay(flat(a, 512, 512), b, np.clip(.35+.55*fbm(U*4, V*4, seed)+.5*g, 0, 1)), 'satin', .45, g, .006)
def s_trunk():
    """Experience: the costume trunk. Everything that was ever played is still in it."""
    X, Y, H_ = .62, .40, .56; t = .035; hide = leather('#2E6FB7', '#173E78', 2); slat = skin(grain('#C98A52', '#8E5630', 512, 128, 4, 6)[0], 'satin', .42); br = BRASS('#E8B23A'); U, V = uv(256, 256); star = np.zeros((256, 256))
    silk = skin(lay(flat('#F3E3C4', 256, 256), '#D79B7A', ss(.30, .36, np.abs((U*9 % 1)-.5))*.8), 'satin', .5); out = {}
    for y in (-Y, Y): slab('box', (0, y, H_/2+.04), (2*X, t, H_), hide)
    for x in (-X, X): slab('box', (x, 0, H_/2+.04), (t, 2*Y, H_), hide); slab('box', (x*.965, 0, H_/2+.06), (.012, 2*Y-.05, H_-.06), silk, .002)
    slab('box', (0, Y-.03, H_/2+.06), (2*X-.06, .012, H_-.06), silk, .002); slab('box', (0, 0, .05), (2*X, 2*Y, .04), hide); slab('box', (0, 0, .30), (2*X-.05, 2*Y-.05, .02), silk, .002)
    for z in (.075, .555): slab('box', (0, -Y-.024, z), (2*X+.03, .030, .075), slat, .010); [slab('box', (sg*(X+.024), 0, z), (.030, 2*Y+.03, .075), slat, .010) for sg in (-1, 1)]
    for x in (-.34, .34): slab('box', (x, -Y-.026, .315), (.085, .030, .45), slat, .010)
    for sx in (-1, 1):
        for z in (.075, .555): slab('box', (sx*(X-.035), -Y-.045, z), (.115, .018, .10), br, .008); slab('box', (sx*(X+.045), -Y+.035, z), (.018, .115, .10), br, .008)
    slab('box', (0, -Y-.040, .50), (.15, .026, .15), br, .012); turned('box', [(.001, -.012), (.026, -.012), (.030, 0), (.026, .012), (.001, .012)], skin('#5B3A12', 'matte', .7), 24); move_last('box', (0, -Y-.058, .49), (90, 0, 0)); [egg('box', (sx*(X-.07), sy*(Y-.07), .025), (.035, .035, .035), skin('#2B211E', 'gloss', .4)) for sx in (-1, 1) for sy in (-1, 1)]
    # the lid, bowed, thrown open on its hinge at the back
    n = 40; th = np.linspace(0, math.pi, n); arc = lambda k, z: np.c_[np.cos(th)*(Y+k), np.sin(th)*(.17+k)+z]; w = np.linspace(-1, 1, 24)
    def shell(k, m, x0, x1, f, lay_=1.): q = arc(k, 0); P = np.stack([np.repeat(np.linspace(x0, x1, 24)[:, None], n, 1), np.repeat(q[None, :, 0], 24, 0), np.repeat(q[None, :, 1], 24, 0)], -1); return surf('lid', P, m, round_=False, face=f)
    shell(.018, hide, -X-.018, X+.018, (0, 0, 1)); shell(-.012, silk, -X+.02, X-.02, (0, 0, -1))
    for sx in (-1, 1): q = np.concatenate([arc(.018, 0), arc(-.012, 0)[::-1]]); k = np.linspace(0, 1, 9)[:, None, None]; c = np.array([[0, .0]]); P = np.concatenate([np.full((9, n, 1), sx*(X+.012)), (arc(.018, 0)[None]*(k)+np.array([[[0, 0.]]])*(1-k))], 2); surf('lid', P, hide, round_=False, face=(sx, 0, 0)); surf('lid', P-np.array([sx*.03, 0, 0]), silk, round_=False, face=(-sx, 0, 0))
    for x in (-X+.045, -.34, .34, X-.045): shell(.045, slat if abs(x) < .5 else br, x-.042, x+.042, (0, 0, 1))
    slab('lid', (0, -Y-.006, .0), (2*X+.05, .040, .050), slat, .010); move('lid', (0, 0, .60), (-104, 0, 0), about=(0, Y, 0)); out['lid'] = dict(p=[0, Y, .60], a=[1, 0, 0])
    # what is in it: a crown, a scarf over the side, a mask, two juggling balls
    U, V = uv(512, 128); a = np.linspace(0, TAU, 160, endpoint=False); pk = .5+.5*np.cos(a*5+1.2); r0 = .215; P = np.stack([np.stack([(r0+.035*v*pk)*np.cos(a), (r0+.035*v*pk)*np.sin(a), v*(.10+.17*pk**1.6)], -1) for v in np.linspace(0, 1, 12)]); cr = BRASS('#F2C24A'); surf('c0', P, cr); surf('c0', P*np.array([.965, .965, 1]), cr, face=None); turned('c0', [(r0-.012, -.012), (r0+.018, -.012), (r0+.022, .0), (r0+.022, .038), (r0+.012, .046), (r0-.012, .046)], cr, 80)
    for i in range(5): b = (i*TAU-1.2)/5; egg('c0', ((r0+.040)*math.cos(b), (r0+.040)*math.sin(b), .285), (.030,)*3, cr, seg=16); egg('c0', ((r0+.024)*math.cos(b+.62), (r0+.024)*math.sin(b+.62), .020), (.022, .022, .022), skin((PINK, '#1E8F6E', PINK, SKY, '#1E8F6E')[i], 'candy', .1), seg=16)
    move('c0', (-.20, .0, .60), (24, -10, 12)); out['c0'] = dict(p=[-.20, 0, .72])
    for i, (x, y, z, c) in enumerate(((.16, .14, .60, '#D8283C'), (.36, .08, .58, GOLD))): U, V = uv(256, 128); egg('c%d' % (i+1), (x, y, z), (.115,)*3, skin(lay(flat(c, 256, 128), '#FFF6E2', (((U*4) % 1) < .5)*1.), 'satin', .45), Matrix.Rotation(.5+i, 3, 'X'), 36); out['c%d' % (i+1)] = dict(p=[x, y, z])
    s_, w = np.meshgrid(np.linspace(0, 1, 90), np.linspace(-1, 1, 15), indexing='ij'); path = curve([(.27, .10, .50), (.29, -.12, .66), (.29, -.34, .665), (.30, -.475, .60), (.31, -.500, .40), (.325, -.505, .18)], 90); U, V = uv(128, 512); knit = lay(lay(flat('#F4EFE2', 128, 512), '#E8447C', ((V*7 % 1) < .5)*1.), '#5C1030', np.clip(.12*np.sin(V*512*.7)+.10*np.sin(U*128*.8), 0, 1)); wv = .012*np.sin(w*7+s_*9)
    for off, f in ((.012, (0, -1, .4)), (0, (0, 1, -.4))): nrm = np.gradient(path, axis=0); nn = np.c_[0*nrm[:, 0], nrm[:, 2], -nrm[:, 1]]; nn /= np.linalg.norm(nn, axis=1)[:, None]; surf('scarf', path[:, None]+np.stack([w*.095, 0*w, 0*w], -1)+nn[:, None]*(off+wv[..., None]), skin(knit, 'matte', .85), round_=False, face=f)
    out['scarf'] = dict(p=[.29, -.4, .64]); move(list(PARTS), rot=(0, 0, 16)); q = math.radians(16); R = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]]); return {k: {a: (R@np.array(v)).tolist() for a, v in d.items()} for k, d in out.items()}
def s_mime():
    """Sensory perception: a mime finds the wall, and then so do you."""
    p = person('a', (0, .12, 0), -20, '#F7F3EA', ((.55, -.62, .10), (-.05, -.66, .95), (-.55, -.62, -.12), (.02, -.80, .62)), ((.26, -.10, -1), (.06, .16, -1), (-.24, .16, -1), (-.06, .28, -1)), (.02, -.10, 1), (6, 0), stripes='#23202B', glove='#FBF8F0', seed=3, palms=(((-.10, 0, 1), (0, 1, 0)), ((.12, 0, 1), (0, 1, 0)))); out = real_(p); t, W = p['_topa'], p['_waya']; U, V = uv(128, 128); m = skin(lay(flat('#D2243F', 128, 128), '#7E0F24', np.clip(.3+.8*fbm(U*20, V*20, 2), 0, 1)), 'velvet', .8)
    turned('ah', [(.112, -.020), (.128, -.012), (.170, .020), (.172, .040), (.130, .066), (.05, .078), (.012, .080), (.010, .100), (.001, .102)], m, 48, n=50); o = PARTS['ah']['obs'][-1]; M = Matrix((W@np.array(Matrix.Rotation(math.radians(-13), 3, 'Y'))).tolist()).to_4x4(); M.translation = Vector(t-W@np.array([.018, 0, .062])); o.data.transform(M)
    limb('a', *(np.array(p['ah']['p'])+np.array(v) for v in ((-.055, -.02, -.012), (.055, -.03, -.012))), ((0, .034), (1, .034)), skin('#D2243F', 'satin', .5))
    hand = [np.array(p['_handal']), np.array(p['_handar'])]; w = math.radians(-20); n = np.array([math.sin(w), -math.cos(w), 0]); c = (hand[0]+hand[1])/2; c = np.array([c[0], c[1], 0])+n*.040; g = lambda x, z: c+np.array([math.cos(w), math.sin(w), 0])*x+np.array([0, 0, z]); X, z0, z1 = .66, .06, 1.98; gl_ = lambda: skin('#EAF7FF', 'glass', .03); u, v = np.meshgrid(np.linspace(-X, X, 6), np.linspace(z0, z1, 8)); surf('glasspane', np.stack([[g(a, b) for a, b in zip(r, q)] for r, q in zip(u, v)]), gl_(), round_=False, face=tuple(n)); e = [g(-X, z0), g(X, z0), g(X, z1), g(-X, z1)]
    for i in range(4): along('glassedge', np.linspace(e[i], e[(i+1) % 4], 12), .016, gl_(), 12, up=tuple(n+np.array([.01, 0, 0])))
    return out
def s_masks():
    """Communication: the two masks. They have never needed a word."""
    out = {}; n = (150, 190); gold = BRASS('#E9B63C')
    for k, x, tilt, base, deep_, glad in (('glad', -.45, 9, '#FBF1DD', '#D9B98C', True), ('sad', .47, -9, '#D8405F', '#7E1431', False)):
        u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1])); G = lambda cx, cy, sx, sy: np.exp(-((u-cx)/sx)**2-((v-cy)/sy)**2); half = .40*(1-.30*np.clip(-v, 0, 1)**2.2)*np.sqrt(np.clip(1-np.abs(v)**2.6*.985, 0, 1)); X = u*half; Z_ = v*.54
        y = .235*np.sqrt(np.clip(1-np.abs(u)**2.5, 0, 1))*np.sqrt(np.clip(1-np.abs(v)**3.2*.9, 0, 1)); y += .115*G(0, -.06, .13, .22)*(1 if True else 0)+.030*G(0, .18, .10, .22)
        cheek = .055*(G(-.46, -.16, .22, .18)+G(.46, -.16, .22, .18)) if glad else -.012*(G(-.45, -.22, .2, .25)+G(.45, -.22, .2, .25)); y += cheek; sg = 1 if glad else -1
        brow = lambda s: .34+sg*.10*(1-((s*u-.40)/.30)**2) if glad else .36-.26*(s*u-.12)
        for s in (-1, 1): y += .036*np.exp(-((v-(brow(s)+.10))/.065)**2)*(s*u > .06)*(s*u < .80)*ss(.06, .16, s*u)*ss(.80, .66, s*u)
        # the holes: eyes and mouth, sunk and dark, each with a gilded rim
        eye = lambda s: (lambda a: (s*(.40+.205*np.cos(a)), .16+(.085*np.sin(a)-.105*np.cos(a)**2*1+.05 if glad else .080*np.sin(a)-.11*np.cos(a))))(np.linspace(0, TAU, 80, endpoint=False))
        a = np.linspace(0, TAU, 160, endpoint=False); ca, sa = np.cos(a), np.sin(a); mouth = (.46*ca, -.40+(.16*ca**2+np.where(sa < 0, .235*sa*np.sqrt(np.clip(1-.2*ca**2, 0, 1)), .035*sa)) if glad else -.56+(-.17*ca**2+np.where(sa > 0, .235*sa, .035*sa)))
        S_ = 1024; im = Image.new('L', (S_, S_), 0); d_ = ImageDraw.Draw(im); [d_.polygon([((a_+1)/2*S_, (1-b_)/2*S_) for a_, b_ in zip(*q)], fill=255) for q in (eye(-1), eye(1), mouth)]; hole = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), float)[::-1]/255; h_ = hole[np.clip(((v+1)/2*S_).astype(int), 0, S_-1), np.clip(((u+1)/2*S_).astype(int), 0, S_-1)]; y0 = y.copy(); y = y-h_*.10
        U, V = uv(S_, S_); c = lay(flat(base, S_, S_), deep_, np.clip(.12+.45*fbm(U*4, V*4, 5)+.5*np.clip(np.hypot(U-.5, V-.5)*2-.75, 0, 1), 0, 1)); g2 = lambda cx, cy, r: np.exp(-(((U*2-1)-cx)**2+((V*2-1)-cy)**2)/r**2); c = lay(c, '#E8648A' if glad else '#5E0D26', np.clip(.55*(g2(-.50, -.14, .20)+g2(.50, -.14, .20)), 0, .6)); crack = np.abs(fbm(U*9, V*9, 8)) < .006; c = lay(c, '#8A6A4A', crack*.35); c = lay(c, '#0D0910', np.clip(hole*1.1, 0, 1)); P = np.stack([X, -y, Z_], -1); W_ = lambda q: (lambda M: q@np.array(M).T)(Matrix.Rotation(math.radians(tilt), 3, 'Y')@Matrix.Rotation(math.radians(-8), 3, 'X')); at = np.array([x, -.10 if glad else .10, 1.13 if glad else 1.01]); Q = W_(P)+at
        surf(k, Q, skin(c.astype(float), 'gloss', .35), round_=False, face=(0, -1, 0)); surf(k, W_(P+np.array([0, .035, 0])*1.)+at, skin('#3A2A24', 'matte', .9), round_=False, face=(0, 1, 0))
        from scipy.ndimage import map_coordinates as mc; at_ = lambda pu, pv: np.stack([mc(q, [(np.asarray(pv)+1)/2*(n[1]-1), (np.asarray(pu)+1)/2*(n[0]-1)], order=1, mode='nearest') for q in (X, -y0, Z_)], -1)
        for q in (eye(-1), eye(1), mouth): R = at_(*q); R = np.concatenate([R, R[:1]]); along(k, W_(R+np.array([0, -.002, 0]))+at, .0115, gold, 10, up=(0, 1, 0))
        a = np.linspace(0, TAU, 170); ex, ez = np.sign(np.cos(a))*np.abs(np.cos(a))**.95*.999, np.sin(a)*.999; hv = .40*(1-.30*np.clip(-ez, 0, 1)**2.2)*np.sqrt(np.clip(1-np.abs(ez)**2.6*.985, 0, 1)); hv = np.where(np.abs(ez) > .995, hv, hv); R = np.stack([np.sign(np.cos(a))*hv, 0*a-.012, ez*.54], -1); R = R[np.r_[True, np.linalg.norm(np.diff(R, axis=0), axis=1) > 1e-4]]; along(k, W_(R)+at, .016, gold, 10, up=(0, 1, 0))
        # each on its own turned stand
        z = at[2]-.50; wd, wr = grain('#8A5230', '#5B3019', 512, 128, 5, 3); turned('stands', [(.001, 0), (.235, 0), (.25, .018), (.245, .045), (.19, .065), (.10, .085), (.05, .115), (.034, .16), (.030, .30), (.042, .33), (.030, .36), (.026, z), (.036, z+.02), (.020, z+.10), (.001, z+.11)], skin(wd, 'satin', .42, wr, .006), 56, (x*1.02, at[1]+.10, 0), n=80); out[k] = dict(p=(at+np.array([0, .06, -.42])).tolist())
    return out
# ---- The light that is left on ----------------------------------------------------------------------------------------
def s_ghost():
    """A ghost light: the one lamp a theatre leaves burning on its empty stage, for whoever is first back."""
    iron = lambda: skin(lay(flat('#24222C', 256, 256), '#4A4656', np.clip(.25+.9*fbm(uv(256, 256)[0]*20, uv(256, 256)[1]*20, 2), 0, 1)), 'gloss', .4); br = BRASS('#E0A63A'); turned('stand', [(.001, 0), (.36, 0), (.375, .014), (.37, .040), (.29, .062), (.12, .082), (.060, .115), (.042, .165), (.026, .19)], iron(), 72, n=50); turned('stand', [(.022, .18), (.022, 1.30)], br, 28); [turned('stand', [(.022, z-.03), (.036, z-.016), (.040, z), (.036, z+.016), (.022, z+.03)], br, 32) for z in (.30, .78, 1.22)]
    b = bulb((0, 0, 0), .80); drop = PARTS['lampfoot']['obs'].pop(0); D.objects.remove(drop); move(['lampfoot', 'glassbulb', 'glow'], (0, 0, 1.16)); b['glow'] = (0, 0, b['glow'][2]+1.16)
    for i in range(8): a = i*TAU/8; along('cage', curve([(.10*math.cos(a), .10*math.sin(a), 1.44), (.22*math.cos(a), .22*math.sin(a), 1.62), (.285*math.cos(a), .285*math.sin(a), 1.86), (.24*math.cos(a), .24*math.sin(a), 2.10), (.11*math.cos(a), .11*math.sin(a), 2.235), (.012*math.cos(a), .012*math.sin(a), 2.26)], 34), .0085, iron(), 8, up=(math.sin(a), -math.cos(a), .01))
    for z, r in ((1.62, .222), (1.86, .288), (2.10, .242)): q = np.linspace(0, TAU, 60); along('cage', np.c_[r*np.cos(q), r*np.sin(q), 0*q+z], .0085, iron(), 8, up=(0, 0, 1))
    turned('cage', [(.001, 2.245), (.032, 2.25), (.036, 2.27), (.020, 2.285), (.001, 2.29)], br, 24); q = np.linspace(0, TAU, 40); along('cage', np.c_[.045*np.cos(q), 0*q, 2.33+.045*np.sin(q)], .009, br, 10, up=(0, 1, 0)); return dict(glow=b['glow'] and dict(p=list(b['glow'])), cage=dict(p=[0, 0, 1.44]))
# ---- The class itself ------------------------------------------------------------------------------------------------
def cutout(name, wide, far, deeper=1.5):
    """People from a photograph of the class, cut out on card (cut.py) and stood up in the grass; whoever stood further back stands further back (2026-12-27: "just cut out photos from the actual classes to put in there like it's a cut out in the grass"). One part a piece, so each can rock on its own feet."""
    from mathutils.geometry import tessellate_polygon; W = os.environ.get('CUTS', os.environ.get('WORK', '/tmp/live')); c = json.load(open(f'{W}/cut-{name}.json')); high = wide*c['h']/c['w']; m = skin('#FFFFFF', 'photo', .8); out = {}; t = .034
    for i, q in enumerate(c['pieces']):
        foot = (1-q['box'][3])*high; y = foot*deeper; s = (far+y)/far; yaw = math.radians((6, -5, 4, -6)[i % 4]) if len(c['pieces']) > 1 else 0; cx = (q['box'][0]+q['box'][2])/2-.5; loops = [np.array(g['p']) for g in q['polys']]; loops = [loops[0]]+[g for g in loops[1:]]; uvs = np.concatenate(loops); n = len(uvs); X = (uvs[:, 0]-.5-cx)*wide*s; Z = ((1-uvs[:, 1])*high-foot)*s-.06; tri = np.array(tessellate_polygon([[Vector((*v, 0)) for v in g] for g in loops])); A, B, C = (uvs[tri[:, k]] for k in range(3)); flip_ = (B-A)[:, 0]*(C-A)[:, 1]-(B-A)[:, 1]*(C-A)[:, 0] > 0; tri[flip_] = tri[flip_][:, ::-1]
        P = np.concatenate([np.c_[X, 0*X-t/2, Z], np.c_[X, 0*X+t/2, Z]]); F = [tuple(f) for f in tri]+[tuple(f[::-1]+n) for f in tri]; o0 = 0; white = (.0012, .9988); U = [tuple((uvs[j][0], 1-uvs[j][1]) for j in f) for f in tri]+[(white,)*3]*len(tri)
        for g in loops:
            k = len(g); area = np.sum(g[:, 0]*np.roll(g[:, 1], -1)-np.roll(g[:, 0], -1)*g[:, 1])
            for j in range(k): a, b = o0+j, o0+(j+1) % k; F.append((a, a+n, b+n, b) if area > 0 else (b, b+n, a+n, a)); U.append((white,)*4)
            o0 += k
        w = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]); at = np.array([cx*wide*s, y, 0]); me = D.meshes.new('card'); me.from_pydata((P@w.T+at).tolist(), [], F); l = me.uv_layers.new(name='src'); l.data.foreach_set('uv', np.array([q_ for f in U for q_ in f], np.float32).ravel()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); o = D.objects.new('card', me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(f'k{i}', dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o); out[f'k{i}'] = dict(p=at.round(4).tolist())
    return out
# ---- The stars --------------------------------------------------------------------------------------------------------
def s_stars():
    """Five stars out of the scenery store: folded brass, on their cords."""
    out = {}
    for i, (x, z, r) in enumerate(((-2.02, 1.34, .40), (-1.04, .86, .46), (0, 1.16, .56), (1.04, .80, .46), (2.02, 1.40, .40))):
        a = math.pi/2+np.arange(10)*TAU/10; R = np.where(np.arange(10) % 2 == 0, r, r*.46); V = [(x+q*math.cos(b), 0, z+q*math.sin(b)) for q, b in zip(R, a)]+[(x, -r*.30, z), (x, r*.30, z)]; me = D.meshes.new('star'); me.from_pydata(V, [], [f for j in range(10) for f in ((10, j, (j+1) % 10), (11, (j+1) % 10, j))]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.010, segments=2, profile=.5, affect='EDGES'); bm.to_mesh(me); bm.free(); me.uv_layers.new(name='src'); me.materials.append(BRASS('#F4BE45')); me.polygons.foreach_set('use_smooth', np.zeros(len(me.polygons), bool)); o = D.objects.new('star', me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(f's{i}', dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o)
        q = np.linspace(0, TAU, 24); along(f's{i}', np.c_[x+.030*np.cos(q), 0*q, z+r+.022+.030*np.sin(q)], .007, BRASS('#F4BE45'), 8, up=(0, 1, 0)); limb(f's{i}', (x, 0, z+r+.045), (x, 0, 4.2), ((0, .0065), (1, .0065)), skin('#E9D9B8', 'matte', .8), seg=8); out[f's{i}'] = dict(p=[x, 0, 4.2], a=[x, 0, z])
    return out
