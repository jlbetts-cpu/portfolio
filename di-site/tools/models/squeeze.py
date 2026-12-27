# python3 squeeze.py [names]      packs assets/things/<name>.bin for the wire, in place (all of them without a name). live.py calls it last.
# A model was sixteen bytes a point as the graphics card reads it, and nothing squeezes that well: 6.0 MB of the 11 a phone took for the
# whole page (2026-12-27). Nothing that can be seen is given up: a place keeps 14 bits (a third of a millimetre on a thing a metre tall), a
# direction 10, a spot on the skin 13. Then each point is written as its step from the one before, every byte with its own kind, the
# triangles in the order that shares their points, and the lot gzipped. js/things.js unpacks it to exactly the layout it had.
import sys, json, gzip, struct, pathlib
import numpy as np
there = pathlib.Path(__file__).resolve().parents[2]/'assets/things'
FIELDS = [(0, 2, 0), (1, 2, 0), (2, 2, 0), (4, 6, 1), (5, 6, 1), (6, 3, 0), (7, 3, 0)]      # which of a point's eight halves, bits dropped, signed

def order(F, n, size=24):
    # Tipsify (Sander, Nehab, Barczak 2007): walk the surface from point to point, so neighbours are drawn together
    live = np.bincount(F.ravel(), minlength=n).tolist(); start = np.concatenate([[0], np.cumsum(live)]).tolist(); near = np.argsort(F.ravel(), kind='stable')//3; near = near.tolist(); T = F.tolist(); gone = [False]*len(T); when = [0]*n; clock = size+1; out = []; stack = []; f = 0; i = 0
    while f >= 0:
        ring = []
        for t in near[start[f]:start[f+1]]:
            if gone[t]: continue
            gone[t] = True; out.append(t)
            for v in T[t]:
                stack.append(v); ring.append(v); live[v] -= 1
                if clock-when[v] > size: when[v] = clock; clock += 1
        best, f = -1, -1
        for v in ring:
            if live[v] > 0:
                p = clock-when[v] if clock-when[v]+2*live[v] <= size else 0
                if p > best: best, f = p, v
        while f < 0 and stack:
            v = stack.pop()
            if live[v] > 0: f = v
        while f < 0 and i < n:
            if live[i] > 0: f = i
            i += 1
    return F[out]

def read(raw):
    if raw[:2] == b'\x1f\x8b': return undo(gzip.decompress(raw))
    jl, ib = struct.unpack('<II', raw[4:12]); h = json.loads(raw[12:12+jl]); o = 12+jl; assert ib == 2, 'more than 65,535 points'
    return h, np.frombuffer(raw, '<u2', h['n']*8, o).reshape(-1, 8).copy(), np.frombuffer(raw, '<u2', h['all'], o+h['n']*16).reshape(-1, 3).astype(int)
def undo(b):
    jl, = struct.unpack('<I', b[4:8]); h = json.loads(b[8:8+jl]); o = 8+jl; n = h['n']; V = np.zeros((n, 8), 'u2'); take = lambda k: (np.frombuffer(b, 'u1', k, o), )[0]
    for k, s, _ in FIELDS:
        z = np.frombuffer(b, 'u1', n, o).astype(int) | np.frombuffer(b, 'u1', n, o+n).astype(int) << 8; o += 2*n; V[:, k] = (np.cumsum(z >> 1 ^ -(z & 1)) & (65535 >> s)) << s
    lo = np.cumsum(np.frombuffer(b, 'u1', n, o)) & 255; hi = np.cumsum(np.frombuffer(b, 'u1', n, o+n)) & 255; o += 2*n; V[:, 3] = lo | hi << 8
    m = h['all']; c = np.frombuffer(b, 'u1', m, o).astype(int) | np.frombuffer(b, 'u1', m, o+m).astype(int) << 8; top = np.concatenate([[0], np.cumsum(c == 0)[:-1]]); return h, V, (top-c).reshape(-1, 3)

def squeeze(name):
    p = there/f'{name}.bin'; was = p.read_bytes()
    if was[:2] == b'\x1f\x8b': return
    h, V, F = read(was); n = h['n']; k = h['solid']//3; F = np.concatenate([order(F[:k], n), F[k:]])      # glass stays in the order it is seen through
    first = np.full(n, -1); u, at = np.unique(F.ravel(), return_index=True); first[u[np.argsort(at)]] = np.arange(len(u)); V = V[u[np.argsort(at)]]; F = first[F]; h['n'] = n = len(u)
    out = []
    for q, s, signed in FIELDS:
        v = V[:, q].astype('<i2').astype(int) if signed else V[:, q].astype(int); v = np.clip(v+(1 << s-1), -32768 if signed else 0, 32767 if signed else 65535) >> s & (65535 >> s); w = 16-s; d = np.diff(v, prepend=0); d = (d+(1 << w-1) & (1 << w)-1)-(1 << w-1); z = np.where(d < 0, -2*d-1, 2*d); out += [(z & 255).astype('u1'), (z >> 8).astype('u1')]
    for by in (V[:, 3] & 255, V[:, 3] >> 8): out.append((np.diff(by.astype(int), prepend=0) & 255).astype('u1'))
    f = F.ravel(); top = np.maximum.accumulate(np.concatenate([[0], f[:-1]+1])); c = top-f; out += [(c & 255).astype('u1'), (c >> 8).astype('u1')]
    j = json.dumps(h, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); b = struct.pack('<4sI', b'DIT2', len(j))+j+b''.join(x.tobytes() for x in out); now = gzip.compress(b, 9, mtime=0)
    g, V2, F2 = undo(b); assert (F2 == F).all() and (V2[:, 3] == V[:, 3]).all() and np.abs(V2[:, :3].astype(int)-V[:, :3]).max() <= 3 and np.abs(V2[:, 6:].astype(int)-V[:, 6:]).max() <= 7, name
    p.write_bytes(now); print(f'{name:10} {len(was)//1024} KB to {len(now)//1024} KB')
if __name__ == '__main__':
    for name in sys.argv[1:] or [q.stem for q in sorted(there.glob('*.bin'))]: squeeze(name)
