"""Full-body bright-studio review renders of a v2 file: front, three-quarter, side, back, face, clothing. env: IN_BLEND, OUT_DIR, TAG, SAMPLES, SIZE"""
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
for n in (() if E.get("OLD") == "1" else ("FBHead", "fbCamera")):
    if n in bpy.data.objects:
        bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = True
setup_cycles(int(E.get("SAMPLES", 48)))
S_ = int(E.get("SIZE", 700))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
pivot = bpy.data.objects.get("turntable") or bpy.data.objects.new("turntable", None)
if pivot.name not in sc.collection.objects:
    sc.collection.objects.link(pivot)
for o in bpy.data.objects:
    if o.type in {"MESH", "CURVES", "ARMATURE"} and o.parent is None and not o.name.startswith("studio_"):
        o.parent = pivot
FLOOR = float(E.get("FLOOR", -0.012))
VIEWS = [("front", 0, 4.9, (0, 0, 0.88), (S_, int(S_ * 1.35))), ("three_q", 35, 4.9, (0, 0, 0.88), (S_, int(S_ * 1.35))), ("side", 90, 4.9, (0, 0, 0.88), (S_, int(S_ * 1.35))),
         ("back", 180, 4.9, (0, 0, 0.88), (S_, int(S_ * 1.35))), ("face", 0, 1.1, (0, -0.05, 1.59), (S_, S_)), ("face_q", 38, 1.1, (0, -0.05, 1.59), (S_, S_)),
         ("clothing", 25, 2.2, (0, 0, 1.18), (S_, S_)), ("clothing2", -30, 2.2, (0, 0, 1.18), (S_, S_))]
os.makedirs(E["OUT_DIR"], exist_ok=True)
for view, yaw, dist, ctr, res in VIEWS:
    if E.get("ONLY") and view not in E["ONLY"].split(","):
        continue
    pivot.rotation_euler = (0, 0, math.radians(yaw))
    cam.data.lens = 85
    cc = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Vector(ctr)
    cam.location = cc + Vector((0, -dist, 0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    studio_v2(cam, cc, floor_z=FLOOR, key_scale=0.38)
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "rev"), view))
    bpy.ops.render.render(write_still=True)
print("V2R done")
