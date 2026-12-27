# Copies of the site that need no server. Two shapes from one script:
#   python3 tools/build-single.py OUT.html [VIDEO_HREF]
#       ONE FILE, for the folder on his computer: the CSS, the scripts, the font, the photographs, the painted places and the models
#       all inlined, so it opens by double-click in any browser, with no internet. (Opened straight from the folder, the real site
#       loses its typeface in Chrome, which will not load a font from a local file, and its models, which it will not fetch.)
#       Only the film stays beside it (11.5 MB); where it sits is the second argument.
#   python3 tools/build-single.py --beside OUT_DIR
#       THE REVIEW LINK: the page, with every picture and model beside it as a file, asked for when it is about to be seen. With the
#       places inside it the document was twenty-five megabytes; with only the photographs inside, 7.2, and a phone had to have all of
#       that before it could draw anything (2026-12-27, "loading to be more optimized").
# In both the pictures are WebP only: the link's host cannot share a page with AVIF in it, and the file would double. The models'
# meshes are base64: in the page for the one, in JSON for the other. No manifest or share card: those belong to the domain.
import re, sys, json, base64, pathlib, shutil
from urllib.parse import quote
root = pathlib.Path(__file__).resolve().parent.parent
beside = pathlib.Path(sys.argv[2]) if sys.argv[1:2] == ['--beside'] else None
out = beside/'index.html' if beside else pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root/'single.html'
video = 'assets/video/linda-china.mp4' if beside or len(sys.argv) < 3 else sys.argv[2]
out.parent.mkdir(parents=True, exist_ok=True)
MIME = dict(webp='image/webp', jpg='image/jpeg', svg='image/svg+xml', woff2='font/woff2', bin='application/octet-stream')
done = {}
def data(p): return f'data:{MIME[p.rsplit(".", 1)[1]]};base64,' + base64.b64encode((root/p).read_bytes()).decode()
def place(p):
    # a picture's or a model's file: written beside the page, or put into it
    if not beside: return data(p)
    if p in done: return done[p]
    q = p; to = beside/p; to.parent.mkdir(parents=True, exist_ok=True)
    if p.endswith('.bin'): p = p[:-4] + '.json'; to = beside/p; to.write_text(json.dumps(dict(mesh=base64.b64encode((root/p).with_suffix('.bin').read_bytes()).decode())))
    else: shutil.copyfile(root/p, to)
    done[q] = done[p] = p; return p

html = (root/'index.html').read_text()
head, body = html[:html.index('<body')], html[html.index('<body'):html.rindex('</body>')]
# the head's own inline scripts (marking the page as scripted, the curtain, a remembered subscriber) run before paint
head_js = ''.join(re.findall(r'<script>.*?</script>', head, flags=re.S))
css = '\n'.join((root/f).read_text() for f in re.findall(r'href="(css/[a-z-]+\.css)', head))
css = css.replace('url("../fonts/inter-variable.woff2")', f'url("{data("fonts/inter-variable.woff2")}")'); assert css.count('data:font/woff2') == 1, 'font url not matched'
css = re.sub(r'url\("\.\./(assets/ring\.webp)(?:\?v=\w+)?"\)', lambda m: f'url("{data(m.group(1))}")', css)      # 2 KB: worth less than asking for it
assert not re.search(r'url\("?\.\./(?!fonts)', css), 'a stylesheet loads a picture this script does not know'
js = '\n'.join((root/f).read_text() for f in re.findall(r'src="(js/[a-z-]+\.js)', html))
if beside:
    a = ': r.arrayBuffer();'; assert js.count(a) == 1, 'the mesh is read some other way now'
    js = js.replace(a, ': r.json().then((j) => Uint8Array.from(atob(j.mesh), (c) => c.charCodeAt(0)).buffer);')

body = re.sub(r'<source\b[^>]*type="image/avif"[^>]*>', '', body)
# the strip's second and third runs are copies of the first, for the loop: inlined they would double fifteen photographs' worth of
# data, so they ship empty and are cloned from the first before the script measures anything
ghosts = 0
if not beside: body, ghosts = re.subn(r'<ul class="reel__run" aria-hidden="true">.*?</ul>', '<ul class="reel__run" aria-hidden="true" data-clone></ul>', body, flags=re.S)
CLONE = "document.querySelectorAll('[data-clone]').forEach(function(u){u.innerHTML=u.previousElementSibling.innerHTML;u.querySelectorAll('.photo__open').forEach(function(b){b.tabIndex=-1;b.removeAttribute('aria-label');});});"

