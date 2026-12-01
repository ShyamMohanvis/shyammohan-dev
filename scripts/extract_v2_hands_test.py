import bpy
import bmesh
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/v2/v2_rigged.blend")
body = bpy.data.objects["Body"]

# Extract left hand and right hand into separate mesh objects
bm = bmesh.new()
bm.from_mesh(body.data)

# Find verts belonging to left and right hand
vg_l = [body.vertex_groups[name].index for name in body.vertex_groups if name in ("wrist.L", "hand.L") or name.endswith(".L") and any(k in name.lower() for k in ("thumb", "index", "middle", "ring", "pinky"))]
vg_r = [body.vertex_groups[name].index for name in body.vertex_groups if name in ("wrist.R", "hand.R") or name.endswith(".R") and any(k in name.lower() for k in ("thumb", "index", "middle", "ring", "pinky"))]

print(f"L hand vertex groups: {len(vg_l)}, R hand vertex groups: {len(vg_r)}")

# Check vertices
bm.free()

