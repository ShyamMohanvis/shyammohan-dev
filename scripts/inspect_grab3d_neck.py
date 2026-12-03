import bpy
import json
import mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")

arm = bpy.data.objects.get("Armature")
char1 = bpy.data.objects.get("char1")

info = {
    "armature": arm.name if arm else None,
    "mesh": char1.name if char1 else None,
    "bones": {},
    "neck_head_verts": {}
}

if arm:
    for b in arm.data.bones:
        if any(k in b.name.lower() for k in ["neck", "head", "spine"]):
            info["bones"][b.name] = {
                "head": [round(v, 4) for v in b.head_local],
                "tail": [round(v, 4) for v in b.tail_local],
                "length": round(b.length, 4)
            }

if char1 and arm:
    # Find head and neck vertex groups
    head_vg = char1.vertex_groups.get("Head")
    neck_vg = char1.vertex_groups.get("Neck")
    
    head_vg_idx = head_vg.index if head_vg else -1
    neck_vg_idx = neck_vg.index if neck_vg else -1
    
    head_verts = []
    neck_verts = []
    
    for v in char1.data.vertices:
        for g in v.groups:
            if g.group == head_vg_idx and g.weight > 0.5:
                head_verts.append([v.co.x, v.co.y, v.co.z])
            elif g.group == neck_vg_idx and g.weight > 0.5:
                neck_verts.append([v.co.x, v.co.y, v.co.z])
                
    if head_verts:
        zs = [p[2] for p in head_verts]
        ys = [p[1] for p in head_verts]
        xs = [p[0] for p in head_verts]
        info["neck_head_verts"]["head"] = {
            "count": len(head_verts),
            "z_range": [round(min(zs), 4), round(max(zs), 4)],
            "y_range": [round(min(ys), 4), round(max(ys), 4)],
            "x_range": [round(min(xs), 4), round(max(xs), 4)]
        }
    if neck_verts:
        zs = [p[2] for p in neck_verts]
        ys = [p[1] for p in neck_verts]
        xs = [p[0] for p in neck_verts]
        info["neck_head_verts"]["neck"] = {
            "count": len(neck_verts),
            "z_range": [round(min(zs), 4), round(max(zs), 4)],
            "y_range": [round(min(ys), 4), round(max(ys), 4)],
            "x_range": [round(min(xs), 4), round(max(xs), 4)]
        }

with open("docs/visual-qa/facebuilder_audit/grab3d_neck_info.json", "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2)

print("Grab3D Neck & Head inspection complete.")
print(json.dumps(info, indent=2))

