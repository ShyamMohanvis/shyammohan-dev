import bpy
import mathutils
import math
import os
import shutil

print("=== RENDER HYBRID AUDIT IMAGES ===")

out_dir = os.path.abspath("docs/visual-qa/hybrid_audit")
os.makedirs(out_dir, exist_ok=True)

def setup_studio():
    # Remove existing cameras and lights
    for obj in list(bpy.data.objects):
        if obj.type in ('CAMERA', 'LIGHT'):
            bpy.data.objects.remove(obj, do_unlink=True)
            
    # Key light
    key_data = bpy.data.lights.new(name="KeyLight", type='AREA')
    key_data.energy = 450.0
    key_data.size = 2.0
    key_data.color = (1.0, 0.98, 0.95)
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    key_obj.location = (1.2, -1.8, 2.2)
    key_obj.rotation_euler = (math.radians(55), math.radians(0), math.radians(30))
    bpy.context.collection.objects.link(key_obj)
    
    # Fill light
    fill_data = bpy.data.lights.new(name="FillLight", type='AREA')
    fill_data.energy = 220.0
    fill_data.size = 2.5
    fill_data.color = (0.92, 0.95, 1.0)
    fill_obj = bpy.data.objects.new("FillLight", fill_data)
    fill_obj.location = (-1.5, -1.5, 1.8)
    fill_obj.rotation_euler = (math.radians(50), math.radians(0), math.radians(-40))
    bpy.context.collection.objects.link(fill_obj)
    
    # Rim light
    rim_data = bpy.data.lights.new(name="RimLight", type='SPOT')
    rim_data.energy = 600.0
    rim_data.spot_size = math.radians(65)
    rim_data.color = (1.0, 0.95, 0.88)
    rim_obj = bpy.data.objects.new("RimLight", rim_data)
    rim_obj.location = (0.0, 1.8, 2.5)
    rim_obj.rotation_euler = (math.radians(-130), math.radians(0), math.radians(0))
    bpy.context.collection.objects.link(rim_obj)
    
    # Background / World
    if not bpy.context.scene.world:
        bpy.context.scene.world = bpy.data.worlds.new("World")
    bpy.context.scene.world.use_nodes = True
    bg_node = bpy.context.scene.world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.08, 0.09, 0.11, 1.0)
        bg_node.inputs["Strength"].default_value = 0.5
        
    # Render settings
    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 1024
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.image_settings.color_mode = 'RGBA'

def render_view(cam_pos, target_pos, filename, fov=45):
    cam_data = bpy.data.cameras.new(name="RenderCam")
    cam_data.angle = math.radians(fov)
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    cam_obj.location = cam_pos
    
    # Point camera at target
    direction = mathutils.Vector(target_pos) - mathutils.Vector(cam_pos)
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    
    filepath = os.path.join(out_dir, filename)
    bpy.context.scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {filepath}")
    
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)

# ========================================================
# 1. RENDER HYBRID CHARACTER
# ========================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
hybrid_path = os.path.abspath("public/models/shyam_grab3d_hybrid_candidate.glb")
bpy.ops.import_scene.gltf(filepath=hybrid_path)
setup_studio()

arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
arm.animation_data_create()

# Neutral Static Views (Rest pose / no action)
arm.animation_data.action = None

# A. Close-up Face
render_view((0.0, -0.75, 1.62), (0.0, 0.0, 1.62), "hybrid_close_face.png", fov=30)
# B. Three-quarter Face / Upper Body
render_view((-0.7, -1.0, 1.58), (0.0, 0.0, 1.52), "hybrid_three_quarter.png", fov=35)
# C. Front Upper Body
render_view((0.0, -1.3, 1.52), (0.0, 0.0, 1.48), "hybrid_front.png", fov=35)
# D. Left Profile (character's left)
render_view((1.3, 0.0, 1.52), (0.0, 0.0, 1.48), "hybrid_left_profile.png", fov=35)
# E. Right Profile (character's right)
render_view((-1.3, 0.0, 1.52), (0.0, 0.0, 1.48), "hybrid_right_profile.png", fov=35)
# F. Rear (neck seam and hair back inspection)
render_view((0.0, 1.3, 1.52), (0.0, 0.0, 1.48), "hybrid_rear.png", fov=35)
# G. Full Body Front
render_view((0.0, -3.2, 0.95), (0.0, 0.0, 0.90), "hybrid_full_body.png", fov=38)

