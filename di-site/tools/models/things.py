# The things themselves, each about two units across, facing the camera (-Y). Their colours are the logo's.
import math, numpy as np, re, sys, os
from kit import *

def paintby(o, fn):
    """Colour a mesh point by point: fn(x,y,z arrays in the world) -> n x 3 linear colours."""
    bpy.context.view_layer.update(); me = o.data; v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); w = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
    c = np.clip(fn(*w.T), 0, 1); a = me.attributes.get('tint') or me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].ravel().astype(np.float32))
    n = 'tinted'; m = D.materials.get(n)
    if not m:
        m = mat('#ffffff', name=n); t = m.node_tree; q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'tint'; t.links.new(q.outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
    me.materials.clear(); me.materials.append(m); return o
L = lambda h: np.array(srgb(h)); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mixc = lambda a, b, t: a*(1-t[:, None])+b*t[:, None]

def butterfly():
    up = smoothpoly([(.05, .10), (.16, .34), (.40, .72), (.74, .98), (1.06, .98), (1.16, .72), (1.05, .36), (.80, .06), (.46, -.04), (.16, .0)])
    lo = smoothpoly([(.05, .02), (.36, .00), (.70, -.06), (.90, -.30), (.88, -.62), (.68, -.86), (.44, -.86), (.27, -.60), (.13, -.26)])
    vein = lambda ang, w: np.minimum.reduce([np.abs(ang-a) for a in w])
    def upc(x, y, z):
        x = np.abs(x); r = np.hypot(x-.05, z-.04); a = np.arctan2(z-.04, x-.05); T = cKDTree(up); d, _ = T.query(np.c_[x, z])
        c = mixc(L('#F24FC4'), L('#D733E6'), ss(.25, 1.1, r)); c = mixc(c, L('#FF9BD2'), .75*ss(.42, .05, r)); c = mixc(c, L('#8A22C9'), .85*ss(.12, .02, d)*ss(.2, .5, r))
        c = mixc(c, L('#A528D6'), .55*ss(.030, .010, vein(a, (.28, .52, .74, .96))*r)*ss(.25, .4, r)*ss(.02, .10, d))
        for cx, cz, R in ((.84, .66, .155),): q = np.hypot(x-cx, z-cz); c = mixc(c, L('#7A1FC0'), ss(R+.05, R+.02, q)); c = mixc(c, L('#F7C02B'), ss(R+.005, R-.02, q)); c = mixc(c, L('#FFE48A'), ss(R*.5, R*.25, np.hypot(x-cx+.03, z-cz-.04)))
        for cx, cz, R in ((1.045, .40, .040), (1.075, .52, .034), (.93, .25, .040)): c = mixc(c, L('#FFE9A8'), ss(R, R-.018, np.hypot(x-cx, z-cz)))
        return c
    def loc(x, y, z):
        x = np.abs(x); r = np.hypot(x-.05, z-.0); a = np.arctan2(z, x-.05); T = cKDTree(lo); d, _ = T.query(np.c_[x, z])
        c = mixc(L('#FFA9CF'), L('#F2689F'), ss(.2, 1., r)); c = mixc(c, L('#C93A9C'), .8*ss(.11, .02, d)*ss(.2, .5, r)); c = mixc(c, L('#D9508F'), .5*ss(.028, .010, vein(a, (-.35, -.62, -.9))*r)*ss(.25, .4, r)*ss(.02, .1, d))
        for cx, cz, R in ((.62, -.52, .115),): q = np.hypot(x-cx, z-cz); c = mixc(c, L('#C2338F'), ss(R+.045, R+.02, q)); c = mixc(c, L('#18B2F2'), ss(R+.005, R-.02, q)); c = mixc(c, L('#A6E6FF'), ss(R*.5, R*.2, np.hypot(x-cx+.02, z-cz-.03)))
        return c
    for s, n in ((1, 'wingR'), (-1, 'wingL')):
        for P, f, y in ((up, upc, -.03), (lo, loc, .03)):
            Q = np.c_[P[:, 0]*s, P[:, 1]]; paintby(puff(n, [Q], .085, .24, None, at=(0, y, .02), bow=lambda x, z: -.10*np.abs(x)**1.5), f)
        pivot(n, (0, 0, 0))
    b = mat('#4A3357', .5, .3); g = mat('yellow', .35, .4)
    ball('body', (0, -.05, .24), (.125, .125, .13), b); ball('body', (0, -.03, -.02), (.115, .12, .20), b); ball('body', (0, -.02, -.33), (.095, .10, .24), b)
    paintby(PARTS['body']['obs'][-1], lambda x, y, z: mixc(np.repeat(L('#4A3357')[None], len(x), 0), L('#8E6AA8'), ss(.3, .9, np.sin(z*46)*.5+.5)*.8))
    for s in (1, -1):
        tube('body', [(s*.04, -.07, .33), (s*.10, -.10, .52), (s*.22, -.12, .72), (s*.36, -.10, .84)], .019, b); ball('body', (s*.37, -.10, .85), .052, g, 24)
        ball('body', (s*.055, -.155, .275), .026, mat('#ffffff', .2, .6), 16); ball('body', (s*.057, -.177, .277), .014, mat('#1B1420', .2, .6), 12)

def caterpillar():
    G, Y = ('#39C862', '#1C9A49', '#A6EE72'), ('#F8C633', '#E2941A', '#FFEB92'); P = [(-.72, .17, .345)]+[(-.30+i*.315, -.075+.17*math.sin(i*1.02+.35)**2, .275-.017*i) for i in range(5)]
    for i, (x, z, r) in enumerate(P):
        a, b, h = (G, Y)[i % 2]; o = ball('s%d' % i, (x, 0, z), (r*(.90 if i else 1), r, r), None, 72)
        def f(X, Yy, Z, x=x, z=z, r=r, a=a, b=b, h=h, i=i):
            c = np.repeat(L(a)[None], len(X), 0); u = (Z-z)/r; c = mixc(c, L(h), .60*ss(.10, .95, u)); c = mixc(c, L(b), .75*ss(-.05, -.9, u))
            if i: q = np.hypot(X-x, Z-z-.05); R = .098-.006*i; c = mixc(c, L('#2B9F4E' if i % 2 == 0 else '#D9891B'), .6*ss(R+.03, R+.008, q)); c = mixc(c, L('#FF86C6' if i % 2 else '#8F7BFF'), ss(R+.006, R-.012, q)); c = mixc(c, L('#FFD0E8' if i % 2 else '#CFC6FF'), .9*ss(R*.55, R*.2, np.hypot(X-x+.022, Z-z-.078)))
            return c
        paintby(o, f)
        if i:
            for s in (-1, 1): tube('s%d' % i, [(x+s*.085, -.12, z-r*.80), (x+s*.095, -.15, z-r*1.10)], [.054, .046], mat('#7A3E9A', .5, .3))
    x, z, r = P[0]; k = mat('#231A2B', .15, .8); w = mat('#ffffff', .2, .6); Y0 = lambda px, pz: -math.sqrt(max(0, r*r-(px-x)**2-(pz-z)**2))
    for s in (-1, 1):
        ex, ez = x-.03+s*.128, z+.045; y = Y0(ex, ez); ball('s0', (ex, y+.004, ez), (.054, .03, .068), k, 28); ball('s0', (ex-.015, y-.024, ez+.026), .018, w, 16)
        cx, cz = x-.03+s*.215, z-.075; ball('s0', (cx, Y0(cx, cz)+.014, cz), (.050, .03, .034), mat('#FF7FA8', .5, .1), 20)
        tube('s0', [(x+s*.09, -.02, z+r*.86), (x+s*.13, -.03, z+r*1.25), (x+s*.20, -.05, z+r*1.56)], .023, mat('#5A3A6B', .5, .3)); ball('s0', (x+s*.205, -.05, z+r*1.60), .060, mat('yellow', .35, .4), 28)
    M = [(x-.03+t*.080, z-.085-.040*(1-t*t)) for t in np.linspace(-1, 1, 7)]; tube('s0', [(a, Y0(a, b)-.002, b) for a, b in M], .014, k)

def cocoon():
    # A chrysalis: widest at the shoulder, a point below, its bands turning round it; a stalk, a branch, a leaf.
    H = lambda t: np.interp(t, [0, .06, .18, .36, .55, .72, .86, .95, 1], [.015, .10, .21, .315, .365, .345, .245, .12, .045])
    ts = np.linspace(0, 1, 130); o = lathe('pupa', [(H(t)*(1+.045*math.sin(t*40)), -.92+t*1.36) for t in ts], None, 96)
    def f(x, y, z):
        t = (z+.92)/1.36; a = np.arctan2(x, -y); c = mixc(L('#6A4FF0'), L('#A98DFF'), ss(.1, .95, t)); b = np.sin(t*21-a*1.0); c = mixc(c, L('#F58CC6'), .95*ss(.55, .80, b)); c = mixc(c, L('#4C2FC6'), .5*ss(.55, .75, -b)*ss(1, .5, t))
        q = np.sin(a*9)*(np.abs(t-.80) < .02); return mixc(c, L('#FFD24A'), ss(.35, .75, q))
    paintby(o, f); k = mat('#7A4A33', .7, .05)
    tube('pupa', [(0, 0, .42), (.0, 0, .56), (.02, 0, .70)], [.045, .026, .040], mat('#8D6BD8', .5, .2))
    br = tube('branch', [(-.95, .02, .60), (-.55, 0, .70), (-.10, .0, .755), (.30, .02, .79), (.72, .0, .94)], [.055, .062, .068, .055, .040], k)
    paintby(br, lambda x, y, z: mixc(np.repeat(L('#8A5638')[None], len(x), 0), L('#4F2E22'), .75*ss(.3, .9, np.sin(x*9+np.arctan2(z-.75, y)*6)*.5+.5)))
    tube('branch', [(-.52, 0, .71), (-.60, -.02, .86), (-.70, -.03, .98)], [.036, .028, .018], k); tube('branch', [(.70, 0, .93), (.84, -.02, 1.0)], [.036, .02], k)
    for (cx, cz, rot, s) in ((.96, 1.02, .25, 1.), (-.80, 1.06, 2.5, .72)):
        LF = smoothpoly([(-.24, 0), (-.10, .115), (.10, .125), (.30, .0), (.10, -.125), (-.10, -.115)])*s; R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]]); Q = LF@R.T
        o = puff('branch', [Q], .035, .11, None, at=(cx, -.03, cz), bow=lambda x, z: -.10*np.hypot(x, z))
        def lf(x, y, z, cx=cx, cz=cz, R=R, s=s):
            p = np.c_[x-cx, z-cz]@R/s; c = mixc(L('#3FAE3C'), L('#8FDD52'), ss(-.1, .13, p[:, 1])); c = mixc(c, L('#D6F59A'), .9*ss(.016, .006, np.abs(p[:, 1]))); return mixc(c, L('#2C8A35'), .55*ss(.3, .8, np.sin((p[:, 0]-np.abs(p[:, 1])*.8)*60)*.5+.5)*ss(.012, .03, np.abs(p[:, 1])))
        paintby(o, lf)

