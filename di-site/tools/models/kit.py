# The modelling kit: soft shapes, one light, one camera. Needs Blender's Python module: pip install bpy
# Every thing is made of PARTS. A part is what moves on its own on the page (a wing, a head, a star).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
from scipy.spatial import cKDTree
D = bpy.data
INK = '#2B2230'
C = dict(orange='#F07A3E', pink='#F283B9', magenta='#E33FDC', yellow='#F2BC24', violet='#7F6BFF', green='#2FC878', sky='#16B4F2', bark='#7A4A33', leaf='#4FBF4A', ink=INK, cream='#FFF3DC')

def srgb(h):
    h = C.get(h, h).lstrip('#'); q = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in q)

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = SPP; c.use_denoising = True
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#CFCBFF'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    def area(at, size, power, colour):
        l = D.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = srgb(colour); o = D.objects.new('a', l); o.location = at; o.rotation_euler = (Vector((0, 0, 0))-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
    area((-3.6, -4.2, 5.2), 2.4, 460, '#FFF1DA')      # the sun, high on the left and in front, warm
    area((4.6, -2.2, 1.2), 3.2, 90, '#BFD0FF')       # the sky on the shade side
    area((1.5, 4.5, 3.4), 2.0, 240, '#FFE3F2')       # a light behind, for the edge
    cam = D.cameras.new('c'); cam.angle = math.radians(FOV); k = D.objects.new('c', cam); s.collection.objects.link(k); s.camera = k; look(k, 0)

SPP = int(os.environ.get('SPP', 40)); FOV = 24.; DIST = 6.6; PARTS = {}
def look(k, elev):
    e = math.radians(elev); k.location = (0, -DIST*math.cos(e), DIST*math.sin(e)); k.rotation_euler = (-Vector(k.location)).to_track_quat('-Z', 'Y').to_euler()

def mat(colour, rough=.42, coat=.25, sss=.12, bump=0., name=None):
    n = name or f'{colour}|{rough}|{coat}'
    if n in D.materials: return D.materials[n]
    m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = srgb(colour)
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .3
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .06, .05); b.inputs['Subsurface Scale'].default_value = .6
    return m

def add(o, part, m=None, smooth=True):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == 'MESH': [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    PARTS.setdefault(part, dict(obs=[], pivot=(0, 0, 0)))['obs'].append(o); return o
def pivot(part, at): PARTS[part]['pivot'] = tuple(at)

def ball(part, at, r, m, seg=40, rot=(0, 0, 0)):
    r = (r, r, r) if isinstance(r, (int, float)) else r; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=1); me = D.meshes.new('ball'); bm.to_mesh(me); bm.free()
    o = D.objects.new('ball', me); o.scale = r; o.location = at; o.rotation_euler = rot; return add(o, part, m)

def tube(part, P, rad, m, res=8, caps=True):
    """A soft tube through points; rad a number or one a point."""
    cu = D.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = res; cu.use_fill_caps = caps; sp = cu.splines.new('NURBS'); sp.points.add(len(P)-1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 8
    R = [rad]*len(P) if isinstance(rad, (int, float)) else rad
    for q, p, r in zip(sp.points, P, R): q.co = (*p, 1); q.radius = r
    o = D.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); o = D.objects.new('tube', me); add(o, part, m)
    if caps: ball(part, P[0], R[0], m, 24); ball(part, P[-1], R[-1], m, 24)
    return o

def lathe(part, prof, m, seg=64, at=(0, 0, 0)):
    """prof: (radius, height) from the foot up."""
    bm = bmesh.new(); rings = [[bm.verts.new((r*math.cos(a), r*math.sin(a), z)) for a in np.linspace(0, 2*math.pi, seg, endpoint=False)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i+1) % seg], b[(i+1) % seg], b[i]))
    me = D.meshes.new('l'); bm.to_mesh(me); bm.free(); o = D.objects.new('lathe', me); o.location = at; return add(o, part, m)

def smoothpoly(P, n=10):
    """A closed Catmull-Rom through a few points."""
    P = np.array(P, float); out = []
    for i in range(len(P)):
        a, b, c, d = P[i-1], P[i], P[(i+1) % len(P)], P[(i+2) % len(P)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out)

def puff(part, polys, high, round_, m, vox=None, back=1., at=(0, 0, 0), bow=None):
    """A flat shape filled with air: polys in x,z (the first outside, the rest holes or more), as high as `high` where it is `round_` from its edge.
    bow(x,z) -> y pushes the middle surface forward or back."""
    polys = [np.asarray(p, float) for p in polys]; al = np.concatenate(polys); size = np.ptp(al, axis=0).max(); vox = vox or size/110
    cu = D.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = vox*1.6
    for p in polys:
        sp = cu.splines.new('POLY'); sp.points.add(len(p)-1); sp.use_cyclic_u = True
        for q, v in zip(sp.points, p): q.co = (v[0], v[1], 0, 1)
    o = D.objects.new('p', cu); bpy.context.scene.collection.objects.link(o); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o)
    o = D.objects.new('puff', me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = vox; me2 = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o)
    # how far every point is from the edge
    dense = []
    for p in polys:
        q = np.vstack([p, p[:1]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, L[-1], int(L[-1]/(vox*.35))+2); dense.append(np.c_[np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])])
    T = cKDTree(np.concatenate(dense)); v = np.empty(len(me2.vertices)*3); me2.vertices.foreach_get('co', v); v = v.reshape(-1, 3); d, _ = T.query(v[:, :2])
    k = np.clip(d/round_, 0, 1); h = high*np.sqrt(np.clip(1-(1-k)**2, 0, 1)); up = np.where(v[:, 2] >= 0, 1, -back); y = np.zeros(len(v)) if bow is None else bow(v[:, 0], v[:, 1])
    w = np.c_[v[:, 0]+at[0], -(up*h)+y+at[1], v[:, 1]+at[2]]; me2.vertices.foreach_set('co', w.ravel()); bm = bmesh.new(); bm.from_mesh(me2); [bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(6)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me2); bm.free(); me2.update()
    return add(D.objects.new('puff', me2), part, m)

def blend(part, obs, m, vox=.02, smooth=12):
    """Many soft shapes made into one skin, as clay is."""
    bpy.context.view_layer.update(); bm = bmesh.new()
    for o in obs:
        t = o.data.copy(); t.transform(o.matrix_world); bm.from_mesh(t)
        PARTS[part]['obs'].remove(o); D.objects.remove(o)
    me = D.meshes.new('b'); bm.to_mesh(me); bm.free(); o = D.objects.new('b', me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = .6
    me2 = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); return add(D.objects.new('blend', me2), part, m)

def star4(R, waist=.30, n=26):
    """The four-pointed star of the logo's family, its tips rounded."""
    P = []
    for i in range(4):
        a = math.pi/2+i*math.pi/2; tip = np.array([math.cos(a), math.sin(a)])*R; nx = np.array([math.cos(a+math.pi/2), math.sin(a+math.pi/2)])*R; mid = (tip/R+nx/R)*R*waist*.72
        for t in np.linspace(0, 1, n, endpoint=False): P.append((1-t)**2*tip+2*t*(1-t)*mid*.55+t*t*nx)
    return np.array(P)
