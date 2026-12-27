# The painted places and the live things, as markup. build-html.py asks for them by name.
#   scene('morning', ('sky','cloud','far','stage','front'))   a landscape in layers (tools/models/place.py, painted by tools/paint/hand.py, written out by tools/paint/ship.py)
#   thing('mic')                                              a thing that stands in its own place and answers the pointer (tools/models/live.py, js/things.js)
import json, struct, gzip, hashlib, pathlib
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
def V(p): return hashlib.sha1((root/p).read_bytes()).hexdigest()[:10]
def u(p): return f'{p}?v={V(p)}'

LAND = 'max(100vw, 1100px)'   # how wide the land is drawn (css --land); a phone gets the middle of it, cut out, at its own size
def layer(hour, name, lazy=True, wide=LAND, inner='', phone=.45):
    f = lambda x, t: u(f'assets/place/{hour}-{name}-{x}.{t}'); w, h = Image.open(root/f'assets/place/{hour}-{name}-w.webp').size; m = Image.open(root/f'assets/place/{hour}-{name}-m.webp').size[0]; pw, ph = Image.open(root/f'assets/place/{hour}-{name}-p.webp').size
    src = ''.join(f'<source media="(max-width: 480px)" type="image/{t}" srcset="{f("p", t)}" width="{pw}" height="{ph}">' for t in ('avif', 'webp')) + ''.join(f'<source type="image/{t}" srcset="{f("m", t)} {m}w, {f("w", t)} {w}w" sizes="{wide}">' for t in ('avif', 'webp'))
    load = 'loading="lazy" decoding="async"' if lazy else 'decoding="async" fetchpriority="high"'
    sw = f'assets/place/sway-{name}.webp'; wind = f' data-sway="{u(sw)}"' + (' data-far=".0052"' if name == 'front' else '') if (root/sw).exists() else ''
    return f'<div class="scene__layer scene__layer--{name}"{wind}><picture>{src}<img src="{f("m", "webp")}" width="{w}" height="{h}" alt="" {load}></picture>{inner}</div>'
def scene(hour, names, lazy=True, inner=None):
    inner = inner or {}
    return f'<div class="scene scene--{hour}" data-scene aria-hidden="true">' + ''.join(layer(hour, n, lazy, 'max(100vw, 160vh)' if n == 'sky' else LAND, inner.get(n, '')) for n in names) + '</div>'

# the deep of each card's own sky, under its white words until its painting is there
WORLD = dict(mic='orange', slips='yellow', trunk='violet', mime='sky', masks='green', trifecta='pink', education='green', circle='green', pull='rose', scene='dusk', chair='rose')
def deep(name):
    import re; t = (root/'tools/paint/deep.py').read_text(); return '#5E1030' if name == 'improv' else dict(re.findall(r"(\w+)='(#\w+)'", t[t.index('CARD'):t.index('SKY')]))[WORLD[name]]
CUTS = ('circle', 'pull', 'scene', 'dance', 'cast')      # these are photographs of the class, cut out (tools/models/cut.py): never painted over
# what the metal in each place has to reflect: the ground it stands on, and its sky
HUE = json.loads((root/'tools/models/hues.json').read_text())
def shape(name):   # the size it was drawn at, from the file's own head
    b = gzip.decompress((root/f'assets/things/{name}.bin').read_bytes()); n = struct.unpack('<I', b[4:8])[0]; c = json.loads(b[8:8+n])['cam']; return c['w'], c['h']
