import bpy
import os
import numpy as np

p = os.path.abspath('assets-src/blender-studio-hbm/extracted/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend')
with bpy.data.libraries.load(p) as (data_from, data_to):
    data_to.objects = ['Hand  - Realistic']

hand = data_to.objects[0]
me = hand.data
V = np.array([v.co[:] for v in me.vertices])

print('=== HAND REALISTIC VERTEX DISTRIBUTION ===')
print('Z min..max:', V[:, 2].min(), V[:, 2].max())
print('Y min..max:', V[:, 1].min(), V[:, 1].max())
print('X min..max:', V[:, 0].min(), V[:, 0].max())

# Let's inspect slices along Z
for z in np.linspace(V[:, 2].min(), V[:, 2].max(), 10):
    near = V[abs(V[:, 2] - z) < 0.015]
    if len(near) > 0:
        print(f"Z={z:.3f}: {len(near)} verts, X range [{near[:, 0].min():.3f}..{near[:, 0].max():.3f}], Y range [{near[:, 1].min():.3f}..{near[:, 1].max():.3f}]")

# Top end (highest Z) vs bottom end (lowest Z):
top_verts = V[V[:, 2] > 0.05]
bot_verts = V[V[:, 2] < -0.18]
print(f"Top verts (> 0.05): {len(top_verts)}, mean: {top_verts.mean(axis=0)}")
print(f"Bottom verts (< -0.18): {len(bot_verts)}, mean: {bot_verts.mean(axis=0)}")

