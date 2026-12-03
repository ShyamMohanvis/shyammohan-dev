import bpy
import math

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="Meshy_AI_Confident_Professiona_1104124423_texture.glb")

# Camera setup focusing on hands / waist level
cam_data = bpy.data.cameras.new("InspectCam")
cam = bpy.data.objects.new("InspectCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam

# Hand is around z=0, x=0.25 (left hand) and x=-0.2 (right hand)
# Let's take a close-up of the waist/hands area
cam.location = (0.0, -0.9, 0.05)
cam.rotation_euler = (math.radians(90), 0, 0)
cam_data.lens = 50

# Neutral 3-point lighting
light_data = bpy.data.lights.new("Key", 'SUN')
light_data.energy = 4.0
light = bpy.data.objects.new("Key", light_data)
light.rotation_euler = (math.radians(45), math.radians(30), 0)
bpy.context.scene.collection.objects.link(light)

fill_data = bpy.data.lights.new("Fill", 'SUN')
fill_data.energy = 2.0
fill = bpy.data.objects.new("Fill", fill_data)
fill.rotation_euler = (math.radians(60), math.radians(-45), 0)
bpy.context.scene.collection.objects.link(fill)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1200
scene.render.resolution_y = 900
scene.render.filepath = "assets/character/renders/meshy_hands_waist.jpg"

bpy.ops.render.render(write_still=True)
print("Rendered waist / hands front to assets/character/renders/meshy_hands_waist.jpg")

# Also render left hand close-up (x ~ 0.25)
cam.location = (0.35, -0.5, 0.05)
cam.rotation_euler = (math.radians(85), 0, math.radians(20))
scene.render.filepath = "assets/character/renders/meshy_left_hand_closeup.jpg"
bpy.ops.render.render(write_still=True)
print("Rendered left hand close-up")

# Also render right hand close-up (x ~ -0.2)
cam.location = (-0.30, -0.5, 0.05)
cam.rotation_euler = (math.radians(85), 0, math.radians(-20))
scene.render.filepath = "assets/character/renders/meshy_right_hand_closeup.jpg"
bpy.ops.render.render(write_still=True)
print("Rendered right hand close-up")
