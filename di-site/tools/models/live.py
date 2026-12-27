# A thing that lives on the page: modelled here, its light baked into its skin, its skin painted, then sent as a few points and one picture. js/things.js turns it.
# python3 live.py see  <name> <out.png> [w] [h]      a look at it with real reflections
# python3 live.py make <name>                         assets/things/<name>.bin and .webp, and the place it stands in (<work>/ground-<name>.png, <work>/near-<name>.png)
import sys, time, struct
from real import *
from folk import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); WORK = os.environ.get('WORK', '/tmp/live'); os.makedirs(WORK, exist_ok=True)
def attr(o, n, v): a = o.data.attributes.get(n) or o.data.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(np.asarray(v, np.float32), len(o.data.vertices)).astype(np.float32).copy())
def mine(name, at=(0, 0, 0), tall=1., turn=0., rule=None, drop=None, glow=.30):
    """One of his own models from Some Wins, taken apart: rule(low corner, high corner, colour, points) names each loose piece's part and what it is made of. Corners are as the model stands one high at the origin."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    before = set(D.objects); his(name, (0, 0, 0), 1., 0, glow=glow); bpy.context.view_layer.update(); o = [q for q in D.objects if q not in before and q.type == 'MESH'][0]; M = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); me = o.data; me.transform(M)
    t = o.material_slots[0].material.node_tree; im = [q for q in t.nodes if q.type == 'TEX_IMAGE'][0]; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'light'; t.links.new(u.outputs[0], im.inputs[0]); px = np.empty(im.image.size[0]*im.image.size[1]*4, np.float32); im.image.pixels.foreach_get(px); W, Hh = im.image.size; px = px.reshape(Hh, W, 4)
    V = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); E = np.empty(len(me.edges)*2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); inv = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); n, lab = connected_components(coo_matrix((np.ones(len(E)), (inv[E[:, 0]], inv[E[:, 1]])), shape=(inv.max()+1,)*2), directed=False); lab = lab[inv]
    lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); uvs = np.empty(len(me.loops)*2); me.uv_layers['light'].data.foreach_get('uv', uvs); uvs = uvs.reshape(-1, 2); cc = px[np.clip((uvs[:, 1]*Hh).astype(int), 0, Hh-1), np.clip((uvs[:, 0]*W).astype(int), 0, W-1), :3]
    names = {}; cls = np.zeros(len(V)); gone = np.zeros(len(V), bool)
    for i in range(n):
        k = lab == i; lo, hi = V[k].min(0), V[k].max(0); c = cc[k[lv]].mean(0); r = rule(lo, hi, c, int(k.sum())) if rule else None; p, m = r or ('body', 'satin'); names.setdefault(p, []).append(k); cls[k] = CLS.index(m) if m else 0; gone |= k if m is None else False
    attr(o, 'cls', cls); T = Matrix.Translation(at)@Matrix.Rotation(math.radians(turn), 4, 'Z')@Matrix.Scale(tall, 4)
    for p, ks in names.items():
        q = o.copy(); q.data = me.copy(); bpy.context.scene.collection.objects.link(q); keep = np.any(ks, 0) & ~gone; b = bmesh.new(); b.from_mesh(q.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[j] for j in np.nonzero(~keep)[0]], context='VERTS'); b.to_mesh(q.data); b.free(); q.data.transform(T); PARTS.setdefault(p, dict(obs=[], pivot=(0, 0, 0)))['obs'].append(q)
    D.objects.remove(o); return lambda v: list(T@Vector(v))
brassy = lambda c: c[0] > c[2]*2.2 and c[0] > .16 and c[1] > c[2]*1.5
silver = lambda c: max(c)-min(c) < .10 and min(c) > .20
# ---- What each idea is ------------------------------------------------------------------------------------------------
def s_mic(): h = microphone((0, 0, 0)); return dict(head=dict(p=h['head']))
def s_trifecta(): a = bulb((-1.12, 0, .34), 1.0); b = heartglass((0, -.05, .34), 1.12); c = compass_((1.12, 0, .34), 1.12); return dict(glow=dict(p=a['glow']), heart=dict(p=b['heart']), needle=dict(p=c['needle'][0], a=c['needle'][1]))
def s_improv():
    for part, x, t in (('left', -.80, 34), ('right', .80, -34)): mine('Chair', (x, .05, 0), 1.62, t, lambda lo, hi, c, n, part=part: (part, 'satin'))
    hat((-.80, .02, .845), .235, 20); return dict(left=dict(p=[-.80, .05, 0]), right=dict(p=[.80, .05, 0]), hat=dict(p=[-.80, .02, .86]))
def s_education():
    mine('Desk', (0, 0, 0), 1.22, 12, lambda lo, hi, c, n: ('desk', 'brass' if brassy(c) and n == 292 else 'satin')); mine('Books', (-.40, .02, 1.215), .40, 20, lambda lo, hi, c, n: ('b%d' % sum((lo[2]+hi[2])/2 > z for z in (.335, .565, .715)), 'satin')); mine('DeskLamp', (.52, .18, 1.215), .84, 200, lambda lo, hi, c, n: ('lamp', 'gloss' if c[1] > c[0] else 'brass')); apple((.13, -.20, 1.215+.155), .165); return dict(apple=dict(p=[.13, -.20, 1.215]), **{f'b{i}': dict(p=[-.40, .02, 1.215]) for i in range(4)}, lamp=dict(p=[.52, .18, 1.215]))
def s_chair(): c = directorschair(); move(['legs', 'seat', 'back'], rot=(0, 0, 17)); w = math.radians(17); return dict(back=dict(p=c['back'], a=[math.cos(w), math.sin(w), 0]), seat=dict(p=c['seat']))
# name: what stands there, how far the camera, how high it looks, its own height, its world, how wide it sees, wide and high in points
TALL, HALF, EVEN = (32, 900, 1350), (36, 1200, 1500), (46.6, 1200, 1200)
LIVE = dict(chair=(s_chair, 4.25, 1.72, 1.15, 'rose', EVEN), mic=(s_mic, 3.80, 1.52, 1.05, 'orange', TALL), trifecta=(s_trifecta, 5.6, 1.18, 1.25, 'pink', (40, 1800, 1000)), improv=(s_improv, 4.05, 1.55, 1.15, None, HALF), education=(s_education, 3.95, 1.52, 1.45, 'green', HALF),
            circle=(lambda: cutout('circle', 2.62, 5.4), 4.30, 1.74, 1.15, 'green', TALL), pull=(lambda: cutout('pull', 2.46, 5.4), 4.30, 1.74, 1.15, 'rose', TALL), scene=(lambda: cutout('scene', 2.74, 5.4), 4.30, 1.74, 1.15, 'dusk', TALL),
            dance=(lambda: cutout('dance', 4.7, 11., 1.2), 8.8, .98, 1.15, 'noon', (26, 1500, 720)), cast=(lambda: cutout('cast', 3.3, 11., 1.0), 8.8, 1.36, 1.15, 'golden', (20, 1200, 1080)), stars=(s_stars, 7.4, 1.46, 1.10, 'violet', (32, 1600, 760)), slips=(s_slips, 3.90, 1.52, 1.55, 'yellow', TALL), trunk=(s_trunk, 4.10, 1.55, 1.55, 'violet', TALL), mime=(s_mime, 3.35, 1.42, 1.15, 'sky', EVEN), masks=(s_masks, 2.75, 1.16, 1.05, 'green', EVEN), ghost=(s_ghost, 4.60, 1.35, 1.20, 'violet', (24, 900, 1350)))
CUTS = ('circle', 'pull', 'scene', 'dance', 'cast'); STANDS = ('dance', 'cast')
def scene(n):
    fn, dist, aim, eye, hue, (fov, w, h) = LIVE[n]; pl.H.update(pl.HOURS[hue] if hue in pl.HOURS else WORLD[hue or 'green']); pl.H.update(sun=('#FFF0DA', 3.4, (-5, -6, 7)), sky=('#D3DCFF', 1.0)); kit.SPP = 32; clear(); light('noon'); parts = fn(); return parts, dict(at=[0, -dist*1.25, eye+.35], to=[0, 0, aim], fov=fov, w=w, h=h), hue, -dist*1.25
def setting(n, hue, cy, wide):
    """What it stands in and on. Returns the blades that grow in front of it."""
    if n == 'trifecta':
        bark, rel = grain('#8A5E3C', '#4A2E1E', 512, 128, 3, 2); U, V = uv(512, 512); q = np.hypot(U-.5, V-.5)*2; ring = .5+.5*np.sin((q*11+.5*fbm(U*4, V*4, 2))*TAU); top = lay(lay(flat('#E3B77F', 512, 512), '#B07B47', np.clip(ring*.6+.3*fbm(U*30, V*30, 3), 0, 1)), '#5B3A22', ss(.955, .985, q))
        for i, x in enumerate((-1.12, 0, 1.12)): turned('log', [(.45, -.2), (.44, .30), (.43, .335), (.40, .34)], skin(bark, 'matte', .9, rel, .03), 72, (x, 0 if x else -.05, 0), wob=lambda v, u, i=i: 1+.02*np.cos(3*u+i)+.012*np.cos(17*u)); o = disc('log', .405, skin(top, 'satin', .6, ring, .004), .34); o.data.transform(Matrix.Translation((x, 0 if x else -.05, 0)))
    if n == 'improv':
        for i in range(26): y = -4.2+i*.24; o = box((0, y, -.03), (9, .232, .06), None, 0, .008); wood(o, '#C98B55', '#9A5F36', 0, i)
        drape(-4.6, 4.6, 1.75, 4.6, .02, -1, folds=30, tied=False); return None
    if n in STANDS:      # only the grass round their feet, thinning out, to be laid over the painted meadow
        N = 17000; a = pl.rng.random(N)*TAU; r = pl.rng.random(N)**.62; x, y = r*(2.75 if n == 'dance' else 2.0)*np.cos(a), .25+r*.95*np.sin(a); flat_ = lambda x, y: -.12+0*x; f = y < -.10; blades('g', x[~f], y[~f], flat_, .30*(1.05-.5*r[~f]), .020); before = set(D.objects); blades('gf', x[f], y[f], flat_, .27*(1.05-.5*r[f]), .020); k = f & (pl.rng.random(N) < .02); flowers('fl', x[k], y[k], flat_, .24, .045); return [o for o in D.objects if o not in before]
    even = n in ('mime', 'masks'); N = 46000 if even else 34000; y = cy+.9+(6-cy-.9)*pl.rng.random(N)**1.5; x = pl.rng.uniform(-1, 1, N)*np.maximum(.9, (y-cy)*(.62 if wide else .54 if even else .40)); sheet('gr', -9, 9, cy-.5, 9, 90, 90, FLOOR, lambda X, Y: ink(np.clip(.30+.4*vnoise(X, Y, 2), 0, 1), 'near')); rad = 1.0 if n != 'trifecta' else 2.0
    edge = -.05 if n in CUTS else -.30; clearing = 1-(.12 if n in CUTS else .45)*np.exp(-(x/rad)**2-((y+.55)/.6)**2); f = y < edge; a = [blades('g', x[~f], y[~f], FLOOR, .19*clearing[~f], .0165)]; before = set(D.objects); blades('gf', x[f], y[f], FLOOR, .19*clearing[f], .0165); k = (pl.rng.random(N) < .0075) & ((np.abs(x) > rad) | (y > .9) | (y < -1.6)); front = [o for o in D.objects if o not in before]; flowers('fl', x[k], y[k], FLOOR, .17, .042); return front
def things(): return [(n, o) for n, p in PARTS.items() for o in p['obs'] if n not in ('log', 'tie')]
def join(obs, names):
    """One mesh out of many; each point keeps its part's number and what it is made of."""
    for n, o in obs:
        bpy.context.view_layer.update()
        if o.modifiers: me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
        o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); attr(o, 'part', names.index(n))
        if 'cls' not in o.data.attributes: attr(o, 'cls', o.data.materials[0].get('cls', 0))
        for u in ('src', 'light'):
            if u not in o.data.uv_layers: o.data.uv_layers.new(name=u)
        a = o.data.uv_layers.new(name='atlas')
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for _, o in obs]; bpy.context.view_layer.objects.active = obs[0][1]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active
def get(c, n, k, t=np.float32, key=None): a = np.empty(n*k, t); c.foreach_get(key, a); return a.reshape(n, k) if k > 1 else a
def make(n):
    t0 = time.time(); parts, cam, hue, cy = scene(n); before = set(D.objects); names = [k for k in PARTS]; mine_ = things(); front = setting(n, hue, cy, cam['w'] > cam['h']); solid = [(k, o) for k, o in mine_ if not k.startswith('glass')]; glass = [(k, o) for k, o in mine_ if k.startswith('glass')]; J = join(solid, names); G = join(glass, names) if glass else None
    if n == 'masks': q = J.modifiers.new('fewer', 'DECIMATE'); q.ratio = .13; bpy.context.view_layer.objects.active = J; bpy.ops.object.modifier_apply(modifier='fewer')      # 5.5 MB of points nobody sees
    big = 2048 if n == 'education' else 1536 if n == 'circle' else 1024; s = bpy.context.scene
    J.data.uv_layers.active = J.data.uv_layers['atlas']; bpy.context.view_layer.objects.active = J; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); (None if n in CUTS else bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0035, area_weight=.2, correct_aspect=False)); bpy.ops.object.mode_set(mode='OBJECT')
    if n in CUTS: q = np.empty(len(J.data.loops)*2, np.float32); J.data.uv_layers['src'].data.foreach_get('uv', q); J.data.uv_layers['atlas'].data.foreach_set('uv', q)
    im = D.images.new('bake', big, big, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
    for m in {q.material for q in J.material_slots}: t = m.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = im; [setattr(z, 'select', False) for z in t.nodes]; q.select = True; t.nodes.active = q
    bpy.ops.object.select_all(action='DESELECT'); J.select_set(True)
    if G: G.hide_render = True
    if front: [setattr(o, 'hide_render', True) for o in front]
    stacked = get(J.data.vertices, len(J.data.vertices), 3, key='co').copy()
    if n in CUTS: im_ = Image.open(f"{os.environ.get('CUTS', WORK)}/cut-{n}.png").convert('RGB'); im_ = im_.resize((1200, round(im_.height*1200/im_.width)), Image.LANCZOS) if im_.width > 1200 else im_; im_.save(f'{WORK}/skin-{n}.png'); Image.new('L', im_.size, 255).save(f'{WORK}/skin-{n}-a.png')      # a photograph is never lit again, or painted
    elif os.environ.get('KEEP') and os.path.exists(f'{WORK}/skin-{n}.png'): pass      # only its place is being made again
    else:
        s.cycles.samples = int(os.environ.get('BAKE', 48)); s.render.bake.margin = 10; bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'EMIT'}, margin=10, use_clear=True); a = np.empty(big*big*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(big, big, 4)[::-1]; c = np.clip(a[..., :3], 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, None)**(1/2.4)-.055); Image.fromarray((c*255+.5).astype('uint8')).save(f'{WORK}/skin-{n}.png'); Image.fromarray(((a[..., 3] > .5)*255).astype('uint8')).save(f'{WORK}/skin-{n}-a.png'); print(n, 'baked', round(time.time()-t0, 1), 's', flush=True)
    J.data.vertices.foreach_set('co', stacked.ravel()); J.data.update()
    # the points
    out = []; tri = []; base = 0
    for o in [J]+([G] if G else []):
        me = o.data; me.calc_loop_triangles(); nl = len(me.loops); v = get(me.vertices, len(me.vertices), 3, key='co'); lv = get(me.loops, nl, 1, np.int32, 'vertex_index'); no = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); u = get(me.uv_layers['atlas'].data, nl, 2, key='uv'); pa = get(me.attributes['part'].data, len(v), 1, key='value'); cl = get(me.attributes['cls'].data, len(v), 1, key='value'); F = get(me.loop_triangles, len(me.loop_triangles), 3, np.int32, 'loops')
        R = np.c_[v[lv], np.round(no, 2), np.round(u, 4), pa[lv], cl[lv]]; R, inv = np.unique(np.round(R, 5), axis=0, return_inverse=True); out.append(R); tri.append(inv.ravel()[F]+base); base += len(R)
    R = np.concatenate(out); F = np.concatenate(tri); solidn = len(tri[0])*3; lo, hi = R[:, :3].min(0), R[:, :3].max(0); P = np.round((R[:, :3]-lo)/(hi-lo+1e-9)*65535).astype('<u2'); nn = R[:, 3:6]/(np.abs(R[:, 3:6]).sum(1, keepdims=True)+1e-9); e = nn[:, :2].copy(); b = nn[:, 2] < 0; e[b] = (1-np.abs(nn[b][:, 1::-1]))*np.where(nn[b][:, :2] >= 0, 1, -1); e = np.round(np.clip(e, -1, 1)*32767).astype('<i2'); U = np.round(np.clip(np.c_[R[:, 6], 1-R[:, 7]], 0, 1)*65535).astype('<u2')
    head = dict(n=len(R), solid=solidn, all=len(F)*3, lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), cam=cam, parts=[dict(n=k, **{a: [round(float(q), 4) for q in w] for a, w in parts.get(k, {}).items()}) for k in names]); [head['parts'].append(dict(n=k, at=1, **{a: [round(float(q), 4) for q in w] for a, w in v.items()})) for k, v in parts.items() if k not in names]
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); vb = np.zeros((len(R), 16), 'u1'); vb[:, 0:6] = P.view('u1').reshape(-1, 6); vb[:, 6] = R[:, 8]; vb[:, 7] = R[:, 9]; vb[:, 8:12] = e.view('u1').reshape(-1, 4); vb[:, 12:16] = U.view('u1').reshape(-1, 4); wide = len(R) > 65535; ib = F.astype('<u4' if wide else '<u2').tobytes()
    open(f'{ROOT}/assets/things/{n}.bin', 'wb').write(struct.pack('<4sII', b'DIT1', len(j), 4 if wide else 2)+j+vb.tobytes()+ib); print(n, len(R), 'points', len(F), 'faces', round(time.time()-t0, 1), 's', flush=True); import subprocess; subprocess.run(['python3', f'{ROOT}/tools/models/squeeze.py', n], check=True)      # Blender's own Python may not have scipy, squeeze.py needs only numpy
    if os.environ.get('ALONE'): return      # only the thing: its place is as it was, or it has none
    # the place, with its shadow and without the thing
    for o in [J]+([G] if G else []): o.visible_camera = False
    if front: [setattr(o, 'hide_render', False) for o in front]
    if G: G.hide_render = True
    shoot(f'{WORK}/ground-{n}.png', cam['w'], cam['h'], cam['at'], cam['to'], cam['fov'], int(os.environ.get('SPP', 24)))
    if front:
        for o in D.objects:
            if o.type == 'MESH' and o not in front: o.hide_render = True
        shoot(f'{WORK}/near-{n}.png', cam['w']//2, cam['h']//2, cam['at'], cam['to'], cam['fov'], 12)
    print(n, 'place', round(time.time()-t0, 1), 's', flush=True)
def see(n, out, w, h):
    parts, cam, hue, cy = scene(n)
    for m in D.materials:
        k = CLS[int(m.get('cls', 0))]; b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if not b: continue
        if k in ('chrome', 'brass'): b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .2
        if k in ('gloss', 'candy', 'lens'): b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .05
        if k == 'glass': b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.05
    for q in [box((0, 0, -.06), (30, 30, .1), mat('#D9D3E6', .9, 0, name='floor')), box((-6, -9, 5), (4, .1, 4), (lambda m: (m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].__setattr__('default_value', (1, 1, 1, 1)), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].__setattr__('default_value', 5), m)[2])(mat('#FFFFFF', name='soft')))]: pass
    shoot(out, w, h, cam['at'], cam['to'], cam['fov'], int(os.environ.get('SPP', 24))); print(n, 'seen', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'see': see(sys.argv[2], sys.argv[3], *(int(q) for q in sys.argv[4:6]))
    else: make(sys.argv[2])
