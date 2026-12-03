import os, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=os.environ["HBM_BLEND"], load_ui=False)
o = bpy.data.objects["GEO-body_male_realistic"]
uv = o.data.uv_layers.active.data
a = np.array([l.uv[:] for l in uv])
print("UV bounds u %.3f..%.3f v %.3f..%.3f" % (a[:,0].min(), a[:,0].max(), a[:,1].min(), a[:,1].max()))
tiles = {}
for u, v in a: tiles[(int(np.floor(u)), int(np.floor(v)))] = tiles.get((int(np.floor(u)), int(np.floor(v))), 0) + 1
print("UV tiles (u,v):count", tiles)
V = np.array([v.co[:] for v in o.data.vertices])
print("object location", tuple(o.location), "scale", tuple(o.scale), "origin-based z range %.3f..%.3f" % (V[:,2].min(), V[:,2].max()))
mr = [m for m in o.modifiers if m.type == "MULTIRES"][0]
print("multires levels", mr.levels, mr.sculpt_levels, mr.render_levels, mr.total_levels)
