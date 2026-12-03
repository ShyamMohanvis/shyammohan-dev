import bpy
import bmesh
import math
import os

print("=== FINAL HYBRID CHARACTER BUILD ===")

bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Load Grab3D Businessman
grab3d_path = os.path.abspath("public/models/grab3d_businessman_rigged.glb")
bpy.ops.import_scene.gltf(filepath=grab3d_path)

arm = bpy.data.objects.get("Armature")
char1 = bpy.data.objects.get("char1")
print(f"Loaded Grab3D: Armature={arm.name}, char1={char1.name}")

# 2. Excise mannequin head from char1
vg_map = {g.index: g.name for g in char1.vertex_groups}
bm = bmesh.new()
bm.from_mesh(char1.data)
bm.verts.ensure_lookup_table()

verts_to_delete = []
for v in bm.verts:
    v_orig = char1.data.vertices[v.index]
    w_head = 0.0
    w_body = 0.0
    for g in v_orig.groups:
        bname = vg_map.get(g.group)
        if bname == "Head":
            w_head = g.weight
        elif bname in ("Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"):
            w_body = max(w_body, g.weight)
            
    # Delete mannequin head/hair above collar
    if v.co.z > 154.8:
        verts_to_delete.append(v)
    elif v.co.z > 152.0 and w_head > 0.05 and w_body < 0.05:
        verts_to_delete.append(v)

print(f"Excising {len(verts_to_delete)} mannequin head vertices from char1...")
bmesh.ops.delete(bm, geom=verts_to_delete, context='VERTS')
bm.to_mesh(char1.data)
bm.free()
char1.data.update()
print(f"char1 remaining vertices: {len(char1.data.vertices)}")

# 3. Load Shyam Head from shyam_character_next.glb
shyam_path = os.path.abspath("public/models/shyam_character_next.glb")
bpy.ops.import_scene.gltf(filepath=shyam_path)

# Locate imported head objects
head_objs = []
for name in ["FBHead_mesh", "HairMesh", "Glasses", "Eyes"]:
    obj = bpy.data.objects.get(name)
    if obj:
        head_objs.append(obj)
print(f"Found head objects: {[o.name for o in head_objs]}")

# Clean up all unwanted objects (including any Icosphere, Outfit, base, extra armatures)
for obj in list(bpy.data.objects):
    if obj not in head_objs and obj != arm and obj != char1:
        print(f"Removing unwanted object: {obj.name} ({obj.type})")
        bpy.data.objects.remove(obj, do_unlink=True)

# 4. Alignment
# Align neck center directly to collar center
dx = -0.0020
dy = +0.0041
dz = 0.0000

for obj in head_objs:
    obj.parent = None
    obj.matrix_world.translation.x += dx
    obj.matrix_world.translation.y += dy
    obj.matrix_world.translation.z += dz
    
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.select_set(False)

# 5. Parenting to Armature
for obj in head_objs:
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    
    for mod in list(obj.modifiers):
        if mod.type == 'ARMATURE':
            obj.modifiers.remove(mod)
            
    arm_mod = obj.modifiers.new(name="Armature", type='ARMATURE')
    arm_mod.object = arm

# 6. Vertex Groups & Organic Neck Weights
for obj in head_objs:
    obj.vertex_groups.clear()
    vg_head = obj.vertex_groups.new(name="Head")
    vg_neck = obj.vertex_groups.new(name="neck")
    
    if obj.name in ("HairMesh", "Glasses", "Eyes"):
        # 100% rigid weight to Head
        for v in obj.data.vertices:
            vg_head.add([v.index], 1.0, 'REPLACE')
        print(f"Assigned 100% Head weight to {obj.name} ({len(obj.data.vertices)} verts)")
        
    elif obj.name == "FBHead_mesh":
        # Graduated weight:
        # Z >= 1.58: 100% Head
        # Z <= 1.46: 100% neck
        # 1.46 < Z < 1.58: smoothstep curve
        for v in obj.data.vertices:
            wco = obj.matrix_world @ v.co
            z = wco.z
            if z >= 1.58:
                w_head = 1.0
                w_neck = 0.0
            elif z <= 1.46:
                w_head = 0.0
                w_neck = 1.0
            else:
                t = (z - 1.46) / (1.58 - 1.46)
                s = t * t * (3.0 - 2.0 * t)
                w_head = s
                w_neck = 1.0 - s
                
            vg_head.add([v.index], w_head, 'REPLACE')
            vg_neck.add([v.index], w_neck, 'REPLACE')
        print(f"Assigned organic neck/head weights to FBHead_mesh ({len(obj.data.vertices)} verts)")

# Clean up stray actions that don't belong to Grab3D
grab3d_core_actions = ["Idle", "Walk", "Run", "Penthouse"]
print(f"Available Actions: {[a.name for a in bpy.data.actions]}")

# 7. Save working blend file
blend_out = os.path.abspath("assets/character/blender_source/shyam_grab3d_hybrid.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
print(f"Saved working blend file: {blend_out}")

# 8. Export Candidate GLB
glb_out = os.path.abspath("public/models/shyam_grab3d_hybrid_candidate.glb")
bpy.ops.export_scene.gltf(
    filepath=glb_out,
    export_format='GLB',
    use_selection=False,
    export_animations=True,
    export_current_frame=False,
    export_skins=True,
    export_morph=True,
    export_materials='EXPORT',
    export_image_format='AUTO'
)
print(f"Exported Candidate GLB: {glb_out} ({os.path.getsize(glb_out)} bytes)")
print("=== FINAL HYBRID BUILD SUCCESSFUL ===")
