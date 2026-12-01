"""v2 stage 1 (headless Blender, read-only on the downloaded CC0 bundle): bake the Blender Studio realistic male at multires level 1 into
a single mesh, put it at the origin on the floor facing -Y at stature 1.72 m, save shyam_master_v2.blend, and render the head from the
front for landmark detection.
Run with --factory-startup --disable-autoexec. env: HBM_BLEND, OUT_BLEND, OUT_DIR, LEVEL (default 1), STATURE (default 1.72)"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["HBM_BLEND"], load_ui=False)
LEVEL, STATURE = int(E.get("LEVEL", 1)), float(E.get("STATURE", 1.72))
src = bpy.data.objects["GEO-body_male_realistic"]
mr = next(m for m in src.modifiers if m.type == "MULTIRES")
mr.levels = mr.render_levels = mr.sculpt_levels = LEVEL
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
V = np.array([v.co[:] for v in me.vertices])
print("V2 level", LEVEL, "verts", len(V), "faces", len(me.polygons), "uv layers", [u.name for u in me.uv_layers])
# move to the origin, feet on the floor, scale to the target stature
zmin = V[:, 2].min()
cx = (V[:, 0].min() + V[:, 0].max()) / 2
k = STATURE / (V[:, 2].max() - zmin)
V2 = np.c_[(V[:, 0] - cx) * k, V[:, 1] * k, (V[:, 2] - zmin) * k]
polys = [list(p.vertices) for p in me.polygons]
uv_src = me.uv_layers.active.data
uvs = np.array([l.uv[:] for l in uv_src], np.float32)
loops_per_poly = [len(p) for p in polys]

# a fresh file with only the body, so the bundle itself is never modified or re-saved
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
me2 = bpy.data.meshes.new("Body")
me2.from_pydata([tuple(v) for v in V2], [], polys)
uvl = me2.uv_layers.new(name="UVMap")
uvl.data.foreach_set("uv", uvs.ravel())
for p in me2.polygons:
    p.use_smooth = True
me2.update()
body = bpy.data.objects.new("Body", me2)
sc.collection.objects.link(body)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2 saved", E["OUT_BLEND"], "scale applied", round(k, 4))

# head render for landmark detection
os.makedirs(E["OUT_DIR"], exist_ok=True)
V = np.array([v.co[:] for v in body.data.vertices])
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.78, 0.56, 0.44)
sc.display.shading.show_cavity = False
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.color = (0.55, 0.55, 0.58)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
V = V2
head_top = V[:, 2].max()
cam.data.lens = 85
cam.location = (0.0, -1.5, head_top - 0.11)
cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x = sc.render.resolution_y = 1024
sc.render.filepath = os.path.join(E["OUT_DIR"], "hbm_head_front.png")
bpy.ops.render.render(write_still=True)
print("V2 head render done; head top z %.3f" % head_top)
