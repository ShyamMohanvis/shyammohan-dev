import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Import Grab3D
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
g_char = bpy.data.objects.get("char1")
g_arm = bpy.data.objects.get("Armature")
g_arm.name = "Grab3D_Armature"
g_char.name = "Grab3D_char1"

# Find world position of Grab3D Head bone
g_head_bone = g_arm.pose.bones.get("Head")
g_neck_bone = g_arm.pose.bones.get("neck")
g_head_pos = g_arm.matrix_world @ g_head_bone.matrix.translation
g_neck_pos = g_arm.matrix_world @ g_neck_bone.matrix.translation
print(f"Grab3D Head bone world pos: {g_head_pos}")
print(f"Grab3D Neck bone world pos: {g_neck_pos}")

# 2. Import Shyam Next
bpy.ops.import_scene.gltf(filepath="public/models/shyam_character_next.glb")
s_fb = bpy.data.objects.get("FBHead_mesh")
s_hair = bpy.data.objects.get("HairMesh")
s_glasses = bpy.data.objects.get("Glasses")
s_eyes = bpy.data.objects.get("Eyes")
s_arm = [obj for obj in bpy.data.objects if obj.type == "ARMATURE" and obj.name != "Grab3D_Armature"][0]
s_arm.name = "Shyam_Armature"

s_head_bone = s_arm.pose.bones.get("Head")
s_neck_bone = s_arm.pose.bones.get("neck") or s_arm.pose.bones.get("Neck")
if s_head_bone:
    s_head_pos = s_arm.matrix_world @ s_head_bone.matrix.translation
    print(f"Shyam Head bone world pos: {s_head_pos}")
if s_neck_bone:
    s_neck_pos = s_arm.matrix_world @ s_neck_bone.matrix.translation
    print(f"Shyam Neck bone world pos: {s_neck_pos}")

# Compare head bone delta
delta = g_head_pos - s_head_pos if s_head_bone else None
print(f"Delta between Grab3D Head and Shyam Head: {delta}")

# Check bound box world coords of FBHead_mesh
fb_min = [float("inf")] * 3
fb_max = [float("-inf")] * 3
for v in s_fb.data.vertices:
    wco = s_fb.matrix_world @ v.co
    for i in range(3):
        fb_min[i] = min(fb_min[i], wco[i])
        fb_max[i] = max(fb_max[i], wco[i])
print(f"Shyam FBHead world bounds: min={fb_min}, max={fb_max}")
print(f"Shyam FBHead center: {[(fb_min[i]+fb_max[i])/2 for i in range(3)]}")

# Check Grab3D head vertices bounds (local Z >= 152 in char1 world coords)
g_head_min = [float("inf")] * 3
g_head_max = [float("-inf")] * 3
head_vg = g_char.vertex_groups.get("Head")
for v in g_char.data.vertices:
    for g in v.groups:
        if g.group == head_vg.index and g.weight > 0.5:
            wco = g_char.matrix_world @ v.co
            for i in range(3):
                g_head_min[i] = min(g_head_min[i], wco[i])
                g_head_max[i] = max(g_head_max[i], wco[i])
print(f"Grab3D Head (w_head>0.5) world bounds: min={g_head_min}, max={g_head_max}")
print(f"Grab3D Head center: {[(g_head_min[i]+g_head_max[i])/2 for i in range(3)]}")
