# python3 card.py <object.png> <world> <out.png> [seed]   a painted sky in one colour behind the object, then his brush over the whole picture, as Some Wins paints its cards
import sys, numpy as np
from PIL import Image
import sky
from hand import hand
sky.scraps = lambda *a: None   # no torn clouds on a card: its words are up there
WORLD = dict(dusk=((0x2B3C86,0x4A5FB0,0x8C8FD6,0xE8B7C8),(0x4D5CA8,0x7C86C8,0xB7B4E4,0xF3DCE6),0x8E93D0), rose=((0xF4A29C,0xF8BAB0,0xFCD5C8,0xFFF0E8),(0xE6A0A8,0xF3BEC0,0xFDE0DC,0xFFFAF7),0xFCD8D0), peach=((0xF8B884,0xFBCB9C,0xFEE0BE,0xFFF4E4),(0xEDB79A,0xF6D0B4,0xFFEAD8,0xFFFCF6),0xFFE4C8),
 orange=((0xF5A468,0xF9BD86,0xFFD8AA,0xFFF0D6),(0xF0B08C,0xF8CBA6,0xFFE8CF,0xFFFBF2),0xFFE0C0), yellow=((0xF4C64C,0xF7D570,0xFCE69E,0xFFF6D8),(0xEBCB84,0xF5DDA2,0xFFF1CF,0xFFFDF4),0xFFEFC0),
 violet=((0xA597F4,0xBAAFF8,0xD4CDFD,0xF0ECFF),(0xB3A8E8,0xCCC3F4,0xE9E4FC,0xFDFBFF),0xE2DCFC), sky=((0x74C3F0,0x96D4F6,0xBEE6FB,0xE8F7FE),(0x9CC8E8,0xBEDDF3,0xE4F3FB,0xFCFEFF),0xD4EEFB), green=((0x84D49A,0xA3E1AF,0xC7EEC9,0xECF9E4),(0xA2D3B2,0xC2E4C9,0xE4F5E2,0xFCFFFA),0xD6F1D6), pink=((0xF593C4,0xF8ADD2,0xFBCAE1,0xFFECF4),(0xE8A8CE,0xF3C4DE,0xFCE4F0,0xFFFBFD),0xFBD6E8))
if __name__ == '__main__':
    src, world, out = sys.argv[1:4]; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 4; o = Image.open(src).convert('RGBA'); w, h = o.size
    if world != 'none':
        sky.HOURS['w'] = WORLD[world]; s, c = sky.sky('w', seed, foot=.80); im = Image.fromarray(s).convert('RGBA'); im.alpha_composite(Image.fromarray(c, 'RGBA')); W, H = im.size; k = h/H*1.0; im = im.resize((round(W*k), h), Image.LANCZOS); side = sum(map(ord, world)) % 3; x = 0 if w < h else (im.width-w)//2; im = im.transpose(Image.FLIP_LEFT_RIGHT) if side == 1 else im; x = min(im.width-w, round(im.width*.16)) if side == 2 and w < h else x
        if im.width < w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS); im = im.crop((0, im.height-h, w, im.height)); x = 0
        im = im.crop((x, 0, x+w, h)); im.alpha_composite(o)
    else: im = o
    hand(im, .8 if w < h else .55, seed=3, up=1.15).convert('RGB').save(out); print(out)
