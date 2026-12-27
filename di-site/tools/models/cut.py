# The class itself, cut out of its photographs with scissors: python3 cut.py <name> <picture with its background gone.png> <folder>
# (the background goes on this machine, with no picture of a child sent anywhere: see docs/decisions.md.)
# Writes cut-<name>.png, the sheet of paper with the people on it and a white edge round each, and cut-<name>.json, where the scissors go. One piece for each person or group that stands apart.
import sys, json, numpy as np, cv2; from PIL import Image
# What the machine kept and nobody would, as outlines on the picture (points of the full photograph): the letters on the wall behind the dancers.
CUT = {'dance': [[(440, 285), (565, 280), (568, 332), (535, 322), (500, 306), (468, 300), (440, 340)], [(443, 335), (463, 322), (496, 332), (536, 346), (536, 384), (498, 388), (480, 396), (458, 405), (443, 402)], [(364, 420), (420, 423), (418, 447), (390, 455), (366, 455)], [(716, 380), (738, 380), (738, 430), (716, 430)], [(330, 280), (352, 280), (352, 380), (342, 380), (342, 330)], [(462, 392), (481, 392), (479, 452), (462, 452)]]}
SURE = dict(circle=.42, dance=.62, pull=.80, scene=.62, cast=.40)      # how sure it has to be
def cut(name, src, out, edge=.0065, wide=1440):
    edge = dict(circle=.0085).get(name, edge)
    im = Image.open(src).convert('RGBA'); k = 2 if name == 'circle' else min(1, wide/im.width); full = im.width; im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS) if k != 1 else im; a = np.asarray(im).astype(float); h, w = a.shape[:2]; m = a[..., 3]/255
    for q in CUT.get(name, []): m = m.copy(); cv2.fillPoly(m, [(np.array(q)*w/full).round().astype(np.int32)], 0)
    solid = (m > SURE.get(name, .6)).astype('uint8'); n, lab, st, _ = cv2.connectedComponentsWithStats(solid); big = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > .004*w*h]); solid = big.astype('uint8'); solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    e = max(3, round(edge*w)); pad = e*3; P = lambda q, v=0: np.pad(q, ((pad, pad), (pad, pad))+((0, 0),)*(q.ndim-2), constant_values=v); solid, m, rgb = P(solid), P(m), P(a[..., :3], 255)
    out_ = cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*e+1, 2*e+1))); out_ = (cv2.GaussianBlur(out_.astype(np.float32), (0, 0), e*.55) > .5).astype('uint8'); n, lab, st, _ = cv2.connectedComponentsWithStats(1-out_)      # little holes a pair of scissors would leave
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < .0016*w*h: out_[lab == i] = 1
    # the person's own colours pulled out over the soft edge, so no dark room is left round them, then laid on white
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats((1-solid).astype(np.uint8), connectivity=4); solid = np.where((lab_ > 0) & (st_[lab_, cv2.CC_STAT_AREA] < .0006*w*h), 1, solid).astype(np.uint8)      # a badge on a trouser leg is not a hole in it
    core = cv2.erode(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); _, near = cv2.distanceTransformWithLabels(1-core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(core); look = np.zeros((near.max()+1, 2), int); look[near[ys, xs]] = np.c_[ys, xs]; q = look[near]; clean = rgb[q[..., 0], q[..., 1]]; soft = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 1.1); inside = (core > 0) | (m > .97) & (solid > 0); own = np.where(inside[..., None], rgb, clean); sheet = own*soft[..., None]+np.array([255, 253, 248])*(1-soft[..., None])      # inside its edge nobody is touched: a face is the photograph's
    ys, xs = np.nonzero(out_); y0, y1, x0, x1 = ys.min()-2, ys.max()+3, xs.min()-2, xs.max()+3; sheet, out_ = sheet[y0:y1, x0:x1], out_[y0:y1, x0:x1]; H, W = out_.shape; big = cv2.resize(out_*255, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); n, lab, st, _ = cv2.connectedComponentsWithStats((big > 127).astype('uint8')); pieces = []
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < .006*big.size: continue
        cs, hi = cv2.findContours((lab == i).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); poly = []
        for c, hh in zip(cs, hi[0]):
            c = c[:, 0].astype(float)
            if len(c) < 30: continue
            t = np.arange(-6, 7); g = np.exp(-(t/2.6)**2); g /= g.sum(); s = sum(np.roll(c, j, 0)*v for j, v in zip(t, g)); s = cv2.approxPolyDP(s.astype(np.float32)[:, None], .55, True)[:, 0]; poly.append(dict(hole=bool(hh[3] >= 0), p=(s/np.array([2*W, 2*H])).round(5).tolist()))
        x, y, ww, hh_ = st[i, :4]; pieces.append(dict(box=[x/(2*W), y/(2*H), (x+ww)/(2*W), (y+hh_)/(2*H)], polys=poly))
    pieces.sort(key=lambda p: p['box'][3]); Image.fromarray(sheet.clip(0, 255).astype('uint8')).save(f'{out}/cut-{name}.png'); json.dump(dict(w=W, h=H, pieces=pieces), open(f'{out}/cut-{name}.json', 'w')); print(name, W, H, len(pieces), 'pieces', [len(q['p']) for p in pieces for q in p['polys']])
    v = Image.fromarray(np.dstack([sheet, (cv2.GaussianBlur(out_.astype(np.float32), (0, 0), .7))*255]).clip(0, 255).astype('uint8'), 'RGBA'); v.save(f'{out}/see-cut-{name}.png')
if __name__ == '__main__': cut(*sys.argv[1:4])
