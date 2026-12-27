# The children in the grass round the stage: python3 tools/models/kids.py <folder of pictures with their backgrounds gone>
# (2026-12-27, Jayden: "in the header i think adding like the cut outs of the kids cut outs all around in the grass is a good idea".)
# Four groups from four photographs that are used nowhere else as cut-outs. Each keeps to its own white edge, as if stuck in, and nobody is
# touched inside it (cut.py). They are flat pictures and never drawn by the browser: the opening is the heaviest screen the page has.
# (Their hop is the browser moving a picture, js/main.js.)
# The ones nearest you stand in grass lifted out of the front painting itself; the two further off stand behind that painting.
import sys, numpy as np, cv2; from pathlib import Path; from PIL import Image
sys.path.insert(0, str(Path(__file__).parent)); import cut
root = Path(__file__).resolve().parents[2]; src = Path(sys.argv[1]); out = root/'assets/place'
# name: file, the part of it to keep, how much bigger to work, how sure, the edge (a share of the width), the width it ships at, grass over the legs (a share of the height)
KID = dict(run=('g-runA', (152, 24, 446, 350), 3, .80, .0125, 520, 0), leap=('g-runB', (232, 70, 400, 350), 4, .72, .019, 320, 0), fist=('h-fist', None, 1.4, .5, .017, 560, .21), ties=('g-ties', None, 1, .72, .0105, 760, .21))
# not theirs, drawn round by hand on the enlarged photograph, up to the edge of each child and never into one: a rainbow and a wall lamp behind the
# runners, a sign behind the bow ties (points of the kept part)
OUTLINE = dict(run=[[(138, 44), (174, 48), (173, 55), (170, 58), (167, 59), (160, 60), (155, 65), (153, 68), (152, 75), (152, 80), (151, 86), (152, 90), (153, 93), (155, 98), (155, 102), (150, 105), (146, 109), (138, 112)],
                    [(182, 60), (181, 65), (180.5, 71), (185, 74.5), (190, 76.5), (193, 78), (198, 79), (201, 78), (201, 70), (196, 60), (189, 58.5), (184, 59.5)],
                    [(253, 116), (264, 122), (275, 124), (282, 122), (286, 117), (287, 110), (285, 104), (294, 100), (294, 162), (266, 162), (264, 155), (261, 149), (258, 141), (254, 133), (253, 120)]],
               ties=[[(700, 0), (1400, 0), (1400, 300), (1130, 300), (1060, 470), (700, 330)]])
def grass(w, h, at, k=1.7):   # the front painting's own top edge, drawn out level, its blades cut out as they are, gone by its foot
    a = np.asarray(Image.open(root/'assets/place/morning-front-w.webp').convert('RGBA')).astype(np.float32); H, W = a.shape[:2]; top = cv2.GaussianBlur(np.argmax(a[..., 3] > 128, 0).astype(np.float32)[None], (0, 0), 46)[0]; ww, hh = int(w/k)+1, int(h/k)+1
    x = np.arange(at, at+ww, dtype=np.float32); mx = np.tile(x, (hh, 1)); my = (top[at:at+ww]-24)[None]+np.arange(hh, dtype=np.float32)[:, None]; s = cv2.resize(cv2.remap(a, mx, my, cv2.INTER_CUBIC), (w, h), interpolation=cv2.INTER_CUBIC)
    y = np.linspace(0, 1, h)[:, None]; e = np.linspace(-1, 1, w)[None]; s[..., 3] = s[..., 3].clip(0, 255)*np.clip((1-y)/.34, 0, 1)*np.clip((1-np.abs(e))/.22, 0, 1)**1.4; return s
for name, (f, box, k, sure, edge, wide, turf) in KID.items():
    im = Image.open(src/f'{f}.png'); im = im.crop(box) if box else im; im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); a = np.asarray(im).copy()
    for q in OUTLINE.get(name, []): cv2.fillPoly(a, [(np.array(q)*k).round().astype(np.int32).reshape(-1, 1, 2)], (0, 0, 0, 0), cv2.LINE_AA)
    if name == 'fist' or name == 'ties': a = np.pad(a, ((round(.02*a.shape[0]), 0), (0, 0), (0, 0)))
    p = src/f'kid-{name}.png'; Image.fromarray(a).save(p); cut.SURE[name] = sure; cut.cut(name, p, src, edge=edge, wide=10**6); g = Image.open(src/f'see-cut-{name}.png'); g = g.resize((wide, round(g.height*wide/g.width)), Image.LANCZOS)
    # THEY HOP (2026-12-27, Jayden: "make it so the cutout in the hero also like does the little bounces on hover ... like the other cutouts"), so
    # the grass over their legs is a picture of its own that stands still, and whoever is not touching the others is one too: two bow ties
    # hold on to each other, the man beside them does not. All of them share one frame, so on the page they lie exactly on each other.
    n, lab, st, _ = cv2.connectedComponentsWithStats((np.asarray(g)[..., 3] > 24).astype('uint8')); big = sorted((k for k in range(1, n) if st[k][4] > .03*g.width*g.height), key=lambda k: st[k][0]); far = [cv2.distanceTransform((lab != k).astype('uint8'), cv2.DIST_L2, 5) for k in big]; whose = np.argmin(far, 0)
    folk = []
    for k in range(len(big)): q = np.asarray(g).copy(); q[..., 3] *= whose == k; folk.append(Image.fromarray(q, 'RGBA'))
    ship = {name + (f'-{k+1}' if k else ''): f for k, f in enumerate(folk)}
    if turf:
        pad = round(wide*.10); W, H = wide+2*pad, g.height
        for k, f in ship.items(): b = Image.new('RGBA', (W, H)); b.paste(f, (pad, 0)); ship[k] = b
        t = Image.fromarray(grass(W, round(H*turf*1.35), dict(fist=1240, ties=760)[name]).clip(0, 255).astype('uint8'), 'RGBA'); b = Image.new('RGBA', (W, H)); b.paste(t, (0, H-t.height)); ship[name+'-grass'] = b      # css/scene.css ends the people under it (.kid__folk): there they stand on nothing
    for k, f in ship.items():
        for tag, w in (('w', f.width), ('p', f.width//2)): q = f.resize((w, round(f.height*w/f.width)), Image.LANCZOS) if w != f.width else f; q.save(out/f'kid-{k}-{tag}.webp', quality=84, method=6, alpha_quality=90)
        print(k, f.size, f.getchannel('A').getbbox(), *((out/f'kid-{k}-{tag}.webp').stat().st_size for tag in 'wp'))
