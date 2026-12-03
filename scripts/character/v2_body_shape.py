"""v2 stage 5 (headless Blender): slim the athletic Blender Studio body toward the person in the photographs.

A smooth height-dependent scale (x about the midline, y about the local front-back centre) reduces shoulder breadth, torso depth and limb girth; the neck and head
blend back to 1.0 so the conformed face, eyes and hair are untouched. Measurements before/after are printed. The saved file keeps everything that was in IN_BLEND.
env: IN_BLEND, OUT_BLEND, OUT_DIR (optional review renders), TAG
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
body = bpy.data.objects["Body"]
me = body.data
V = np.array([v.co[:] for v in me.vertices])

Z_K = [0.00, 0.10, 0.35, 0.75, 0.95, 1.15, 1.30, 1.40, 1.46, 1.52]
SX = [0.95, 0.94, 0.93, 0.92, 0.90, 0.87, 0.86, 0.88, 0.95, 1.00]
SY = [1.00, 1.00, 0.96, 0.95, 0.93, 0.92, 0.92, 0.95, 0.98, 1.00]
sx = np.interp(V[:, 2], Z_K, SX)
sy = np.interp(V[:, 2], Z_K, SY)

# front-back centre of the torso/legs per height (arms and hands excluded)
bins = np.arange(0.0, 1.55, 0.05)
yc = np.zeros(len(bins) - 1)
for i in range(len(bins) - 1):
    sel = (V[:, 2] >= bins[i]) & (V[:, 2] < bins[i + 1]) & (np.abs(V[:, 0]) < 0.17)
    yc[i] = (V[sel, 1].min() + V[sel, 1].max()) / 2 if sel.any() else 0.0
yref = np.interp(V[:, 2], (bins[:-1] + bins[1:]) / 2, yc)


def widths(P, tag):
    out = []
    for z in (0.25, 0.60, 0.95, 1.10, 1.25, 1.35, 1.42):
        band = P[np.abs(P[:, 2] - z) < 0.012]
        out.append("z=%.2f: x %.3f (%.3f wide), y %.3f deep" % (z, np.ptp(band[:, 0]) / 2, np.ptp(band[:, 0]), np.ptp(band[:, 1])))
    print("V2S", tag, " | ".join(out))


widths(V, "before")
V2 = V.copy()
V2[:, 0] = V[:, 0] * sx
V2[:, 1] = yref + (V[:, 1] - yref) * sy
for v, p in zip(me.vertices, V2):
    v.co = Vector(p)
me.update()
widths(V2, "after ")
print("V2S bideltoid (z 1.30-1.40 band) %.3f m, stature %.3f m" % (np.ptp(V2[(V2[:, 2] > 1.30) & (V2[:, 2] < 1.40), 0]), V2[:, 2].max()))
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2S saved", E["OUT_BLEND"])

if E.get("OUT_DIR"):
    setup_cycles(int(E.get("SAMPLES", 32)))
    sc.render.resolution_x, sc.render.resolution_y = 600, 900
    for n in ("FBHead", "fbCamera"):
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens = 85
    sc.camera = cam
    pivot = bpy.data.objects.get("turntable") or bpy.data.objects.new("turntable", None)
    if pivot.name not in sc.collection.objects:
        sc.collection.objects.link(pivot)
    for o in bpy.data.objects:
        if o.type in {"MESH", "CURVES"} and o.parent is None and not o.name.startswith("studio_"):
            o.parent = pivot
    centre = Vector((0, 0, 0.90))
    for view, yaw in (("front", 0), ("three_q", 35), ("side", 90)):
        pivot.rotation_euler = (0, 0, math.radians(yaw))
        cam.location = centre + Vector((0, -4.9, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
        bpy.context.view_layer.update()
        studio_v2(cam, centre, floor_z=0.0, key_scale=0.35)
        sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "shape"), view))
        bpy.ops.render.render(write_still=True)
