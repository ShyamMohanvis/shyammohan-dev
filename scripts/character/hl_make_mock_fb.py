"""Headless Blender: build a STAND-IN for a FaceBuilder project so the post-trial harness can be tested before the trial starts.

Head = the v05 bare head; cameras = the fitted camera of each staged photo, with the photo as camera background (as FaceBuilder keeps it).
NOT a FaceBuilder result: used only to prove inspect/render/compare work.   env: FIT_WORK, TAG, PHOTOS (staged photo dir), OUT_BLEND, SRC_BLEND
"""
import json
import os
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector

E = os.environ
W, TAG = E["FIT_WORK"], E.get("TAG", "v05")
bpy.ops.wm.open_mainfile(filepath=E["SRC_BLEND"])
for ob in list(bpy.data.objects):
    if ob.type in ("LIGHT", "CAMERA", "CURVES"):
        bpy.data.objects.remove(ob, do_unlink=True)
F = np.load(os.path.join(W, f"fit_{TAG}.npz"), allow_pickle=True)
cen = np.array(json.load(open(os.path.join(W, f"fit_{TAG}_cen.json")))["cen"])
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
names = [str(n) for n in F["view_names"]]


def rodrigues(r):
    th = float(np.linalg.norm(r))
    k = np.asarray(r, float) / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1536, 2048
made = 0
for fn in sorted(os.listdir(E["PHOTOS"])):
    m = re.search(r"_(\d{6})\.jpg$", fn)
    if not m:
        continue
    pid = "20260105_" + m.group(1)
    if pid + ".jpg" not in names:
        continue
    i = names.index(pid + ".jpg")
    R = rodrigues(F["rv"][i])
    Rc = B.T @ R.T @ np.diag([1, -1, -1])
    loc = cen - B.T @ R.T @ F["tv"][i]
    cd = bpy.data.cameras.new(f"fbCamera_{made}")
    cd.sensor_width, cd.sensor_fit, cd.lens = 36.0, "AUTO", 26.0          # FaceBuilder convention: 36 mm film back on the long side
    cam = bpy.data.objects.new(f"fbCamera_{made}", cd)
    sc.collection.objects.link(cam)
    cam.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix([[*Rc[0], 0], [*Rc[1], 0], [*Rc[2], 0], [0, 0, 0, 1]])
    img = bpy.data.images.load(os.path.join(E["PHOTOS"], fn))
    cd.show_background_images = True
    bg = cd.background_images.new()
    bg.image = img
    made += 1
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("RESULT_JSON " + json.dumps({"mock_cameras": made, "out": E["OUT_BLEND"]}))
