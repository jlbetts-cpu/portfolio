# python3 cloth.py in.png out.png   his recipe for the booth's curtain (Some Wins, tools/hand/curtain.py): paint the cloth squat, then draw it back to its height, so every stroke is as long as cloth hangs
import sys
from PIL import Image
from hand import hand
im = Image.open(sys.argv[1]).convert('RGB'); w, h = im.size; r = hand(im.resize((w*3, h), Image.LANCZOS), 1.05, 5, lay=((0, 0, w*3, h, 90),)); (r if isinstance(r, Image.Image) else Image.fromarray(r)).convert('RGB').resize((w, h), Image.LANCZOS).save(sys.argv[2])