def logo_paths():
    import svgpathtools
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/logo/dilogocolor.svg')).read(); out = []
    for m in re.finditer(r'<path([^>]*)>', s):
        a = m.group(1); fill = re.search(r'fill="([^"]+)"', a).group(1); t = re.search(r'translate\((\S+) (\S+)\)', a); d = re.search(r' d="([^"]+)"', a).group(1); dx, dy = (float(t.group(1)), float(t.group(2))) if t else (0, 0); polys = []
        for sub in svgpathtools.parse_path(d).continuous_subpaths():
            n = max(60, int(sub.length()/3)); q = np.array([sub.point(u) for u in np.linspace(0, 1, n, endpoint=False)]); polys.append(np.c_[(q.real+dx-393.5)/393.5, -(q.imag+dy-421)/393.5])
        out.append((fill.lower(), polys))
    return out

def mark():
    names = {'#58cdfc': ('di', 'sky', .10), '#f0895b': ('orange', 'orange', .105), '#fb9bc9': ('pink', 'pink', .105), '#e744e2': ('magenta', 'magenta', .105), '#fee79b': ('arcY', 'yellow', .07), '#7358fc': ('arcV', 'violet', .07), '#51e596': ('arcG', 'green', .07)}
    hi = dict(sky='#8FE0FF', orange='#FFB27C', pink='#FFC4DE', magenta='#FF86F4', yellow='#FFE07A', violet='#B5A6FF', green='#8DF0B4'); lo = dict(sky='#0A86D0', orange='#CF5420', pink='#DE5A98', magenta='#A91FC0', yellow='#DB9310', violet='#4F39D8', green='#129A5C')
    for fill, polys in logo_paths():
        if fill == 'white': continue                          # the star is its own thing, gold, over the i
        n, c, h = names[fill]; o = puff(n, polys, h, h*1.02 if h > .08 else .075, None, vox=.011)
        zc = polys[0][:, 1].mean(); zr = np.ptp(polys[0][:, 1])/2; paintby(o, lambda x, y, z, c=c, zc=zc, zr=zr: mixc(mixc(np.repeat(L(c)[None], len(x), 0), L(hi[c]), .55*ss(.0, 1., (z-zc)/zr)), L(lo[c]), .50*ss(.0, 1., -(z-zc)/zr)))
    P = star4(.115); o = puff('star', [P+np.array([.335, .215])], .055, .06, None, vox=.006); paintby(o, lambda x, y, z: mixc(np.repeat(L('#F3BE2A')[None], len(x), 0), L('#FFF0A6'), .8*ss(-.02, .09, z-.215)))

ALL = dict(butterfly=butterfly, caterpillar=caterpillar, cocoon=cocoon, mark=mark)
