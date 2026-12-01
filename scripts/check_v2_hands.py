import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/v2/v2_rigged.blend")
body = bpy.data.objects["Body"]
V = np.array([v.co[:] for v in body.data.vertices])
print("v2 Body vertex count:", len(V))

# Let's see vertex groups in Body
vg_names = [vg.name for vg in body.vertex_groups]
print("Vertex groups in Body:", [n for n in vg_names if "hand" in n.lower() or "wrist" in n.lower() or "finger" in n.lower()])

# Check materials on Body
for mi, mat in enumerate(body.data.materials):
    print(f"Material {mi}: {mat.name}")
    if mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                print(f"  tex: {node.image.name}, size: {node.image.size}")

# Let's find vertices assigned to wrist / hand
hand_vg_indices = [vg.index for vg in body.vertex_groups if any(k in vg.name.lower() for k in ("wrist", "hand", "thumb", "index", "middle", "ring", "pinky"))]
hand_verts = []
for v in body.data.vertices:
    for g in v.groups:
        if g.group in hand_vg_indices and g.weight > 0.2:
            hand_verts.append(v.co[:])
            break

hand_verts = np.array(hand_verts)
print("Hand vertices count in v2 Body:", len(hand_verts))
if len(hand_verts) > 0:
    print("Hand X min:", hand_verts[:, 0].min(), "max:", hand_verts[:, 0].max())
    print("Hand Y min:", hand_verts[:, 1].min(), "max:", hand_verts[:, 1].max())
    print("Hand Z min:", hand_verts[:, 2].min(), "max:", hand_verts[:, 2].max())

