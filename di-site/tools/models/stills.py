# python3 stills.py <folder from stills.mjs>   the stills, for the page: assets/things/<name>-still.webp, change-0|1|2.webp
import sys, pathlib; from PIL import Image
out = pathlib.Path(__file__).resolve().parents[2]/'assets/things'
for f in sorted(pathlib.Path(sys.argv[1]).glob('*.png')): im = Image.open(f).convert('RGBA'); im.save(out/f'{f.stem}.webp', quality=78, method=6); print(f.stem, im.size, (out/f'{f.stem}.webp').stat().st_size//1024, 'KB')
