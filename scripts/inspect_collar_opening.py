import bpy
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
g_char = bpy.data.objects.get("char1")
g_arm = bpy.data.objects.get("Armature")

# In char1, find vertices belonging to the collar
# Local Z in [148, 153], weighted to Spine02 or neck
vg_map = {g.index: g.name for g in g_char.vertex_groups}

collar_verts = []
for v in g_char.data.vertices:
    # check if in collar Z range
    if 148 <= v.co.z <= 153:
        w_neck = 0.0
        w_spine = 0.0
        for g in v.groups:
            if vg_map.get(g.group) == "neck":
                w_neck = g.weight
            elif vg_map.get(g.group) in ("Spine", "Spine02"):
                w_spine = g.weight
        if w_neck > 0.1 or w_spine > 0.1:
            wco = g_char.matrix_world @ v.co
            collar_verts.append((v.index, wco, v.co.z, w_neck, w_spine))

print(f"Collar candidates count: {len(collar_verts)}")
# Find average world position of collar verts at Z ~ 1.50m
collar_at_150 = [item[1] for item in collar_verts if 1.495 <= item[1].z <= 1.505]
if collar_at_150:
    avg_x = sum(c.x for c in collar_at_150) / len(collar_at_150)
    avg_y = sum(c.y for c in collar_at_150) / len(collar_at_150)
    avg_z = sum(c.z for c in collar_at_150) / len(collar_at_150)
    print(f"Collar opening center at Z~1.50m: X={avg_x:.4f}, Y={avg_y:.4f}, Z={avg_z:.4f}")
    radius_x = max(abs(c.x - avg_x) for c in collar_at_150)
    radius_y = max(abs(c.y - avg_y) for c in collar_at_150)
    print(f"Collar opening radii: X={radius_x:.4f}, Y={radius_y:.4f}")

# Now check Shyam's neck vertices at Z ~ 1.50m
bpy.ops.import_scene.gltf(filepath="public/models/shyam_character_next.glb")
s_fb = bpy.data.objects.get("FBHead_mesh")
s_neck_at_150 = []
for v in s_fb.data.vertices:
    wco = s_fb.matrix_world @ v.co
    if 1.495 <= wco.z <= 1.505:
        s_neck_at_150.append(wco)

if s_neck_at_150:
    s_avg_x = sum(c.x for c in s_neck_at_150) / len(s_neck_at_150)
    s_avg_y = sum(c.y for c in s_neck_at_150) / len(s_neck_at_150)
    s_avg_z = sum(c.z for c in s_neck_at_150) / len(s_neck_at_150)
    print(f"Shyam neck center at Z~1.50m: X={s_avg_x:.4f}, Y={s_avg_y:.4f}, Z={s_avg_z:.4f}")
    s_radius_x = max(abs(c.x - s_avg_x) for c in s_neck_at_150)
    s_radius_y = max(abs(c.y - s_avg_y) for c in s_neck_at_150)
    print(f"Shyam neck radii at Z~1.50m: X={s_radius_x:.4f}, Y={s_radius_y:.4f}")
