import bpy
import os
import math
import numpy as np
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/meshy_animated.blend")
sc = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["MeshyBody"]

# Ensure camera
cam_data = bpy.data.cameras.new("WalkCam")
cam = bpy.data.objects.new("WalkCam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 45

# Ensure neutral studio lighting from v2_studio
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
studio_v2(cam, Vector((0, 0, 0.0)), floor_z=-0.952, ambient=0.7)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 480
sc.render.resolution_y = 640

# Action
walk_act = bpy.data.actions["Walk"]
rig.animation_data.action = walk_act
frame_start, frame_end = int(walk_act.frame_range[0]), int(walk_act.frame_range[1])
print(f"Walk action frames: {frame_start} to {frame_end}")

out_base = r"D:\shyammohan-dev\docs\visual-qa\walk_audit"
os.makedirs(out_base, exist_ok=True)

views = [
    ("front", 0.0, (0, -3.2, 0.0), (math.radians(90), 0, 0)),
    ("side", 90.0, (3.2, 0, 0.0), (math.radians(90), 0, math.radians(90))),
    ("rear", 180.0, (0, 3.2, 0.0), (math.radians(90), 0, math.radians(180))),
]

# Render keyframes across the cycle
frames_to_sample = list(range(frame_start, frame_end + 1, max(1, (frame_end - frame_start) // 8)))
print("Sampling frames:", frames_to_sample)

for vname, yaw, loc, rot in views:
    cam.location = loc
    cam.rotation_euler = rot
    v_dir = os.path.join(out_base, vname)
    os.makedirs(v_dir, exist_ok=True)
    for f in frames_to_sample:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(v_dir, f"frame_{f:02d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"Rendered {vname} walk frames to {v_dir}")
