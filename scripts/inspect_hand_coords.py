import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets-src/blender-studio-hbm/extracted/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
hand = bpy.data.objects["Hand  - Realistic"]
Vh = np.array([v.co[:] for v in hand.data.vertices])
print(f"Hand verts: {len(Vh)}")
print(f"X: {Vh[:,0].min():.3f}..{Vh[:,0].max():.3f}")
print(f"Y: {Vh[:,1].min():.3f}..{Vh[:,1].max():.3f}")
print(f"Z: {Vh[:,2].min():.3f}..{Vh[:,2].max():.3f}")
print("Hand materials:", [m.name for m in hand.data.materials if m])
print("Hand UV layers:", [uv.name for uv in hand.data.uv_layers])

