import bpy
import math
import os
import numpy as np
from mathutils import Vector

# Setup scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('public/models/grab3d_businessman_rigged.glb')
print(f"Loading GLB from: {glb_path}")
bpy.ops.import_scene.gltf(filepath=glb_path)

for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

# Studio lighting
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())
cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 420
sc.render.resolution_y = 560

center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

out_base = os.path.abspath('docs/visual-qa/recordings/frames')
os.makedirs(out_base, exist_ok=True)

dist = 3.2

def render_action_frames(action_name, cam_angle_deg, total_frames, tag, cycle_len=None):
    act = bpy.data.actions.get(action_name)
    if not act:
        print(f"Action {action_name} not found!")
        return
    arm.animation_data.action = act
    
    rad = math.radians(cam_angle_deg)
    cam_obj.location = Vector((dist * math.sin(rad), -dist * math.cos(rad), 0.90))
    cam_obj.rotation_euler = (math.radians(90), 0, rad)
    
    print(f"\nRendering {action_name} ({total_frames} frames, angle {cam_angle_deg}°, tag={tag})...")
    
    for f_idx in range(total_frames):
        eval_f = (f_idx % cycle_len) if cycle_len else f_idx
        bpy.context.scene.frame_set(eval_f)
        bpy.context.view_layer.update()
        
        frame_path = os.path.join(out_base, f"{tag}_{f_idx:03d}.png")
        sc.render.filepath = frame_path
        bpy.ops.render.render(write_still=True)
    
    print(f"Completed {tag} ({total_frames} frames)")

# 1. Continuous Walk Animation (3 complete cycles = 72 frames @ 24 frames/cycle)
render_action_frames('Walk', 0, 72, 'walk_front', cycle_len=24)
render_action_frames('Walk', 90, 72, 'walk_side', cycle_len=24)
render_action_frames('Walk', 180, 72, 'walk_rear', cycle_len=24)

# 2. Arrival Idle Preview (60 frames @ 30fps = 2.0s loop)
render_action_frames('Idle', 45, 60, 'idle_arrival', cycle_len=60)

# 3. Penthouse Finale Preview (60 frames @ 30fps = 2.0s loop)
render_action_frames('Penthouse', 45, 60, 'penthouse_finale', cycle_len=60)

print("\nAll frames rendered successfully!")
