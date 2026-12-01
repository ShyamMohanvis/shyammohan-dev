"""Headless Blender: final Cycles stills of the rigged production character (posed clips, full body) and the face close-up.

env: IN_BLEND (v05a_rigged), OUT_DIR, SAMPLES
"""
import math
import os

import bpy
from mathutils import Vector

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
OUT = E["OUT_DIR"]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
rig = bpy.data.objects["Armature"]
setup_cycles(int(E.get("SAMPLES", 96)))
cam = bpy.data.objects.new("FinalCam", bpy.data.cameras.new("FinalCam"))
sc.collection.objects.link(cam)
sc.camera = cam


def shot(name, clip, frame, loc, rot, lens, res, centre=Vector((0, 0, 0.95))):
    rig.animation_data.action = bpy.data.actions[clip]
    sc.frame_set(frame)
    cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = tuple(math.radians(a) for a in rot)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], 100
    studio(cam, centre)
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)


FULL = ((0, -6.2, 0.95), (90, 0, 0), 50, (900, 1500))
shot("final_idle_front", "Idle", 1, *FULL)
shot("final_idle_left45", "Idle", 1, (4.4, -4.4, 0.95), (90, 0, 45), 50, (900, 1500))
shot("final_idle_right45", "Idle", 1, (-4.4, -4.4, 0.95), (90, 0, -45), 50, (900, 1500))
shot("final_wave", "Wave", 13, *FULL)
shot("final_celebrate", "Celebrate", 10, *FULL)
shot("final_walk", "Walk", 9, (4.4, -4.4, 0.95), (90, 0, 45), 50, (900, 1500))
face_c = Vector((0, -0.12, 1.65))
shot("final_face_front", "Idle", 1, (0, -1.05, 1.66), (90, 0, 0), 85, (1200, 1200), face_c)
shot("final_face_left45", "Idle", 1, (0.74, -0.86, 1.66), (90, 0, 40), 85, (1200, 1200), face_c)
shot("final_face_profile", "Idle", 1, (1.05, -0.12, 1.66), (90, 0, 90), 85, (1200, 1200), face_c)
shot("final_eyes_glasses", "Idle", 1, (0, -0.75, 1.665), (90, 0, 0), 120, (1400, 700), face_c)
print("RESULT_JSON done")
