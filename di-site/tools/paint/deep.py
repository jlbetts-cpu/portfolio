# The deep of a sky, where white words are.  (2026-12-27, Jayden: "I would want the text to be white on the paint")
# deepen(picture, colour, from, to): above `from` (0 the top, 1 the foot) every row's own middle colour is brought to `colour`, and by `to` it is
# the sky as it was painted. The way between the two is mixed in OKLab, so it goes through the colour's own rich middle and never through grey, and
# every stroke keeps how much lighter or darker it was than its row, a little more so: it is the same painting, later in the day.
import numpy as np
from scipy.ndimage import gaussian_filter1d
from PIL import Image
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
gam = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 1e-9, None)**(1/2.4)-.055)
hx = lambda s: np.array([int(s[i:i+2], 16)/255 for i in (1, 3, 5)])
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
lab = lambda c: np.cbrt(np.clip(c@M1.T, 0, None))@M2.T
unlab = lambda c: ((c@np.linalg.inv(M2).T)**3)@np.linalg.inv(M1).T
def deepen(im, colour, a, b, stroke=1.35):
    p = lab(lin(np.asarray(im.convert('RGB'), float)/255)); h = p.shape[0]; row = gaussian_filter1d(np.median(p, axis=1), h*.03, axis=0, mode='nearest'); y = np.linspace(0, 1, h); w = np.clip((y-a)/(b-a), 0, 1); w = (1-w*w*(3-2*w))[:, None]
    t = lab(lin(hx(colour))); up = np.clip(1-y/max(a, .01), 0, 1)[:, None]; goal = t*[1, 1, 1]-up*[.045, 0, 0]          # a shade deeper again at the very top
    mid = row*(1-w)+goal*w; c = np.hypot(mid[:, 1], mid[:, 2])[:, None]; rich = 1+.55*4*w*(1-w); mid[:, 1:] *= np.minimum(rich, np.maximum(1, .165/np.maximum(c, 1e-3)))      # the middle of the way is the richest
    off = p-row[:, None]; k = w[:, None]; dl = off[..., :1]*(1-k+k*stroke); hi = .045+(1-k)*1.; dl = np.where(dl > hi*.5, hi*.5+(hi*.5)*np.tanh((dl-hi*.5)/(hi*.5)), dl); q = np.concatenate([mid[:, None, :1]+dl, mid[:, None, 1:]+off[..., 1:]*(1-k*.85)], -1)   # a cloud may be lighter than its sky, but not so light that a white word is lost in it
    return Image.fromarray((np.clip(gam(unlab(q)), 0, 1)*255+.5).astype('uint8'))
# white on each of these is 4.9 to 1 or better
CARD = dict(orange='#B63C1F', yellow='#A85A06', violet='#5647C4', sky='#1469AC', green='#0F6C82', pink='#B23380', rose='#B5384F', dusk='#25367F', peach='#B63C1F')
SKY = dict(morning='#4160C4', noon='#1D66C2', golden='#7048B0', dusk='#28226C', night='#1E1A56')
# shade(picture): paint has no black in it. Whatever is darker than a deep shadow is lifted to one, in the colour of the ground round it.
def shade(im, mask=None, low=.36):
    al = im.getchannel('A') if im.mode == 'RGBA' else None; p = lab(lin(np.asarray(im.convert('RGB'), float)/255)); use = np.ones(p.shape[:2], bool) if al is None else np.asarray(al) > 100; lit = use & (p[..., 0] > .5) & (np.hypot(p[..., 1], p[..., 2]) > .05); c = np.median(p[lit], axis=0) if lit.sum() > 500 else np.array([.55, 0, 0]); L = p[..., 0]; k = np.clip((low+.12-L)/(low+.12), 0, 1)[..., None]
    q = p.copy(); q[..., 0] = np.where(L < low+.12, low+.12*(L/(low+.12))**1.6, L); q[..., 1:] = p[..., 1:]*(1-k)+c[1:]*.82*k; o = Image.fromarray((np.clip(gam(unlab(q)), 0, 1)*255+.5).astype('uint8'))
    if al is not None: o.putalpha(al)
    return o
# stars(picture): a clear night, touched in after the sky is dry: many small, a few that catch the eye, fewer towards the light at its foot.
def stars(im, n=460, seed=11):
    from PIL import ImageDraw, ImageFilter
    r = np.random.default_rng(seed); w, h = im.size; k = 2; m = Image.new('RGBA', (w*k, h*k), (255, 240, 214, 0)); d = ImageDraw.Draw(m)
    for i in range(n):
        x, y = r.random()*w*k, r.random()**1.35*h*.72*k; big = r.random()**7; a = int((90+165*r.random()**.7)*(1-.75*(y/(h*.72*k))**2)); q = w/2000*k*(1.0+2.3*big); c = [(255, 244, 222), (255, 226, 190), (214, 222, 255)][r.integers(3)]; t = r.uniform(-.5, .5)
        if abs(x/(w*k)-.5) < .19 and big > .02: continue      # the words are there, and a bright star behind a letter is a hole in it
        d.ellipse((x-q, y-q*.9, x+q, y+q*.9), fill=(*c, a))
    m = m.filter(ImageFilter.GaussianBlur(.5*k)).resize((w, h), Image.LANCZOS); o = im.convert('RGBA'); o.alpha_composite(m); return o.convert('RGB')
