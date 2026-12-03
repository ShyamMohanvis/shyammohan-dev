import bpy
import os
import json
import math
import mathutils

OUTPUT_DIR = "docs/visual-qa/facebuilder_audit"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def setup_camera_and_lights():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 768
    scene.render.resolution_y = 1024
    
    # World light
    world = bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.05, 0.05, 0.06, 1.0)
        bg.inputs[1].default_value = 1.0
        
    # Key light
    key_data = bpy.data.lights.new(name="KeyLight", type='AREA')
    key_data.energy = 150
    key_data.size = 1.5
    key_data.color = (1.0, 0.95, 0.9)
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    key_obj.location = (0.8, -1.8, 1.8)
    key_obj.rotation_euler = (math.radians(45), 0, math.radians(25))
    bpy.context.collection.objects.link(key_obj)
    
    # Fill light
    fill_data = bpy.data.lights.new(name="FillLight", type='AREA')
    fill_data.energy = 60
    fill_data.size = 2.0
    fill_data.color = (0.8, 0.9, 1.0)
    fill_obj = bpy.data.objects.new("FillLight", fill_data)
    fill_obj.location = (-1.2, -1.5, 1.6)
    fill_obj.rotation_euler = (math.radians(45), 0, math.radians(-35))
    bpy.context.collection.objects.link(fill_obj)
    
    # Rim light
    rim_data = bpy.data.lights.new(name="RimLight", type='SPOT')
    rim_data.energy = 120
    rim_data.spot_size = math.radians(60)
    rim_obj = bpy.data.objects.new("RimLight", rim_data)
    rim_obj.location = (0.0, 1.5, 2.2)
    rim_obj.rotation_euler = (math.radians(-135), 0, 0)
    bpy.context.collection.objects.link(rim_obj)

def frame_and_render(target_obj, name_prefix):
    # Calculate bounding box
    bbox = [target_obj.matrix_world @ mathutils.Vector(corner) for corner in target_obj.bound_box]
    center = sum(bbox, mathutils.Vector()) / 8.0
    size = max(
        max(p.x for p in bbox) - min(p.x for p in bbox),
        max(p.y for p in bbox) - min(p.y for p in bbox),
        max(p.z for p in bbox) - min(p.z for p in bbox)
    )
    if size < 0.001:
        size = 1.0
        
    cam_data = bpy.data.cameras.new("RenderCam")
    cam_data.lens = 50
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    
    dist = size * 2.8
    views = [
        ("front", (center.x, center.y - dist, center.z), (math.radians(90), 0, 0)),
        ("three_quarter", (center.x + dist * 0.707, center.y - dist * 0.707, center.z + size * 0.1), (math.radians(85), 0, math.radians(45))),
        ("profile", (center.x + dist, center.y, center.z), (math.radians(90), 0, math.radians(90)))
    ]
    
    for view_name, loc, rot in views:
        cam_obj.location = loc
        cam_obj.rotation_euler = rot
        out_path = os.path.join(OUTPUT_DIR, f"{name_prefix}_{view_name}.png")
        bpy.context.scene.render.filepath = os.path.abspath(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_path}")

candidates = [
    {
        "id": "cand_fb_raw",
        "name": "FaceBuilder Raw OBJ Export",
        "type": "obj",
        "path": "assets/character/facebuilder/output/facebuilder_shyam_head.obj",
        "texture": "assets/character/facebuilder/output/facebuilder_shyam_texture.png"
    },
    {
        "id": "cand_fb_blend",
        "name": "FaceBuilder Preserved Neutral Best Blend",
        "type": "blend",
        "path": "assets/character/blender_source/PRESERVED/shyam_facebuilder_v01_neutral_best.blend"
    },
    {
        "id": "cand_fb_hair_glasses",
        "name": "FaceBuilder + Eyes + Hair + Glasses Blend",
        "type": "blend",
        "path": "assets/character/blender_source/shyam_human_v02b_hair_glasses.blend"
    },
    {
        "id": "cand_shyam_next_glb",
        "name": "Shyam Character Next GLB",
        "type": "glb",
        "path": "public/models/shyam_character_next.glb"
    },
    {
        "id": "cand_grab3d_businessman",
        "name": "Grab3D Businessman Rigged GLB (Target Body)",
        "type": "glb",
        "path": "public/models/grab3d_businessman_rigged.glb"
    }
]

