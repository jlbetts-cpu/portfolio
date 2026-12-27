# The review link's copy of the site: a folder with index.html and only the files it loads, to publish as it is.
# Until v67 the link was one file with everything inlined (tools/build-single.py); the painted places and the models
# made that some thirty megabytes in one document. Three things differ from the site itself, all for the link's host:
#   WebP only: a page with AVIF in it cannot be shared outside the owner's organisation, and it halves the count of files
#   the models' meshes travel as base64 in JSON, for the same reason
#   no manifest, canonical address or share card: they belong to developmentalimprovisation.com
#   python3 tools/build-review.py OUT_DIR
import re, sys, json, base64, shutil, pathlib
root = pathlib.Path(__file__).resolve().parent.parent; out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
html = (root/'index.html').read_text()
html = re.sub(r'<source\b[^>]*type="image/avif"[^>]*>', '', html)
# the JPEG behind each WebP is for browsers nobody opens this link in
html = re.sub(r'((?:assets|images)/[A-Za-z0-9_./-]+)\.jpg', lambda m: m.group(1) + '.webp' if (root/(m.group(1) + '.webp')).exists() else m.group(0), html)
html = re.sub(r'<link rel="(?:canonical|manifest|apple-touch-icon)"[^>]*>\s*', '', html)
html = re.sub(r'<meta (?:property="og:|name="twitter:)[^>]*>\s*', '', html)
def viewer(m):
    d = json.loads(m.group(1))
    for e in d.values():
        e['avif'] = []
        if 't' in e: e['t'][0] = e['t'][1]
    return '<script type="application/json" id="lbData">' + json.dumps(d, separators=(',', ':')) + '</script>'
html = re.sub(r'<script type="application/json" id="lbData">(.*?)</script>', viewer, html, flags=re.S)
html = html.replace('href="/"', 'href="#top"').replace('.bin?v=', '.json?v=')
FILE = r'(?:assets|images|css|js|fonts)/[A-Za-z0-9_./-]+\.[a-z0-9]+'
refs = set(re.findall(FILE, html))
for f in [r for r in refs if r.endswith(('.css', '.js'))]: refs |= set(re.findall(r'(?:assets|images|fonts)/[A-Za-z0-9_./-]+\.[a-z0-9]+', (root/f).read_text()))
for f in sorted(refs):
    to = out/f; to.parent.mkdir(parents=True, exist_ok=True)
    if f.startswith('assets/things/') and f.endswith('.json'): to.write_text(json.dumps(dict(mesh=base64.b64encode((root/f).with_suffix('.bin').read_bytes()).decode())))
    elif f == 'js/things.js':
        t = (root/f).read_text(); a = 'return r.arrayBuffer();'; assert t.count(a) == 1, 'the mesh is read some other way now'
        to.write_text(t.replace(a, 'return r.json().then((j) => Uint8Array.from(atob(j.mesh), (c) => c.charCodeAt(0)).buffer);'))
    else: shutil.copyfile(root/f, to)
(out/'index.html').write_text(html)
files = [p for p in out.rglob('*') if p.is_file()]; print(len(files), 'files,', round(sum(p.stat().st_size for p in files)/1e6, 1), 'MB;', sorted({p.suffix for p in files}))
