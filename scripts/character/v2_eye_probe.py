"""Probe the eye pockets of the new head: depth map seen from the front around each eye globe centre (headless Blender, read-only)."""
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

bpy.ops.wm.open_mainfile(filepath=os.environ["IN_BLEND"])
body, fb = bpy.data.objects["Body"], bpy.data.objects["FBHead"]
M = fb.matrix_basis.copy()                    # saved alignment (loc/rot/scale); matrix_world can be stale right after loading
meta = json.load(open(r"D:/shyammohan-dev/assets/character/blender_source/shyam_human_v02a_eyes.json"))
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
out = {}
for k in ("R", "L"):
    C = M @ Vector(meta["globe_C"][k])
    P = M @ Vector(meta["iris_P"][k])
    print("V2E eye", k, "globe centre", tuple(round(x, 4) for x in C), "iris surface point", tuple(round(x, 4) for x in P), "radius mm %.2f" % (meta["eye_radius_units"] * M.to_scale()[0] * 1000))
    xs = np.arange(-0.024, 0.0241, 0.0005)
    zs = np.arange(-0.016, 0.0161, 0.0005)
    D = np.full((len(zs), len(xs)), np.nan)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            loc, nor, idx, dist = bvh.ray_cast(Vector((C.x + x, C.y - 0.2, C.z + z)), Vector((0, 1, 0)))
            if loc is not None:
                D[i, j] = loc.y - C.y
    out[k] = D
    print("V2E depth rel. to globe centre (mm): min %.1f p10 %.1f median %.1f p90 %.1f max %.1f" % tuple(np.nanpercentile(D, q) * 1000 for q in (0, 10, 50, 90, 100)))
np.savez(os.environ["OUT_NPZ"], R=out["R"], L=out["L"])
