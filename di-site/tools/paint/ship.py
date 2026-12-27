# python3 ship.py <folder of paintings> [only these, by comma]   writes what the page loads: assets/place/<hour>-<layer>-w|m|p in AVIF and WebP: the whole width, a middling one, and the middle of it for a phone
import sys, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from deep import deepen, stars, SKY, CARD
src = pathlib.Path(sys.argv[1]); only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; out = pathlib.Path(__file__).resolve().parents[2]/'assets/place'; out.mkdir(parents=True, exist_ok=True)
LAYERS = [f'{l}-{h}' for h, ls in dict(morning=('sky', 'cloud', 'far', 'stage', 'front'), noon=('sky', 'cloud', 'far', 'meadow', 'front'), golden=('sky', 'cloud', 'far', 'school', 'front'), night=('sky', 'seats', 'front')).items() for l in ls]
DEEP = dict(noon=(.58, .95), night=(.68, 1.02))      # how far down the deep goes: words stand lower in these two (tools/gates/paint.mjs)
def put(im, name, w, q):
    im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS) if im.width != w else im
    im.save(out/f'{name}.avif', quality=q, speed=5); im.save(out/f'{name}.webp', quality=q+16, method=5)
def hush(im):
    # the cloth behind the mark, a third darker: the logo's violet was 2.79 to 1 on its lit folds and has to be 3 (tools/gates/mark.mjs). The gold and the red are left as they are
    a = np.asarray(im, float); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; e = np.clip(1.5-np.hypot((x-w/2)/(.105*w), (y-(h*.732-.056*w))/(.085*w)), 0, 1); e = e*e*(3-2*e); l = a[..., :3] @ [.2126, .7152, .0722]; a[..., :3] *= (1-.36*e*np.clip((120-l)/40, 0, 1))[..., None]; return Image.fromarray(a.astype('uint8'), im.mode)
def one(n):
    f = src/f'{n}.png'
    if not f.exists(): return
    l, h = n.split('-'); im = Image.open(f).convert('RGB' if l == 'sky' else 'RGBA'); im = deepen(im, SKY[h], *DEEP.get(h, (.50, .92))) if l == 'sky' else im; im = stars(im) if n == 'sky-night' else im; im = hush(im) if n == 'stage-morning' else im; q = 46 if l in ('sky', 'cloud') else 50; c = .40 if l == 'sky' else .45; w = round(im.width*c)
    put(im, f'{h}-{l}-w', 1800 if l == 'sky' else 2200, q); put(im, f'{h}-{l}-m', 1300, q); put(im.crop(((im.width-w)//2, 0, (im.width+w)//2, im.height)), f'{h}-{l}-p', 760 if l == 'sky' else 900, q)
def wind(n):
    # the wind map (js/breeze.js): carried a little way out past every edge, so a tip has somewhere to move to
    f = src/f'sway-{n}.png'
    if not f.exists(): return
    a = np.asarray(Image.open(f).convert('RGBA'), float); m = a[..., 3] > 90; d, j = edt(~m, return_indices=True); c = a[j[0], j[1], :3]; c[..., 0] *= np.clip(1-(d-9)/8, 0, 1); still = m & (a[..., 0] < 6) & (a[..., 1] < 6); c[..., 0] = np.where(still, 0, gaussian_filter(c[..., 0], 1.6)); c[..., 1] = gaussian_filter(c[..., 1], 1.2); c[..., 2] = 0
    Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(out/f'sway-{n}.webp', quality=88, method=6)
def river():
    f = src/'river-morning.png'
    if not f.exists(): return
    r = Image.open(f).convert('RGBA'); s = Image.open(src/'sky-morning.png').convert('RGBA'); s = s.resize((r.width, round(s.height*r.width/s.width)), Image.LANCZOS); im = Image.new('RGBA', r.size); im.paste(s, (0, 0))
    im = deepen(im, SKY['morning'], .34, .78).convert('RGBA'); im.alpha_composite(r); im = im.convert('RGB')
    for w in (900, 1700): put(im, f'river-{w}', w, 50)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: list(ex.map(one, [n for n in LAYERS if not only or n in only]))
    if (src/'cloth.png').exists() and (not only or 'cloth' in only): Image.open(src/'cloth.png').convert('RGB').save(out/'curtain.webp', quality=76, method=6)
    for n in ('stage', 'school', 'meadow', 'seats', 'front'):
        if not only or f'sway-{n}' in only: wind(n)
    if not only or 'river' in only: river()
    print(sum(p.stat().st_size for p in out.iterdir())//1024, 'KB in all')
