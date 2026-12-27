# The folder on his computer: "can you save it on my computer" (2026-12-27).
#   python3 tools/build-folder.py "/path/to/Developmental Improvisation"
# Puts the site in that folder as one page that opens by double-click, with the film beside it, the logo and the notes. ONE THING TO OPEN: it
# also held the files that go online until the same day, and their index.html, opened from a folder, has no wind, no cloth and none of its
# sixteen things, since a browser will not fetch a file for a page that was not served ("a lot of the animations dont work from the opened
# verison"). Those files are this repository. IT NEVER DELETES. A file it is about to replace is moved into "Older versions/<when>" first, and a file it did not write is left
# where it is, so it can be run on a folder that already has things of his or Linda's in it. Python 3.8 and up, nothing to install.
import sys, re, shutil, subprocess, filecmp, tempfile, time, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) != 2: sys.exit('usage: build-folder.py FOLDER')
out = pathlib.Path(sys.argv[1]).expanduser()
if out.exists() and not out.is_dir(): sys.exit(f'{out} is a file, not a folder')
m = re.search(r'^## (v\d+) \((\d{4}-\d\d-\d\d)\)', (root/'docs/BUILD-LOG.md').read_text(encoding='utf-8'), flags=re.M)
version, day = m.group(1), m.group(2)

new = pathlib.Path(tempfile.mkdtemp(prefix='di-folder-'))
def put(src, to): to = new/to; to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(root/src, to)
subprocess.run([sys.executable, str(root/'tools/build-single.py'), str(new/'Open the website.html'), 'Video/Linda in China.mp4'], check=True)
put('assets/video/linda-china.mp4', 'Video/Linda in China.mp4'); put('assets/video/linda-china-poster.jpg', 'Video/Linda in China, poster.jpg')
# the colour logo with the yellow star: the other colour file's star is white, and gone on a white page
put('assets/logo/dilogoyellowstar.svg', 'Logo/DI logo, colour.svg'); put('assets/logo/dilogoblack.svg', 'Logo/DI logo, black.svg'); put('assets/logo/dilogobasicwhite.svg', 'Logo/DI letters, white.svg')
put('docs/BUILD-LOG.md', 'Notes/Build log.md'); put('docs/design-system.md', 'Notes/Design system.md'); put('docs/decisions.md', 'Notes/What is decided.md')
(new/'READ ME FIRST.txt').write_text(f'''DEVELOPMENTAL IMPROVISATION

To see the site: double-click "Open the website". It opens in your browser and works without the internet.
Keep it in this folder, next to the Video folder, or the China film will not play.

What is here
- Open the website.html   the whole site in one file
- Video                   the film of Linda's work in China
- Logo                    the DI logo in colour and in black, and the letters in white
- Notes                   how it was built, and what has been decided

Still to come from Linda
- The three testimonials are placeholders.
- The newsletter form is not connected to an address yet.
- Permission for each child's photo, before the site goes public.

This is a copy of {version}, from {day}. It does not update by itself.
The files for putting the site online are kept on GitHub.
''', encoding='utf-8')

files = [f.relative_to(new) for f in sorted(new.rglob('*')) if f.is_file()]
old, kept, same = out/'Older versions'/time.strftime('%Y-%m-%d %H.%M.%S'), 0, 0
def retire(r): global kept; to = old/r; to.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(out/r), str(to)); kept += 1
if (out/'Website files').is_dir(): retire(pathlib.Path('Website files'))      # the copy that does not work from a folder, whole
for r in files:
    if (out/r).is_file() and filecmp.cmp(str(new/r), str(out/r), shallow=False): same += 1; continue
    if (out/r).exists(): retire(r)
    (out/r).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(new/r, out/r)
wrong = [r for r in files if not filecmp.cmp(str(new/r), str(out/r), shallow=False)]
shutil.rmtree(new)      # the copy this script made for itself, a moment ago
if wrong: sys.exit(f'{len(wrong)} files did not arrive whole: {wrong[:3]}')
print(f'{version} is in {out}: {len(files)} files' + (f', {same} already there' if same else '') + (f'. What was there before is in {old}' if kept else ''))
