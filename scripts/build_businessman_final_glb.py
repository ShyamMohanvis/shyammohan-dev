import bpy
import math
import os
import numpy as np
from mathutils import Euler, Quaternion, Vector

# -------------------------------------------------------------
# 1. LOAD ORIGINAL DOWNLOADED ASSET
# -------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
src_glb = os.path.abspath('assets-src/grab3d/original/businessman-rigged.glb')
print(f"Loading original asset from: {src_glb}")
bpy.ops.import_scene.gltf(filepath=src_glb)

# Remove helper Icosphere if present
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')

# Grab existing walk and run actions
orig_walk = bpy.data.actions.get('walk')
orig_run = bpy.data.actions.get('run')

if orig_walk:
    orig_walk.name = "Walk"
if orig_run:
    orig_run.name = "Run"

print(f"Preserved actions: Walk ({orig_walk.frame_range if orig_walk else 'N/A'}), Run ({orig_run.frame_range if orig_run else 'N/A'})")

# -------------------------------------------------------------
# 2. CREATE IDLE ACTION (60 frames @ 30fps = 2.0s seamless loop)
# -------------------------------------------------------------
act_idle = bpy.data.actions.new(name="Idle")

# We key the essential bones for natural breathing and relaxed arm hang
# Relaxed arm orientations:
l_arm_euler = Euler((math.radians(5), math.radians(33), math.radians(-3)), 'XYZ')
r_arm_euler = Euler((math.radians(5), math.radians(-33), math.radians(3)), 'XYZ')
l_fore_euler = Euler((math.radians(12), math.radians(5), math.radians(8)), 'XYZ')
r_fore_euler = Euler((math.radians(12), math.radians(-5), math.radians(-8)), 'XYZ')
l_hand_euler = Euler((math.radians(0), math.radians(15), math.radians(5)), 'XYZ')
r_hand_euler = Euler((math.radians(0), math.radians(-15), math.radians(-5)), 'XYZ')

l_arm_q = l_arm_euler.to_quaternion()
r_arm_q = r_arm_euler.to_quaternion()
l_fore_q = l_fore_euler.to_quaternion()
r_fore_q = r_fore_euler.to_quaternion()
l_hand_q = l_hand_euler.to_quaternion()
r_hand_q = r_hand_euler.to_quaternion()

arm.animation_data_create()
arm.animation_data.action = act_idle
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')

# Clear all pose transforms
for pb in arm.pose.bones:
    pb.location = Vector((0, 0, 0))
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
    pb.scale = Vector((1, 1, 1))

# Set base resting pose
arm.pose.bones['LeftArm'].rotation_quaternion = l_arm_q
arm.pose.bones['RightArm'].rotation_quaternion = r_arm_q
arm.pose.bones['LeftForeArm'].rotation_quaternion = l_fore_q
arm.pose.bones['RightForeArm'].rotation_quaternion = r_fore_q
arm.pose.bones['LeftHand'].rotation_quaternion = l_hand_q
arm.pose.bones['RightHand'].rotation_quaternion = r_hand_q

# Keyframe over 60 frames (frames 0, 30, 60)
for f in [0, 30, 60]:
    bpy.context.scene.frame_set(f)
    t = math.sin(f / 60.0 * 2.0 * math.pi) # 0 at f=0, 1 at f=15, 0 at f=30, -1 at f=45, 0 at f=60
    # Breathing modulation on Spine and Chest
    breath = (1.0 - math.cos(f / 60.0 * 2.0 * math.pi)) * 0.5 # 0..1..0
    
    # Spine subtle expansion
    arm.pose.bones['Spine01'].rotation_quaternion = Euler((math.radians(breath * 1.2), 0, 0), 'XYZ').to_quaternion()
    arm.pose.bones['Spine02'].rotation_quaternion = Euler((math.radians(breath * 0.8), 0, 0), 'XYZ').to_quaternion()
    arm.pose.bones['neck'].rotation_quaternion = Euler((math.radians(-breath * 0.6), 0, 0), 'XYZ').to_quaternion()
    arm.pose.bones['Head'].rotation_quaternion = Euler((math.radians(breath * 0.4), 0, 0), 'XYZ').to_quaternion()
    
    # Subtle shoulder heave
    arm.pose.bones['LeftShoulder'].rotation_quaternion = Euler((0, math.radians(breath * 0.8), 0), 'XYZ').to_quaternion()
    arm.pose.bones['RightShoulder'].rotation_quaternion = Euler((0, math.radians(-breath * 0.8), 0), 'XYZ').to_quaternion()
    
    # Arm relaxation with slight breathing counter-motion
    arm.pose.bones['LeftArm'].rotation_quaternion = Euler((math.radians(5 - breath * 0.5), math.radians(33), math.radians(-3)), 'XYZ').to_quaternion()
    arm.pose.bones['RightArm'].rotation_quaternion = Euler((math.radians(5 - breath * 0.5), math.radians(-33), math.radians(3)), 'XYZ').to_quaternion()
    arm.pose.bones['LeftForeArm'].rotation_quaternion = l_fore_q
    arm.pose.bones['RightForeArm'].rotation_quaternion = r_fore_q
    arm.pose.bones['LeftHand'].rotation_quaternion = l_hand_q
    arm.pose.bones['RightHand'].rotation_quaternion = r_hand_q
    
    # Key all pose bones
    for b_name in ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase',
                   'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase',
                   'Spine', 'Spine01', 'Spine02', 'neck', 'Head', 'head_end', 'headfront',
                   'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand',
                   'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']:
        pb = arm.pose.bones.get(b_name)
        if pb:
            pb.keyframe_insert(data_path="location", frame=f)
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

