import bpy
import os
import math
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
p = os.path.abspath('assets-src/blender-studio-hbm/extracted/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend')
with bpy.data.libraries.load(p) as (data_from, data_to):
    data_to.objects = ['Hand  - Realistic']

hand = data_to.objects[0]
sc = bpy.context.scene
sc.collection.objects.link(hand)

# Add basic material
mat = bpy.data.materials.new("SkinTest")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.83, 0.64, 0.45, 1.0)
bsdf.inputs["Roughness"].default_value = 0.4
hand.data.materials.append(mat)

# Add camera
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 75
cam.location = (0, -0.6, -0.06)
cam.rotation_euler = (math.radians(90), 0, 0)

# Add light
light_data = bpy.data.lights.new("Sun", type='SUN')
light_data.energy = 3.0
light = bpy.data.objects.new("Sun", light_data)
sc.collection.objects.link(light)
light.rotation_euler = (math.radians(45), math.radians(30), 0)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 512
sc.render.resolution_y = 512
out = os.path.abspath('docs/visual-qa/hand_preview.png')
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("Hand preview rendered to", out)

