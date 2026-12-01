import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets-src/blender-studio-hbm/extracted/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")
hand = bpy.data.objects["Hand  - Realistic"]
Vh = np.array([v.co[:] for v in hand.data.vertices])
print(f"Hand vertices: {len(Vh)}")
# Where is the thumb? Thumb is typically along +X or -X depending on whether it is L or R
# Let's inspect thumb vertices
print(f"Center: {Vh.mean(axis=0)}")