def viewer(m):
    d = json.loads(m.group(1))
    for n, e in d.items():
        if beside:      # the sizes the site itself offers
            e['avif'] = []; e['webp'] = [[w, place(q)] for w, q in e['webp']]; e['jpeg'] = e['webp'][0][1]
            if 't' in e: t = place(f'images/{n}-160.webp'); e['t'] = [t, t]
            continue
        # a few sources are narrower than 960, so take the widest of the two that was written
        w = max([x for x in [480, 960] if (root/f'images/{n}-{x}.webp').exists()] or [480]); u = data(f'images/{n}-{w}.webp')
        e['avif'] = []; e['webp'] = [[w, u]]; e['jpeg'] = u
        if 't' in e: t = data(f'images/{n}-160.webp'); e['t'] = [t, t]
    return '<script type="application/json" id="lbData">' + json.dumps(d, separators=(',', ':')) + '</script>'
body = re.sub(r'<script type="application/json" id="lbData">(.*?)</script>', viewer, body, flags=re.S)

def srcset(m):
    # of a photograph the 480 and 960 files only where they go into the page, of a painted place the whole width and the phone's cut
    keep = []
    for cand in m.group(1).split(','):
        url, *w = cand.split(); url = url.split('?')[0]
        if url.startswith('images/') and w and w[0] not in (('160w', '320w', '480w', '960w', '1440w') if beside else ('480w', '960w')): continue
        if re.search(r'assets/place/[a-z]+-[a-z]+-m\.webp', url): continue
        if re.search(r'assets/place/thing-', url) and cand.strip() != m.group(1).split(',')[-1].strip(): continue      # the ground under a thing: its widest
        keep.append(' '.join([place(url), *w]))
    return 'srcset="' + ', '.join(keep) + '"'
widest = {}
for n, w in re.findall(r'assets/place/thing-([a-z]+)-(\d+)\.webp', body): widest[n] = max(widest.get(n, 0), int(w))
body = re.sub(r'(src="assets/place/thing-([a-z]+)-)\d+', lambda m: f'{m.group(1)}{widest[m.group(2)]}', body)
body = re.sub(r'srcset="([^"]+)"', srcset, body)
body = re.sub(r'(src="assets/place/[a-z]+-[a-z]+)-m\.webp', r'\1-w.webp', body)      # the middling size is not carried
body = re.sub(r'src="images/([a-z0-9-]+)-\d+\.jpg(?:\?v=\w+)?"', lambda m: f'src="{place(f"images/{m.group(1)}-480.webp")}"', body)
body = re.sub(r'src="assets/video/[a-z0-9-]+\.mp4\?v=\w+"', f'src="{quote(video)}"', body)
body = re.sub(r'<script src="js/[a-z-]+\.js\?v=\w+" defer></script>\s*', '', body).replace('href="/"', 'href="#top"')
# everything else a place, a model, the film's poster or the curtain names, wherever it names it
body = re.sub(r'((?:assets|images)/[A-Za-z0-9_./-]+\.(?:webp|jpg|svg|bin))(?:\?v=\w+)?', lambda m: m.group(1) if not (root/m.group(1)).exists() else place(m.group(1)), body)
if beside: assert 'data:image/webp' not in re.sub(r'background-image:url\(data:[^)]*\)', '', body), 'a photograph is still inside the page' 
left = [r for r in re.findall(r'(?:assets|images|js|css)/[A-Za-z0-9_./-]+\.[a-z0-9]+', body) if not r.startswith('assets/video') and not (beside and (beside/r).exists())]
assert not left, f'unresolved: {left[:5]}'

# what the link's own search finds it by
ABOUT = '<meta name="claude:search" content="The home page of an improvisation teaching practice, in review. A theatre curtain opens on painted landscapes with grass that moves in the wind, and real 3D objects that answer the pointer: a stage, a microphone, a trunk of costumes, two masks, a ghost light. It explains the 3-5-3 method, shows a film and photographs of classes, and has a newsletter sign-up.">'
PRE = '<link rel="preload" href="assets/place/curtain.webp" as="image" media="(prefers-reduced-motion: no-preference)">'
clone = '' if beside else CLONE      # named out here: a Mac's own Python (3.9) cannot read quotes inside quotes
# a whole document, so it opens on its own; light only, set before anything paints
page = ('<!DOCTYPE html><html lang="en" data-di-theme="light"><head><meta charset="utf-8"><title>Developmental Improvisation</title>'
        f'{ABOUT if beside else ""}<meta name="viewport" content="width=device-width, initial-scale=1">{PRE if beside else ""}{head_js}'
        f'<style>\n{css}\n</style></head>{body}\n<script>\n{clone}\n{js}\n</script>\n</body></html>\n')
out.write_text(page)
print(out, f'{out.stat().st_size/1e6:.1f} MB', 'ghost runs', ghosts, 'data uris', len(set(re.findall(r'data:image[^"\s,)]*,[^"\s,)]{0,200}', page))))
if beside: fs = [p for p in beside.rglob('*') if p.is_file()]; print(len(fs), 'files,', round(sum(p.stat().st_size for p in fs)/1e6, 1), 'MB', sorted({p.suffix for p in fs}))