def thing(name, sizes='100vw', still=True):
    w, h = shape(name); g, s = HUE[name]; tall = dict(trifecta=1.5, chair=1.75).get(name, 1); fits = lambda p: (lambda z: abs(z[0]/z[1]-w/h/tall) < .02)(Image.open(p).size); files = sorted((p for p in (root/'assets/place').glob(f'thing-{name}-*.webp') if fits(p)), key=lambda p: int(p.stem.split('-')[-1])); ws = [int(p.stem.split('-')[-1]) for p in files]; o = f'<div class="thing" data-thing="{name}"{" data-cutout" if name in CUTS else ""} data-mesh="{u(f"assets/things/{name}.bin")}" data-skin="{u(f"assets/things/{name}.webp")}" data-ground="{g}" data-sky="{s}" style="--w:{w};--h:{h}" aria-hidden="true">'
    if files:
        q = lambda t: ', '.join(f'{u(f"assets/place/thing-{name}-{x}.{t}")} {x}w' for x in ws); o += f'<picture class="thing__place"><source type="image/avif" srcset="{q("avif")}" sizes="{sizes}"><source type="image/webp" srcset="{q("webp")}" sizes="{sizes}"><img src="{u(f"assets/place/thing-{name}-{ws[0]}.webp")}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></picture>'
    if still and (root/f'assets/things/{name}-still.webp').exists(): o += f'<img class="thing__still" src="{u(f"assets/things/{name}-still.webp")}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
    o += '<canvas class="thing__live"></canvas>'
    if (root/f'assets/place/near-{name}.webp').exists(): o += f'<img class="thing__near" src="{u(f"assets/place/near-{name}.webp")}" alt="" loading="lazy" decoding="async">'
    return o + '</div>'
def view(name, sizes):   # one painting, whole
    files = sorted((root/'assets/place').glob(f'{name}-*.webp'), key=lambda p: int(p.stem.split('-')[-1])); ws = [int(f.stem.split('-')[-1]) for f in files]; w, h = Image.open(files[-1]).size; q = lambda t: ', '.join(f'{u(f"assets/place/{name}-{x}.{t}")} {x}w' for x in ws)
    return f'<picture class="tell__view"><source type="image/avif" srcset="{q("avif")}" sizes="{sizes}"><source type="image/webp" srcset="{q("webp")}" sizes="{sizes}"><img src="{u(f"assets/place/{name}-{ws[0]}.webp")}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></picture>'
def picture_of(name, sizes):   # a sky the page already has, behind something else
    q = lambda t: ', '.join(f'{u(f"assets/place/{name}-{x}.{t}")} {w}w' for x, w in ((x, Image.open(root/f'assets/place/{name}-{x}.webp').size[0]) for x in 'mw')); w, h = Image.open(root/f'assets/place/{name}-m.webp').size
    return f'<picture><source type="image/avif" srcset="{q("avif")}" sizes="{sizes}"><source type="image/webp" srcset="{q("webp")}" sizes="{sizes}"><img src="{u(f"assets/place/{name}-m.webp")}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></picture>'
# The class in the grass round the stage (tools/models/kids.py): flat pictures, never drawn by the browser. "lazy" is so that the two a phone
# has no room for are never fetched by it.
def kid(name, sizes):
    P = lambda k, t: root/f'assets/place/kid-{k}-{t}.webp'; w, h = Image.open(P(name, 'w')).size
    def one(k, cls):
        f = lambda t: u(f'assets/place/kid-{k}-{t}.webp'); a = Image.open(P(k, 'w')).getchannel('A'); foot = a.crop((0, int(h*.9), w, h)).getbbox(); at = f' style="transform-origin:{(foot[0]+foot[2])/2/w*100:.1f}% 100%"' if cls == 'kid__one' else ''      # it hops and rocks on its own feet
        return f'<img class="{cls}" src="{f("p")}" srcset="{f("p")} {w//2}w, {f("w")} {w}w" sizes="{sizes}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async" fetchpriority="low"{at}>'
    folk = [k for k in (name, *(f'{name}-{i}' for i in range(2, 9))) if P(k, 'w').exists()]; turf = P(f'{name}-grass', 'w').exists()
    return f'<span class="kid kid--{name}{" kid--deep" if turf else ""}" style="aspect-ratio:{w}/{h}"><span class="kid__folk">{"".join(one(k, "kid__one") for k in folk)}</span>{one(name + "-grass", "kid__grass") if turf else ""}</span>'
