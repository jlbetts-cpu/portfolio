# python3 render.py <thing> <out.png> [turn] [size] [elev]   one picture of a thing, plain, as it is modelled
import sys, math, time
from things import *
def turnable(deg):
    e = D.objects.new('turn', None); bpy.context.scene.collection.objects.link(e)
    for p in PARTS.values():
        for o in p['obs']: o.parent = e
    e.rotation_euler = (0, 0, math.radians(deg)); return e
if __name__ == '__main__':
    n, out = sys.argv[1:3]; t = time.time(); clear(); ALL[n](); turnable(float(sys.argv[3]) if len(sys.argv) > 3 else 0); s = bpy.context.scene; r = s.render; r.resolution_x = r.resolution_y = int(sys.argv[4]) if len(sys.argv) > 4 else 640; look(s.camera, float(sys.argv[5]) if len(sys.argv) > 5 else 8); r.filepath = out; bpy.ops.render.render(write_still=True); print(n, round(time.time()-t, 1), 's', sum(len(o.data.vertices) for p in PARTS.values() for o in p['obs']))
