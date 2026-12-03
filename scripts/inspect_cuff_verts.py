import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/meshy_lod14.blend")
body = bpy.data.objects["MeshyBody"]
me = body.data
V = np.array([v.co[:] for v in me.vertices])
print(f"MeshyBody LOD14 vertices: {len(V)}")

# Arm joint references from meshy_rig.py:
# L: shoulder (0.17, 0.015, 0.56), elbow (0.28, 0.125, 0.235), wrist (0.253, 0.012, 0.002)
# R: shoulder (-0.195, -0.06, 0.55), elbow (-0.28, -0.01, 0.254), wrist (-0.179, -0.138, 0.019)

# Let's inspect vertices near left wrist (z between -0.05 and 0.05, x between 0.20 and 0.32)
l_cuff = np.where((V[:, 0] > 0.18) & (V[:, 2] > -0.08) & (V[:, 2] < 0.05))[0]
r_cuff = np.where((V[:, 0] < -0.14) & (V[:, 2] > -0.08) & (V[:, 2] < 0.05))[0]

print(f"L cuff vertices: {len(l_cuff)}, center: {V[l_cuff].mean(axis=0)}")
print(f"R cuff vertices: {len(r_cuff)}, center: {V[r_cuff].mean(axis=0)}")

