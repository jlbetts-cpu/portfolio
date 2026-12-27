# python3 pack.py out.bin a.npz [b.npz c.npz]   strokes as the page reads them: 16 bytes each. Several things are matched stroke for stroke, so one can become the next.
import sys, numpy as np
from scipy.optimize import linear_sum_assignment
def load(f): z = np.load(f); a = z['a']; return a[np.argsort(a[:, 14], kind='stable')], (z['v'], z['t'])
def match(a, b):
    """Reorder b so that stroke i of a goes to one near it of about its own size."""
    n = len(a); o = np.empty(n, int); step = 900
    for i in range(0, n, step):
        A, B = a[i:i+step], b[i:i+step]; c = np.linalg.norm(A[:, None, :3]*[1, .3, 1]-B[None, :, :3]*[1, .3, 1], axis=2)+np.linalg.norm(A[:, None, 11:14]-B[None, :, 11:14], axis=2)*.35; o[i:i+step] = i+linear_sum_assignment(c)[1]
    return b[o]
def oct_(n):
    n = n/np.abs(n).sum(1)[:, None]; x, y = n[:, 0], n[:, 1]; k = n[:, 2] < 0; X = np.where(k, (1-np.abs(y))*np.where(x >= 0, 1, -1), x); Y = np.where(k, (1-np.abs(x))*np.where(y >= 0, 1, -1), y); return np.round(np.c_[X, Y]*127).astype(np.int8)
def bytes_(a):
    n = len(a); r = np.zeros((n, 16), np.uint8); r[:, 0:6] = np.round(a[:, :3].clip(-1.6, 1.6)/1.6*32767).astype('<i2').view(np.uint8).reshape(n, 6); r[:, 6:8] = oct_(a[:, 3:6]).view(np.uint8); r[:, 8:10] = oct_(a[:, 6:9]).view(np.uint8)
    r[:, 10] = np.round(np.clip(a[:, 9]/.55, 0, 1)**.5*255); r[:, 11] = np.round(np.clip(a[:, 10]/.16, 0, 1)**.5*255); r[:, 12:15] = np.round(a[:, 11:14]*255); r[:, 15] = (a[:, 14].astype(int)&7)|(a[:, 15].astype(int)<<3); return r
if __name__ == '__main__':
    Z = [load(f) for f in sys.argv[2:]]; L = [z[0] for z in Z]; B = [z[1] for z in Z]
    for i in range(1, len(L)): L[i] = match(L[i-1], L[i])
    # the strokes in columns, not rows: the same bytes, a third smaller once zipped. Then each body: points, colours, corners.
    pad = lambda b: b+b'\0'*(-len(b) % 4)
    out = np.array([len(L[0]), len(L)]+[q for v, t in B for q in (len(v), len(t))], '<u4').tobytes()+b''.join(pad(bytes_(a).T.tobytes()) for a in L)
    for v, t in B: out += pad(np.round(v[:, :3].clip(-1.6, 1.6)/1.6*32767).astype('<i2').tobytes())+np.c_[np.round(v[:, 3:6]*255), v[:, 6]].astype(np.uint8).tobytes()+pad(t.astype('<u2').tobytes())
    open(sys.argv[1], 'wb').write(out); import os; print(sys.argv[1], os.path.getsize(sys.argv[1]), [(len(v), len(t)) for v, t in B])
