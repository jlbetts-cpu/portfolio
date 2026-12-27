# The curtain itself: one half of it, hung in Blender in the same rose velvet as the little stage's, then painted down its folds.
# python3 cloth.py <out.png> [wide] [high]      the left half. Its right edge is the edge that leads; the page mirrors it for the right half.
import sys, os, math, numpy as np
import place as pl, kit
from place import *
if __name__ == '__main__':
    out = sys.argv[1]; w, h = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1320, 1200)
    kit.SPP = 32; clear(); W, T = 3.3, 3.0; nu, nv = 1100, 200; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    # folds of different widths, each one wandering a little as it falls, and a leading edge turned back on itself
    gaps = np.array([.9, 1.25, .8, 1.1, 1.35, .85, 1.15, .95, 1.2, .8, 1.05, 1.0]); k = np.r_[0, np.cumsum(gaps)]/gaps.sum(); n = len(gaps)
    s = u+.0085*np.sin(v*3.1+u*23)+.004*np.sin(v*7.3+u*41); ph = np.interp(s, k, np.arange(n+1)); a = 2*math.pi*ph; fold = np.sin(a); sharp = np.sign(fold)*np.abs(fold)**.86; depth = .105+.03*np.sin(np.floor(ph)*2.4)+.02*v
    Y = -depth*sharp-.022*np.sin(2.7*a+v*3)*(.4+.6*v); X = -W/2+u*W+.026*np.sin(2*a); Z = T/2+.06-(T+.02)*v-.018*sharp*v
    c = mixc(np.repeat(L('#C9274F')[None], nu*nv, 0), L('#7A0F38'), .82*ss(.35, -.9, sharp.ravel())); c = mixc(c, L('#F0587C'), .42*ss(.55, 1., sharp.ravel())); vv = v.ravel(); c = mixc(c, L('#F0B338'), ss(.918, .922, vv)*(vv < .972)); c = mixc(c, L('#C98420'), .7*ss(.2, -.9, sharp.ravel())*ss(.918, .922, vv)*(vv < .972)); c = mixc(c, L('#F0B338'), .9*(ss(.900, .902, vv)*(vv < .908)))
    m = tinted(.66, 0, 0, 'velvet'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value = .55; i = (np.arange(nv-1)[:, None]*nu+np.arange(nu-1)).ravel(); mesh('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[i, i+1, i+nu+1, i+nu], c, m); box((0, .5, 0), (9, .05, 9), mat('#4A0A26', .9, 0))
    pl.H.update(sun=('#FFE6D2', 3.6, (4.5, -5, 5.5)), sky=('#E3C6E6', .62)); light('noon'); sc = bpy.context.scene; cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = W*.985; cam.location = (0, -8, 0); cam.rotation_euler = (math.radians(90), 0, 0); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = int(os.environ.get('SPP', 40)); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('cloth s')
