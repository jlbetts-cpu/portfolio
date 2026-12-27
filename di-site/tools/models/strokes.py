# A lit model, painted: his brush (tools/paint/hand.py) laid on the surface itself, so the paint turns with the thing.
# python3 strokes.py <thing> <count> <out.npz>
# The light is baked into the skin first; then single strokes in six sizes, each its own colour, each lying along the edges near it and stopping at them.
import sys, math, time
from things import *
from mathutils.bvhtree import BVHTree
LEVELS = ((.42, .115, 3.2, .020), (.27, .072, 3.0, .024), (.165, .040, 3.6, .040), (.092, .0225, 3.8, .040), (.050, .0125, 3.6, .036), (.027, .0070, 3.2, .024))
def join():
    obs = []; pid = []
    for i, (n, p) in enumerate(PARTS.items()):
        for o in p['obs']:
            bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); a = o.data.attributes.new('part', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), i, np.float32))
            if 'tint' not in o.data.attributes: o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT')
            obs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); return obs[0]
def bake(o, spp=int(os.environ.get("BAKE", 56))):
    a = o.data.color_attributes.new('lit', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = o.data.color_attributes.active_color_index
    s = bpy.context.scene; s.cycles.samples = spp; s.cycles.use_denoising = False; s.render.bake.target = 'VERTEX_COLORS'; s.render.bake.use_clear = True; bpy.ops.object.bake(type='COMBINED', target='VERTEX_COLORS')
    q = np.empty(len(o.data.vertices)*4, np.float32); o.data.color_attributes['lit'].data.foreach_get('color', q); return q.reshape(-1, 4)[:, :3]
enc = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, None)**(1/2.4)-.055).clip(0, 1)
LU = np.array([.3, .59, .11])
def paint(name, N, seed=3):
    r = np.random.RandomState(seed); clear(); ALL[name](); names = list(PARTS); o = join(); t0 = time.time(); lit = enc(bake(o)); me = o.data; me.calc_loop_triangles()
    V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); NN = np.empty_like(V).ravel(); me.vertices.foreach_get('normal', NN); NN = NN.reshape(-1, 3); part = np.empty(len(V), np.float32); me.attributes['part'].data.foreach_get('value', part)
    F = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3); A = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1)/2
    bvh = BVHTree.FromPolygons(V.tolist(), F.tolist()); print(name, 'baked', len(V), round(time.time()-t0, 1), 's, area', round(A.sum(), 2), flush=True)
    # A dense even cloud of the outer skin: what every stroke looks at.
    def scatter(n, rs):
        f = rs.choice(len(F), n, p=A/A.sum()); u, v = rs.rand(n), rs.rand(n); k = u+v > 1; u[k], v[k] = 1-u[k], 1-v[k]; w = np.c_[1-u-v, u, v][..., None]; P = (V[F[f]]*w).sum(1); Q = (NN[F[f]]*w).sum(1); Q /= np.linalg.norm(Q, axis=1)[:, None]+1e-9; return P, Q, (lit[F[f]]*w).sum(1), part[F[f][:, 0]]
    dirs = r.normal(size=(18, 3)); dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    def outer(P, Q):
        ok = np.zeros(len(P), bool)
        for i in range(len(P)):
            for d in dirs:
                if d@Q[i] < 0: d = -d
                if bvh.ray_cast(Vector(P[i]+Q[i]*.004), Vector(d))[0] is None: ok[i] = True; break
        return ok
    P, Q, C, G = scatter(26000, r); k = outer(P, Q); P, Q, C, G = P[k], Q[k], C[k], G[k]; T = cKDTree(np.c_[P, Q*.10]); nb = T.query(np.c_[P, Q*.10], 20)[1]
    C = C[nb[:, :5]].mean(1); d = P[nb]-P[:, None]; d -= (d*Q[:, None]).sum(-1, keepdims=True)*Q[:, None]; dc = C[nb]-C[:, None]; M = np.einsum('nki,nkj->nij', d, d)+np.eye(3)*1e-6; g = np.linalg.solve(M, np.einsum('nki,nkc->nic', d, dc))
    S = np.einsum('nic,njc->nij', g, g); mag = np.trace(S, axis1=1, axis2=2); S = S[nb].mean(1); S = S[nb].mean(1); w, E_ = np.linalg.eigh(S); grad = E_[:, :, 2]; along = np.cross(Q, grad); coh = np.clip((w[:, 2]-w[:, 1])/(w[:, 2]+1e-6)*1.5-.35, 0, 1)*np.clip(w[:, 2]/(np.percentile(w[:, 2], 70)+1e-9), 0, 1)
    f1, f2 = r.rand(2)*6; th = -.35+.55*np.sin(P[:, 0]*2.3+f1)+.45*np.sin(P[:, 2]*2.9+f2+P[:, 0]); sweep = np.c_[np.cos(th), 0*th, np.sin(th)]; sweep -= (sweep*Q).sum(1)[:, None]*Q; sweep /= np.linalg.norm(sweep, axis=1)[:, None]+1e-6
    along *= np.sign((along*sweep).sum(1))[:, None]+1e-9; way = along*coh[:, None]+sweep*(1-coh[:, None])*.6; way = way[nb].mean(1); way -= (way*Q).sum(1)[:, None]*Q; way /= np.linalg.norm(way, axis=1)[:, None]+1e-6
    blur = lambda c, n: (lambda x: [x := x[nb].mean(1) for _ in range(n)][-1])(c); C2, C6 = blur(C, 1), blur(C, 4); det = np.abs(C-C6).mean(1); det = np.clip((blur(det, 1)-.008)/.035, 0, 1); near = np.clip(blur(det, 5)*2.0, 0, 1); pal = [C6, C6, C2, C2, C, C]
    out = []
    for lv, (Ln, Bn, cover, v) in enumerate(LEVELS):
        n = min(int(cover*A.sum()/(Ln*Bn)), 60000); p, q, c, gr = scatter(n, r); j = T.query(np.c_[p, q*.10])[1]; ds = np.linalg.norm(p-P[j], axis=1); U = r.rand(n, 5); Z = r.normal(size=(n, 4)); nr, dt = near[j], det[j]; ok = ds < .03
        if lv < 2: ok &= nr < (.34 if lv == 0 else .72)*(.5+U[:, 2])
        elif lv == 2: ok &= (nr < .95*(.5+U[:, 2]))
        else: ok &= (nr if lv == 3 else dt) > (.10, .24, .42)[lv-3]*(.35+U[:, 2]*.9)
        p, q, j, U, Z = p[ok], q[ok], j[ok], U[ok], Z[ok]; col = pal[lv][j]; own = C2[j]; t = way[j]; t = t+np.cross(q, t)*(Z[:, 3]*.15)[:, None]; t -= (t*q).sum(1)[:, None]*q; t /= np.linalg.norm(t, axis=1)[:, None]+1e-6; b = np.cross(q, t); ll, bb = Ln*(.7+.6*U[:, 0]), Bn*(.7+.6*U[:, 1]); lim = (.12, .12, .12, .13, .17, .28)[lv]
        def far(e, off):
            x = p+off; h, i = T.query(np.c_[x, q*.10]); lift = np.abs(((x-P[i])*Q[i]).sum(1)); side = np.linalg.norm(x-P[i], axis=1); return (np.abs(C2[i]-own).max(1) < lim)&(lift < Bn*.42+.004)&(side < (.030, .026, .020, .015, .012, .010)[lv])
        fit = np.full(len(p), .24); thin = np.full(len(p), .40)
        for f_ in (.4, .55, .75, 1.):
            g_ = far(0, t*(ll*.5*f_)[:, None])&far(0, -t*(ll*.5*f_)[:, None]); fit = np.where(g_&(fit >= f_-.27), f_, fit); g_ = far(0, b*(bb*.5*f_)[:, None])&far(0, -b*(bb*.5*f_)[:, None]); thin = np.where(g_&(thin >= f_-.31), f_, thin)
        go = ((fit > .3)&(thin > .42))|(lv > 3); go[go] &= outer(p[go], q[go]); p, q, t, col, fit, thin, ll, bb, U, Z, j = [x[go] for x in (p, q, t, col, fit, thin, ll, bb, U, Z, j)]
        lum = col@LU; dl = Z[:, 0].clip(-1.8, 1.8)*v*(.45+.75*np.sin(np.clip(lum, .06, .94)*math.pi))*1.25; turn = np.radians((Z[:, 1]*4.5+np.sin(p[:, 0]*5+p[:, 2]*4+1)*7)*(v/.05)); sat = 1.08+Z[:, 2]*.12
        I, K = col@np.array([.596, -.274, -.322]), col@np.array([.211, -.523, .312]); I, K = (I*np.cos(turn)-K*np.sin(turn))*sat, (I*np.sin(turn)+K*np.cos(turn))*sat; m = lum+dl; col = np.stack([m+.956*I+.621*K, m-.272*I-.647*K, m-1.106*I+1.703*K], -1).clip(0, 1)
        out.append(np.c_[p, q, t, ll*fit, bb*thin, col, np.full(len(p), lv), part_of(part, V, p)]); print('  size', lv, len(p), flush=True)
    s = [x for x in out]; have = sum(map(len, s))
    if have > N:                                              # keep every fine touch that will fit; thin the middle sizes first
        order = [3, 4, 2, 5, 1, 0]; over = have-N
        keepf = np.array([.8, .7, .6, .30, .45, .45]); need = {i: len(s[i]) for i in range(6)}
        for i in order:
            cut = min(over, int(need[i]*(1-keepf[i]))); s[i] = s[i][r.permutation(len(s[i]))[:need[i]-cut]]; over -= cut
        while over > 0: i = max(range(6), key=lambda k: len(s[k])); cut = min(over, len(s[i])//4); s[i] = s[i][:len(s[i])-cut]; over -= cut
    a = np.concatenate(s)
    if len(a) < N: e = a[r.choice(np.nonzero(a[:, 14] >= 2)[0], N-len(a))].copy(); e[:, :3] += e[:, 6:9]*(r.normal(size=(len(e), 1))*.3*e[:, 9:10]); a = np.concatenate([a, e])
    body = shell(o, V, F, bvh, dirs, lit, part); print(name, 'had', have, 'kept', len(a), 'body', len(body[0]), len(body[2]), round(time.time()-t0, 1), 's'); return a, names, body
def shell(o, V, F, bvh, dirs, lit, part, want=int(os.environ.get('BODY', 5200))):
    """The model itself under the paint: only the skin that can be seen, thinned out, its baked light kept a point at a time."""
    me = o.data; c = V[F].mean(1); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; keep = np.zeros(len(F), bool)
    for i in range(len(F)):
        for d in dirs:
            if d@n[i] < 0: d = -d
            if bvh.ray_cast(Vector(c[i]+n[i]*.003), Vector(d))[0] is None: keep[i] = True; break
    out = [[], [], []]; base = 0; used = np.unique(F[keep]); P = part[used]; ids = np.unique(P)
    for q in ids:                                              # part by part, so nothing small is thinned away for something large
        f = F[keep & (part[F[:, 0]] == q)]; u, inv = np.unique(f, return_inverse=True); m = D.meshes.new('b'); m.from_pydata(V[u].tolist(), [], inv.reshape(-1, 3).tolist()); a = m.attributes.new('lit', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[lit[u], np.ones(len(u))].astype(np.float32).ravel()); x = D.objects.new('b', m); bpy.context.scene.collection.objects.link(x)
        md = x.modifiers.new('w', 'WELD'); md.merge_threshold = 1e-4; md = x.modifiers.new('d', 'DECIMATE'); share = want*max(.055, len(u)/len(used))/sum(max(.055, (P == z).sum()/len(used)) for z in ids); md.ratio = min(1, share/len(u)); g = D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get())); g.calc_loop_triangles()
        v = np.empty(len(g.vertices)*3, np.float32); g.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.empty(len(g.loop_triangles)*3, np.int32); g.loop_triangles.foreach_get('vertices', t); j = cKDTree(V[u]).query(v, k=3)[1]; out[0].append(np.c_[v, lit[u][j].mean(1), np.full(len(v), q)]); out[2].append(t.reshape(-1, 3)+base); base += len(v)
    return np.concatenate(out[0]), None, np.concatenate(out[2])
def part_of(part, V, p):
    global _T
    if part_of.key is not V: part_of.tree = cKDTree(V); part_of.key = V
    return part[part_of.tree.query(p)[1]]
part_of.key = None
if __name__ == '__main__': a, n, b = paint(sys.argv[1], int(sys.argv[2])); np.savez(sys.argv[3], a=a.astype(np.float32), names=n, v=b[0].astype(np.float32), t=b[2])
