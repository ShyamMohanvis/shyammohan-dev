import bpy
import math
import os

# Clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/shyam_final_candidate.glb")

# Find rig and mesh
rig = None
mesh_obj = None
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        rig = obj
    elif obj.type == 'MESH':
        mesh_obj = obj

print(f"Loaded: Rig={rig.name if rig else None}, Mesh={mesh_obj.name if mesh_obj else None}")

# Camera setup
cam_data = bpy.data.cameras.new("StudioCam")
cam = bpy.data.objects.new("StudioCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
cam_data.lens = 65

# 3-point Studio Lighting
key_data = bpy.data.lights.new("Key", 'SUN')
key_data.energy = 3.5
key = bpy.data.objects.new("Key", key_data)
key.rotation_euler = (math.radians(50), math.radians(25), math.radians(35))
bpy.context.scene.collection.objects.link(key)

fill_data = bpy.data.lights.new("Fill", 'SUN')
fill_data.energy = 2.0
fill = bpy.data.objects.new("Fill", fill_data)
fill.rotation_euler = (math.radians(65), math.radians(-35), math.radians(-45))
bpy.context.scene.collection.objects.link(fill)

rim_data = bpy.data.lights.new("Rim", 'SUN')
rim_data.energy = 3.0
rim = bpy.data.objects.new("Rim", rim_data)
rim.rotation_euler = (math.radians(-45), math.radians(180), 0)
bpy.context.scene.collection.objects.link(rim)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200

# Center of character is around z=0.9
target_z = 0.9
dist = 3.2

out_dir = r"D:\shyammohan-dev\docs\visual-qa\test1"
os.makedirs(out_dir, exist_ok=True)

views = [
    ("front", 0.0, 0.9),
    ("three_quarter", 35.0, 0.9),
    ("side", 90.0, 0.9),
    ("rear", 180.0, 0.9),
]

for name, angle_deg, height in views:
    rad = math.radians(angle_deg)
    # camera circles around character
    cam_x = dist * math.sin(rad)
    cam_y = -dist * math.cos(rad)
    cam.location = (cam_x, cam_y, height)
    
    # point at (0, 0, target_z)
    dx = -cam_x
    dy = -cam_y
    dz = target_z - height
    yaw = math.atan2(dx, -dy)
    pitch = math.atan2(dz, math.sqrt(dx*dx + dy*dy))
    cam.rotation_euler = (math.radians(90) - pitch, 0, yaw)
    
    scene.render.filepath = os.path.join(out_dir, f"test1_pose_{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {name} to {scene.render.filepath}")