# Animation Poses
# 1. Idle Pose (Frame 15)
act_idle = bpy.data.actions.get("Idle")
if act_idle:
    arm.animation_data.action = act_idle
    bpy.context.scene.frame_set(15)
    render_view((-0.8, -2.8, 1.05), (0.0, 0.0, 0.95), "hybrid_pose_idle.png", fov=38)

# 2. Walk Pose (Frame 12 - mid-stride)
act_walk = bpy.data.actions.get("Walk")
if act_walk:
    arm.animation_data.action = act_walk
    bpy.context.scene.frame_set(12)
    render_view((-1.2, -2.5, 1.05), (0.0, 0.0, 0.95), "hybrid_pose_walk_3q.png", fov=38)
    render_view((2.5, 0.0, 1.05), (0.0, 0.0, 0.95), "hybrid_pose_walk_side.png", fov=38)

# 3. Run Pose (Frame 8)
act_run = bpy.data.actions.get("Run")
if act_run:
    arm.animation_data.action = act_run
    bpy.context.scene.frame_set(8)
    render_view((-1.2, -2.5, 1.05), (0.0, 0.0, 0.95), "hybrid_pose_run.png", fov=38)

# 4. Penthouse Pose (Frame 30)
act_penthouse = bpy.data.actions.get("Penthouse")
if act_penthouse:
    arm.animation_data.action = act_penthouse
    bpy.context.scene.frame_set(30)
    render_view((-0.8, -2.8, 1.05), (0.0, 0.0, 0.95), "hybrid_pose_penthouse.png", fov=38)

# ========================================================
# 2. RENDER MATCHING ORIGINAL GRAB3D SHOTS
# ========================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
grab3d_path = os.path.abspath("public/models/grab3d_businessman_rigged.glb")
bpy.ops.import_scene.gltf(filepath=grab3d_path)
setup_studio()

g_arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
g_arm.animation_data_create()
g_arm.animation_data.action = None

render_view((0.0, -0.75, 1.62), (0.0, 0.0, 1.62), "grab3d_close_face.png", fov=30)
render_view((-0.7, -1.0, 1.58), (0.0, 0.0, 1.52), "grab3d_three_quarter.png", fov=35)
render_view((0.0, -1.3, 1.52), (0.0, 0.0, 1.48), "grab3d_front.png", fov=35)
render_view((1.3, 0.0, 1.52), (0.0, 0.0, 1.48), "grab3d_left_profile.png", fov=35)
render_view((0.0, 1.3, 1.52), (0.0, 0.0, 1.48), "grab3d_rear.png", fov=35)
render_view((0.0, -3.2, 0.95), (0.0, 0.0, 0.90), "grab3d_full_body.png", fov=38)

g_act_walk = bpy.data.actions.get("Walk")
if g_act_walk:
    g_arm.animation_data.action = g_act_walk
    bpy.context.scene.frame_set(12)
    render_view((-1.2, -2.5, 1.05), (0.0, 0.0, 0.95), "grab3d_pose_walk_3q.png", fov=38)

g_act_penthouse = bpy.data.actions.get("Penthouse")
if g_act_penthouse:
    g_arm.animation_data.action = g_act_penthouse
    bpy.context.scene.frame_set(30)
    render_view((-0.8, -2.8, 1.05), (0.0, 0.0, 0.95), "grab3d_pose_penthouse.png", fov=38)

print("=== ALL AUDIT RENDERS COMPLETED SUCCESSFULLY ===")