print("Created Idle action (60 frames)")

# -------------------------------------------------------------
# 3. CREATE PENTHOUSE ACTION (60 frames @ 30fps = 2.0s confident finale loop)
# -------------------------------------------------------------
act_penthouse = bpy.data.actions.new(name="Penthouse")
arm.animation_data.action = act_penthouse

for pb in arm.pose.bones:
    pb.location = Vector((0, 0, 0))
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0))

# Confident executive stance:
# Chest proud, weight subtly grounded, hands relaxed at sides, head angled slightly to greet viewer
for f in [0, 30, 60]:
    bpy.context.scene.frame_set(f)
    breath = (1.0 - math.cos(f / 60.0 * 2.0 * math.pi)) * 0.5
    
    # Confident upright spine
    arm.pose.bones['Spine'].rotation_quaternion = Euler((math.radians(-1.5 + breath * 0.5), 0, math.radians(-1.0)), 'XYZ').to_quaternion()
    arm.pose.bones['Spine01'].rotation_quaternion = Euler((math.radians(2.0 + breath * 1.0), 0, 0), 'XYZ').to_quaternion()
    arm.pose.bones['Spine02'].rotation_quaternion = Euler((math.radians(1.5 + breath * 0.8), 0, 0), 'XYZ').to_quaternion()
    
    # Head held high, looking slightly towards viewer
    arm.pose.bones['neck'].rotation_quaternion = Euler((math.radians(0), math.radians(-1.0), math.radians(2.0)), 'XYZ').to_quaternion()
    arm.pose.bones['Head'].rotation_quaternion = Euler((math.radians(2.0), math.radians(0), math.radians(3.0)), 'XYZ').to_quaternion()
    
    # Shoulders back and relaxed
    arm.pose.bones['LeftShoulder'].rotation_quaternion = Euler((math.radians(-1.0), math.radians(1.0 + breath * 0.5), 0), 'XYZ').to_quaternion()
    arm.pose.bones['RightShoulder'].rotation_quaternion = Euler((math.radians(-1.0), math.radians(-1.0 - breath * 0.5), 0), 'XYZ').to_quaternion()
    
    # Arms relaxed alongside suit
    arm.pose.bones['LeftArm'].rotation_quaternion = Euler((math.radians(6 - breath * 0.4), math.radians(34), math.radians(-2)), 'XYZ').to_quaternion()
    arm.pose.bones['RightArm'].rotation_quaternion = Euler((math.radians(6 - breath * 0.4), math.radians(-34), math.radians(2)), 'XYZ').to_quaternion()
    arm.pose.bones['LeftForeArm'].rotation_quaternion = Euler((math.radians(14), math.radians(6), math.radians(6)), 'XYZ').to_quaternion()
    arm.pose.bones['RightForeArm'].rotation_quaternion = Euler((math.radians(14), math.radians(-6), math.radians(-6)), 'XYZ').to_quaternion()
    arm.pose.bones['LeftHand'].rotation_quaternion = l_hand_q
    arm.pose.bones['RightHand'].rotation_quaternion = r_hand_q
    
    for b_name in ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase',
                   'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase',
                   'Spine', 'Spine01', 'Spine02', 'neck', 'Head', 'head_end', 'headfront',
                   'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand',
                   'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']:
        pb = arm.pose.bones.get(b_name)
        if pb:
            pb.keyframe_insert(data_path="location", frame=f)
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

print("Created Penthouse action (60 frames)")

# -------------------------------------------------------------
# 4. CONFIGURE NLA TRACKS FOR CLEAN MULTI-ACTION EXPORT
# -------------------------------------------------------------
bpy.ops.object.mode_set(mode='OBJECT')
arm.animation_data.action = None

# Clear any previous NLA tracks
while arm.animation_data.nla_tracks:
    arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])

# Add tracks for each action
actions_to_export = [
    ("Idle", act_idle, 0, 60),
    ("Walk", orig_walk, 0, 24),
    ("Run", orig_run, 0, 15),
    ("Penthouse", act_penthouse, 0, 60),
]

for name, act, start, end in actions_to_export:
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, int(start), act)
    strip.action_frame_start = start
    strip.action_frame_end = end
    # Keep track unmuted and active for export
    track.mute = False
    print(f"Added NLA Track: {name} (frames {start}..{end})")

# -------------------------------------------------------------
# 5. EXPORT GLB TO PUBLIC/MODELS/
# -------------------------------------------------------------
out_glb = os.path.abspath('public/models/grab3d_businessman_rigged.glb')
print(f"Exporting complete multi-action GLB to: {out_glb}")

bpy.ops.export_scene.gltf(
    filepath=out_glb,
    export_format='GLB',
    use_selection=False,
    export_animations=True,
    export_nla_strips=True,
    export_def_bones=True,
    export_optimize_animation_size=False
)

print(f"Successfully exported {out_glb} ({os.path.getsize(out_glb)} bytes)")

