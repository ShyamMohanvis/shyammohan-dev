import bpy
import bmesh
import os
import numpy as np
from mathutils import Matrix, Vector

# Read v2_rigged and extract Hand_L, Hand_R, and Watch
p_v2 = os.path.abspath('assets/character/blender_source/v2/v2_rigged.blend')
bpy.ops.wm.open_mainfile(filepath=p_v2)

body_v2 = bpy.data.objects['Body']
watch_v2 = bpy.data.objects.get('Watch')

# Extract left and right hand vertices by vertex group
vg_l = body_v2.vertex_groups['wrist.L'].index
vg_r = body_v2.vertex_groups['wrist.R'].index

bm_v2 = bmesh.new()
bm_v2.from_mesh(body_v2.data)

# Separate into Hand_L and Hand_R meshes
bm_l = bmesh.new()
bm_r = bmesh.new()

# Create separate meshes for L and R hands
v_map_l = {}
for v in bm_v2.verts:
    d = body_v2.data.vertices[v.index]
    for g in d.groups:
        if g.group == vg_l and g.weight > 0.05:
            v_map_l[v] = bm_l.verts.new(v.co)
            break

for f in bm_v2.faces:
    if all(v in v_map_l for v in f.verts):
        bm_l.faces.new([v_map_l[v] for v in f.verts])

v_map_r = {}
for v in bm_v2.verts:
    d = body_v2.data.vertices[v.index]
    for g in d.groups:
        if g.group == vg_r and g.weight > 0.05:
            v_map_r[v] = bm_r.verts.new(v.co)
            break

for f in bm_v2.faces:
    if all(v in v_map_r for v in f.verts):
        bm_r.faces.new([v_map_r[v] for v in f.verts])

me_l = bpy.data.meshes.new("Hand_L")
bm_l.to_mesh(me_l)
obj_hand_l = bpy.data.objects.new("Hand_L", me_l)

me_r = bpy.data.meshes.new("Hand_R")
bm_r.to_mesh(me_r)
obj_hand_r = bpy.data.objects.new("Hand_R", me_r)

print(f"Extracted Hand_L: {len(me_l.vertices)} verts, Hand_R: {len(me_r.vertices)} verts")

# Save extracted hands to a temporary blend
tmp_hands = os.path.abspath('assets/character/blender_source/_work/extracted_hands.blend')
os.makedirs(os.path.dirname(tmp_hands), exist_ok=True)

# Keep only Hand_L, Hand_R, Watch, and materials
for o in list(bpy.data.objects):
    if o not in (obj_hand_l, obj_hand_r, watch_v2):
        bpy.data.objects.remove(o, do_unlink=True)

bpy.context.scene.collection.objects.link(obj_hand_l)
bpy.context.scene.collection.objects.link(obj_hand_r)
bpy.ops.wm.save_as_mainfile(filepath=tmp_hands)
print("Saved extracted hands to", tmp_hands)
