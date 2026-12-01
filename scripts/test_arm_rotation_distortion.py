import bpy
import math
import numpy as np
from mathutils import Vector, Euler

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/meshy_animated.blend")
sc = bpy.context.scene
rig = bpy.data.objects["Armature"]
body = bpy.data.objects["MeshyBody"]

# Ensure camera
cam_data = bpy.data.cameras.new("DistortCam")
cam = bpy.data.objects.new("DistortCam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 50
cam.location = (0, -1.2, 0.1)
cam.rotation_euler = (math.radians(90), 0, 0)

# Neutral lighting
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
studio_v2(cam, Vector((0, 0, 0.1)), floor_z=-0.952, ambient=0.7)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 800
sc.render.resolution_y = 600

# Put rig in pose mode and rotate upper arms outward by 25 degrees
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')

# Try rotating upper arms
for side, sgn in (("L", 1), ("R", -1)):
    bname = "upperarm01." + side
    if bname in rig.pose.bones:
        pb = rig.pose.bones[bname]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, math.radians(25 * sgn), 0)

bpy.context.view_layer.update()

out_path = r"D:\shyammohan-dev\docs\visual-qa\test4_arm_distortion.png"
sc.render.filepath = out_path
bpy.ops.render.render(write_still=True)
print("Rendered arm rotation test to", out_path)
