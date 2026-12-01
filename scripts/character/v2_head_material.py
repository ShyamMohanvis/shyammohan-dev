"""v2 stage 3c (headless Blender): skin materials on the new head and a bright-studio review render of the face.
env: IN_BLEND, ALBEDO, OUT_BLEND, OUT_DIR, TAG (file prefix)"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
body = bpy.data.objects["Body"]
for n in ("FBHead", "fbCamera"):
    if n in bpy.data.objects:                       # the FaceBuilder reference stays in the file but must not render (it overlapped the new head)
        bpy.data.objects[n].hide_render = True
        bpy.data.objects[n].hide_viewport = True
me = body.data
V = np.array([v.co[:] for v in me.vertices])
Z = np.load(r"D:/shyammohan-dev/assets/character/blender_source/_work/v2/v2_head_arrays.npz")
is_head = Z["is_head"]
img = bpy.data.images.load(E["ALBEDO"])
img.colorspace_settings.name = "sRGB"


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


base_srgb = np.array([float(x) for x in E.get("SKIN_SRGB", "150,117,103").split(",")]) / 255
head_mat = skin_material("Skin_Head", img, 1.0, sss=0.35)
body_mat = skin_material("Skin_Body", None, 1.0, sss=0.35, flat_color=(*lin(base_srgb), 1))
me.materials.clear()
me.materials.append(head_mat)
me.materials.append(body_mat)
for p in me.polygons:
    p.material_index = 0 if is_head[p.index] else 1
    p.use_smooth = True
me.update()
setup_cycles(int(E.get("SAMPLES", 64)))
sc = bpy.context.scene
sc.render.resolution_x = sc.render.resolution_y = int(E.get("RES", 900))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.lens = 85
sc.camera = cam
chin_z = float(Z["chin_z"])
centre = Vector((0.0, -0.05, chin_z + 0.075))
os.makedirs(E["OUT_DIR"], exist_ok=True)
from mathutils import Matrix
for view, yaw, dist in (("front", 0, 1.0), ("three_q", 38, 1.0), ("profile", 90, 1.0), ("back", 180, 1.2)):
    body.rotation_euler = (0, 0, math.radians(yaw))
    c = Matrix.Rotation(math.radians(yaw), 3, "Z") @ centre
    cam.location = c + Vector((0, -dist, 0.0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    studio_v2(cam, c, floor_z=0.0, key_scale=float(E.get("KEY", 1.0)))
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "face"), view))
    bpy.ops.render.render(write_still=True)
body.rotation_euler = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2M done")
