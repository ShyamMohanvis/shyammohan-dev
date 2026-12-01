import bpy
import numpy as np

# Load original meshy glb
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="Meshy_AI_Confident_Professiona_1104124423_texture.glb")

body = None
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        body = obj
        break

print(f"Found mesh: {body.name}, vertices: {len(body.data.vertices)}, polygons: {len(body.data.polygons)}")

# Let's inspect coordinates of vertices around hands / wrists
# In meshy_rig.py:
# ARM_J: L wrist: (0.253, 0.012, 0.002), R wrist: (-0.179, -0.138, 0.019)
# Let's see what geometry is around x ~ 0.2 to 0.35, z ~ -0.2 to 0.15
# and x ~ -0.25 to -0.1, z ~ -0.2 to 0.15

V = np.array([v.co[:] for v in body.data.vertices])
print("Overall Z min:", V[:, 2].min(), "max:", V[:, 2].max())
print("Overall X min:", V[:, 0].min(), "max:", V[:, 0].max())
print("Overall Y min:", V[:, 1].min(), "max:", V[:, 1].max())

# Check connected components (is the mesh 1 manifold piece or multiple loose parts?)
# We can check with bmesh
import bmesh
bm = bmesh.new()
bm.from_mesh(body.data)

# Check loose parts
islands = []
visited = set()
for v in bm.verts:
    if v.index not in visited:
        island = []
        queue = [v]
        visited.add(v.index)
        while queue:
            cur = queue.pop()
            island.append(cur)
            for edge in cur.link_edges:
                other = edge.other_vert(cur)
                if other.index not in visited:
                    visited.add(other.index)
                    queue.append(other)
        islands.append(len(island))

print(f"Number of mesh islands / connected components: {len(islands)}")
print(f"Largest island sizes: {sorted(islands, reverse=True)[:10]}")

# Let's check the hand area specifically
# Does the jacket/pants pocket area connect directly to the wrist?
# Let's see vertices near left wrist (x ~ 0.23 to 0.28, z ~ -0.05 to 0.05)
l_wrist_verts = [v for v in bm.verts if 0.20 < v.co.x < 0.30 and -0.10 < v.co.z < 0.08 and -0.10 < v.co.y < 0.10]
print(f"L wrist candidate vertices: {len(l_wrist_verts)}")

# Let's check if the wrist vertices have edges connecting to the jacket or leg
bm.free()

