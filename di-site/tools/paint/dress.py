# The brush, over a live thing and over the place it stands in.  python3 dress.py <name> <work folder> <world|none> <wide,narrow>
# skin-<name>.png (its baked light) is painted and laid mostly over itself, so grain and print stay sharp under the strokes -> assets/things/<name>.webp
# ground-<name>.png gets its sky and the brush over all of it -> assets/place/thing-<name>-<w>.avif/.webp; near-<name>.png cuts from that same painting the grass in front of the thing.
import sys, os, subprocess, pathlib, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import distance_transform_edt as edt
here = pathlib.Path(__file__).resolve().parent; root = here.parents[1]; n, work, world, wides = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3], [int(w) for w in sys.argv[4].split(',')]; what = sys.argv[5] if len(sys.argv) > 5 else 'skin,mix,place'; (root/'assets/place').mkdir(parents=True, exist_ok=True)
hand = lambda a, b, size, seed=3: subprocess.run([sys.executable, str(here/'hand.py'), str(a), str(b), str(size), str(seed)], check=True)
if 'skin' in what:
    im = Image.open(work/f'skin-{n}.png').convert('RGB'); a = np.asarray(im); m = np.asarray(Image.open(work/f'skin-{n}-a.png')) > 128; j = edt(~m, return_distances=False, return_indices=True); a = a[j[0], j[1]]; full = Image.fromarray(a); full.save(work/f'full-{n}.png'); hand(work/f'full-{n}.png', work/f'brush-{n}.png', .30 if im.width < 1500 else .40)
if 'plain' in what:      # its light as it was baked: the brush goes over it on the page, after it is drawn (js/things.js, 2026-12-27: "make sure the 3D models have the painted effect over them after")
    a = np.asarray(Image.open(work/f'skin-{n}.png').convert('RGB')); m = np.asarray(Image.open(work/f'skin-{n}-a.png')) > 128; j = edt(~m, return_distances=False, return_indices=True); Image.fromarray(a[j[0], j[1]]).save(root/f'assets/things/{n}.webp', quality=82, method=6)
if 'mix' in what:
    a = np.asarray(Image.open(work/f'full-{n}.png').convert('RGB')); m = np.asarray(Image.open(work/f'skin-{n}-a.png')) > 128; im = Image.fromarray(a); thin = np.clip((edt(m)-3)/8, 0, 1)[..., None]      # a strip narrower than a stroke is left as it is, or its neighbours' colours get into it
    b = np.asarray(Image.open(work/f'brush-{n}.png').convert('RGB').resize(im.size, Image.LANCZOS), float); a = a.astype(float); k = float(os.environ.get('OIL', .55)); k = k*thin; Image.fromarray(np.clip(a*(1-k)+b*k, 0, 255).astype('uint8')).save(root/f'assets/things/{n}.webp', quality=84, method=6)
if 'patch' in what:      # they stand in a meadow that is already painted: only the grass round their feet, see-through
    hand(work/f'ground-{n}.png', work/f'place-{n}.png', .42); p = Image.open(work/f'place-{n}.png').convert('RGBA'); g = Image.open(work/f'near-{n}.png').convert('RGBA').split()[3].resize(p.size, Image.LANCZOS)
    for w in wides: q = p.resize((w, round(p.height*w/p.width)), Image.LANCZOS); q.save(root/f'assets/place/thing-{n}-{w}.avif', quality=54, speed=4); q.save(root/f'assets/place/thing-{n}-{w}.webp', quality=72, method=6)
    q = p.copy(); q.putalpha(Image.fromarray(np.minimum(np.asarray(g), np.asarray(p.split()[3])))); w = wides[-1]; q = q.resize((w, round(p.height*w/p.width)), Image.LANCZOS); q.crop((0, int(q.height*.56), w, q.height)).save(root/f'assets/place/near-{n}.webp', quality=70, alpha_quality=70, method=6)
elif ('place' in what or 'ship' in what) and (work/f'ground-{n}.png').exists():
    if 'place' in what: subprocess.run([sys.executable, str(here/'card.py'), str(work/f'ground-{n}.png'), world, str(work/f'place-{n}.png')], check=True)
    p = Image.open(work/f'place-{n}.png').convert('RGB'); h0 = p.height
    if n == 'improv':   # stage light: a warm pool on the chairs, and the cloth falling to deep crimson where the words are
        a = np.asarray(p, float); H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; y = y/H; x = x/W-.5; k = np.clip((y-.16)/.40, 0, 1); k = k*k*(3-2*k); k = (.40+.62*k)*(1-.55*np.clip(np.hypot(x*1.25, (y-.72)*.8)-.30, 0, 1)); p = Image.fromarray(np.clip(a*k[..., None]*np.array([1.0, .93+.0*1, .96]), 0, 255).astype('uint8'))
    if n in ('trifecta', 'chair'): q = Image.new('RGB', (p.width, round(p.height*(1.5 if n == 'trifecta' else 1.75)))); q.paste(p, (0, q.height-p.height)); k = q.height-p.height; q.paste(p.crop((0, 0, p.width, k)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); p = q      # their words need more sky than the picture has, so it goes on up
    if world != 'none':
        sys.path.insert(0, str(here)); from deep import deepen, shade, CARD; r = p.width/p.height; cut = int(p.height*(.62 if r < .8 else .58)); low = shade(p.crop((0, cut, p.width, p.height))); p.paste(low, (0, cut)); p = deepen(p, CARD[world], *((.44, .66) if n == 'trifecta' else (.655, .815) if n == 'chair' else (.40, .72) if r < .7 else (.30, .66)))
    for w in wides: q = p.resize((w, round(p.height*w/p.width)), Image.LANCZOS); q.save(root/f'assets/place/thing-{n}-{w}.avif', quality=54, speed=4); q.save(root/f'assets/place/thing-{n}-{w}.webp', quality=72, method=6)
    f = work/f'near-{n}.png'
    if f.exists(): p = p.crop((0, p.height-h0, p.width, p.height)); g = Image.open(f).convert('RGBA').split()[3].resize(p.size, Image.LANCZOS).point(lambda v: 255 if v > 150 else round(v*1.7)); q = p.copy(); q.putalpha(g); w = wides[-1]; q = q.resize((w, round(p.height*w/p.width)), Image.LANCZOS); top = int(q.height*.56); q.crop((0, top, w, q.height)).save(root/f'assets/place/near-{n}.webp', quality=70, alpha_quality=70, method=6)
print(n, 'dressed')