audit_results = {}

for cand in candidates:
    print(f"\n================ AUDITING {cand['id']} ================")
    reset_scene()
    p = cand['path']
    if not os.path.exists(p):
        print(f"File not found: {p}")
        audit_results[cand['id']] = {"status": "missing", "path": p}
        continue
        
    cand_info = {
        "status": "found",
        "path": p,
        "name": cand['name'],
        "file_size_mb": round(os.path.getsize(p) / (1024 * 1024), 2),
        "objects": []
    }
    
    try:
        if cand['type'] == 'blend':
            bpy.ops.wm.open_mainfile(filepath=p)
            setup_camera_and_lights()
        elif cand['type'] == 'obj':
            bpy.ops.wm.obj_import(filepath=p)
            setup_camera_and_lights()
            # If texture specified and exists, hook it up
            if "texture" in cand and os.path.exists(cand["texture"]):
                tex_img = bpy.data.images.load(os.path.abspath(cand["texture"]))
                for obj in bpy.data.objects:
                    if obj.type == 'MESH':
                        mat = bpy.data.materials.new(name="FBTextureMat")
                        mat.use_nodes = True
                        bsdf = mat.node_tree.nodes.get("Principled BSDF")
                        tex_node = mat.node_tree.nodes.new('ShaderNodeTexImage')
                        tex_node.image = tex_img
                        mat.node_tree.links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
                        obj.data.materials.clear()
                        obj.data.materials.append(mat)
        elif cand['type'] == 'glb':
            bpy.ops.import_scene.gltf(filepath=p)
            setup_camera_and_lights()
    except Exception as e:
        print(f"Error loading {cand['id']}: {e}")
        cand_info["load_error"] = str(e)
        audit_results[cand['id']] = cand_info
        continue
        
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            me = obj.data
            mat_names = [m.name for m in obj.material_slots if m.material]
            vg_count = len(obj.vertex_groups)
            cand_info["objects"].append({
                "name": obj.name,
                "vertices": len(me.vertices),
                "polygons": len(me.polygons),
                "materials": mat_names,
                "vertex_groups_count": vg_count,
                "has_uv": bool(me.uv_layers),
                "location": [round(v, 4) for v in obj.location],
                "dimensions": [round(v, 4) for v in obj.dimensions]
            })
        elif obj.type == 'ARMATURE':
            arm = obj.data
            cand_info["objects"].append({
                "name": obj.name,
                "type": "ARMATURE",
                "bones_count": len(arm.bones),
                "bone_names": [b.name for b in arm.bones[:15]]
            })
            
    # Try rendering preview
    try:
        # Find primary mesh to focus on
        mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH' and any(k in o.name.lower() for k in ['head', 'face', 'fbhead', 'head_mesh', 'businessman'])]
        if not mesh_objs:
            mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
            
        if mesh_objs:
            target = mesh_objs[0]
            frame_and_render(target, cand['id'])
            cand_info["rendered"] = True
    except Exception as e:
        cand_info["render_error"] = str(e)
        print(f"Render error on {cand['id']}: {e}")
        
    audit_results[cand['id']] = cand_info

with open("docs/visual-qa/facebuilder_audit/audit_summary.json", "w", encoding="utf-8") as f:
    json.dump(audit_results, f, indent=2)

print("\nAUDIT COMPLETE. Saved to docs/visual-qa/facebuilder_audit/audit_summary.json")
