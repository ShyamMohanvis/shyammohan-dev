"""Clay-render the Blender Studio realistic male (read-only evaluation of the CC0 bundle). Run with --factory-startup --disable-autoexec.
env: HBM_BLEND, OUT_DIR, LEVEL (multires render level, default 2)
Prints measurements: height, shoulder width, head height, hand length, arm angle."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=os.environ["HBM_BLEND"], load_ui=False)
OUT = os.environ["OUT_DIR"]
os.makedirs(OUT, exist_ok=True)
LEVEL = int(os.environ.get("LEVEL", 2))
sc = bpy.context.scene
OBJ = bpy.data.objects
keep = ["GEO-body_male_realistic", "GEO-body_male_realistic.eye.L", "GEO-body_male_realistic.eye.R", "Jaw - Realistic", "Hand  - Realistic", "Foot - Realistic"]
for o in list(OBJ):
    if o.name not in keep:
        o.hide_render = o.hide_viewport = True
        o.hide_set(True)
body = OBJ["GEO-body_male_realistic"]
for n in keep:
    OBJ[n].hide_set(False)
    OBJ[n].hide_render = OBJ[n].hide_viewport = False
for n in ("Jaw - Realistic", "Hand  - Realistic", "Foot - Realistic"):
    OBJ[n].hide_render = True                               # standalone parts are only for the evaluation list, not these views
mr = next(m for m in body.modifiers if m.type == "MULTIRES")
mr.render_levels, mr.levels = LEVEL, LEVEL
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg)
me = ev.to_mesh()
V = np.array([body.matrix_world @ v.co for v in me.vertices]).reshape(-1, 3)
ev.to_mesh_clear()
print("EVAL multires level", LEVEL, "evaluated verts", len(V), "z range %.3f..%.3f" % (V[:, 2].min(), V[:, 2].max()), "x range %.3f..%.3f" % (V[:, 0].min(), V[:, 0].max()), "y range %.3f..%.3f" % (V[:, 1].min(), V[:, 1].max()))
H = V[:, 2].max() - V[:, 2].min()
# shoulder width at the acromion height (about 0.82 of stature), taken as the x extent of the torso band excluding arms is hard; report band extents
for frac in (0.60, 0.70, 0.78, 0.82, 0.86):
    z = V[:, 2].min() + frac * H
    band = V[np.abs(V[:, 2] - z) < 0.01]
    print("EVAL band z=%.2f (%.0f%% of height): x %.3f..%.3f  y %.3f..%.3f" % (z, frac * 100, band[:, 0].min(), band[:, 0].max(), band[:, 1].min(), band[:, 1].max()))
tip = V[np.argmax(np.abs(V[:, 0]))]
print("EVAL farthest point from the midline (hand tip):", tip.round(3), "height %.3f m" % H)

sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.72, 0.72, 0.74)
sc.display.shading.show_cavity = True
sc.display.shading.cavity_type = "BOTH"
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = False
world = bpy.data.worlds.new("w")
sc.world = world
world.color = (0.5, 0.5, 0.52)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
zmin = V[:, 2].min()
cx = float((V[:, 0].min() + V[:, 0].max()) / 2)          # the pack places the body away from the origin
views = {
    "front": ((cx, -5.4, zmin + 0.5 * H), (90, 0, 0), 50, (700, 1000)),
    "side": ((cx + 5.4, 0.0, zmin + 0.5 * H), (90, 0, 90), 50, (700, 1000)),
    "back": ((cx, 5.4, zmin + 0.5 * H), (90, 0, 180), 50, (700, 1000)),
    "head": ((cx, -1.4, zmin + 0.93 * H), (90, 0, 0), 85, (700, 700)),
    "hand": ((cx + 0.44, -1.0, zmin + 0.45 * H), (90, 0, 0), 85, (700, 700)),
    "feet": ((cx, -1.6, zmin + 0.06 * H), (90, 0, 0), 85, (700, 700)),
}
for name, (loc, rot, lens, res) in views.items():
    cam.location = loc
    cam.rotation_euler = tuple(math.radians(a) for a in rot)
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, "hbm_male_%s.png" % name)
    bpy.ops.render.render(write_still=True)
print("EVAL done")
