"""Studio renders of the rigged Meshy candidate in the bright neutral three-point studio (headless Blender).
Views: full-body front / three-quarter / side / back, face, eyes + glasses, clothing detail, walking pose (Walk clip), victory pose (Celebrate clip), and face crops at +-35 and +-90 deg
for the photo comparisons. env: IN_BLEND (meshy_animated.blend), OUT_DIR, TAG, SAMPLES, SIZE, BASECOLOR (optional replacement base colour map), ONLY (comma list)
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
OBJ = bpy.data.objects
rig, body = OBJ["Armature"], OBJ["MeshyBody"]
if E.get("BASECOLOR"):
    mat = body.data.materials[0]
    node = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name == "Image_0")
    img = bpy.data.images.load(E["BASECOLOR"])
    img.colorspace_settings.name = "sRGB"
    node.image = img
    print("MFR base colour map replaced by", E["BASECOLOR"])
for o in list(OBJ):
    if o.type in ("CAMERA", "LIGHT"):
        OBJ.remove(o, do_unlink=True)
setup_cycles(int(E.get("SAMPLES", 64)))
S_ = int(E.get("SIZE", 720))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
ZMIN, ZMAX = -0.952, 0.948
H = ZMAX - ZMIN
HEAD = Vector((0.02, -0.02, ZMAX - 0.105))
MID = Vector((0.0, 0.0, ZMIN + H * 0.5))
acts = {a.name: a for a in bpy.data.actions}
rig.animation_data_create()


def pose(clip, frame):
    rig.animation_data.action = acts[clip]
    sc.frame_set(frame)


VIEWS = [  # name, yaw, distance, centre, resolution, (clip, frame)
    ("front", 0, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Idle", 1)), ("three_q", 35, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Idle", 1)),
    ("side", 90, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Idle", 1)), ("back", 180, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Idle", 1)),
    ("face", 0, 1.1, HEAD, (S_, S_), ("Idle", 1)), ("eyes", 0, 0.5, HEAD + Vector((0, 0, 0.012)), (S_, S_), ("Idle", 1)),
    ("clothing", 25, 2.1, Vector((0.0, 0.0, 0.30)), (S_, S_), ("Idle", 1)),
    ("walking", 35, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Walk", 8)), ("victory", 0, H * 2.95, MID, (S_, int(S_ * 1.35)), ("Celebrate", 10)),
    ("face_p35", 35, 1.1, HEAD, (S_, S_), ("Idle", 1)), ("face_m35", -35, 1.1, HEAD, (S_, S_), ("Idle", 1)),
    ("face_p90", 90, 1.1, HEAD, (S_, S_), ("Idle", 1)), ("face_m90", -90, 1.1, HEAD, (S_, S_), ("Idle", 1)),
]
for a in [int(v) for v in E.get("EXTRA", "").split(",") if v]:                   # face crops at the head angles of the reference photos, both signs
    VIEWS += [("face_p%d" % a, a, 1.1, HEAD, (S_, S_), ("Idle", 1)), ("face_m%d" % a, -a, 1.1, HEAD, (S_, S_), ("Idle", 1))]
os.makedirs(E["OUT_DIR"], exist_ok=True)
for view, yaw, dist, ctr, res, (clip, frame) in VIEWS:
    if E.get("ONLY") and view not in E["ONLY"].split(","):
        continue
    pose(clip, frame)
    rig.rotation_euler = (0, 0, math.radians(yaw))
    cr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ ctr
    cam.data.lens = 85
    cam.location = cr + Vector((0, -dist, 0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    studio_v2(cam, cr, floor_z=ZMIN, key_scale=0.38)
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "final"), view))
    bpy.ops.render.render(write_still=True)
print("MFR done")
