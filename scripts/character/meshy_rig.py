"""Rig the web LOD of the Meshy character (headless Blender).

The mesh is one fused surface (body, clothes, hair, glasses) in a hands-in-pockets pose with no skeleton, so Blender's automatic heat-map weights are not reliable.
A 25-bone skeleton with the same MPFB-style names as the earlier rigs is fitted to joint positions measured on the mesh, and skin weights are computed from the distance
to each bone capsule (gaussian falloff) with gates: everything above the neck follows the head bone, thigh bones only affect the legs below the jacket hem and only
their own side, arm bones only their own side. Weights are normalised and pruned to 4 influences.
env: IN_BLEND (meshy_lod14.blend), OUT_BLEND
"""
import os

import bpy
import numpy as np
from mathutils import Vector

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
OBJ = bpy.data.objects
body = OBJ["MeshyBody"]
me = body.data
V = np.array([(body.matrix_world @ v.co)[:] for v in me.vertices])
Z_FLOOR = V[:, 2].min()
print("MR vertices %d, z %.3f..%.3f" % (len(V), Z_FLOOR, V[:, 2].max()))

# bone: (head, tail, parent, influence radius)
B = {}


def bone(name, h, t, parent, r):
    B[name] = (np.array(h, float), np.array(t, float), parent, r)


bone("root", (0, 0, Z_FLOOR), (0, 0, Z_FLOOR + 0.09), None, 0.05)
bone("pelvis", (0.0, 0.02, -0.02), (0.0, 0.02, 0.04), "root", 0.20)
for n, (a, b) in zip(("spine05", "spine04", "spine03", "spine02", "spine01"), ((0.04, 0.15), (0.15, 0.26), (0.26, 0.37), (0.37, 0.48), (0.48, 0.58))):
    prev = "pelvis" if n == "spine05" else {"spine04": "spine05", "spine03": "spine04", "spine02": "spine03", "spine01": "spine02"}[n]
    bone(n, (0.0, 0.02, a), (0.0, 0.02, b), prev, 0.21)
bone("neck01", (0.01, -0.01, 0.58), (0.015, -0.015, 0.64), "spine01", 0.075)
bone("neck02", (0.015, -0.015, 0.64), (0.02, -0.02, 0.69), "neck01", 0.07)
bone("neck03", (0.02, -0.02, 0.69), (0.02, -0.02, 0.72), "neck02", 0.07)
bone("head", (0.02, -0.02, 0.72), (0.02, 0.0, 0.945), "neck03", 0.17)
ARM_J = {  # shoulder, elbow, wrist, hand tip (measured on the mesh; the left side is +x)
    "L": ((0.17, 0.015, 0.56), (0.28, 0.125, 0.235), (0.253, 0.012, 0.002), (0.24, -0.03, -0.10)),
    "R": ((-0.195, -0.06, 0.55), (-0.28, -0.01, 0.254), (-0.179, -0.138, 0.019), (-0.17, -0.17, -0.08)),
}
for s, sgn in (("L", 1), ("R", -1)):
    sh, el, wr, tip = ARM_J[s]
    bone("clavicle." + s, (sgn * 0.03, 0.0, 0.57), sh, "spine01", 0.09)
    bone("upperarm01." + s, sh, el, "clavicle." + s, 0.085)
    bone("lowerarm01." + s, el, wr, "upperarm01." + s, 0.055)
    bone("wrist." + s, wr, tip, "lowerarm01." + s, 0.05)
LEG_J = {
    "L": ((0.09, 0.02, 0.03), (0.12, 0.04, -0.41), (0.13, 0.0, -0.875), (0.14, -0.14, -0.885)),
    "R": ((-0.09, -0.03, 0.03), (-0.115, 0.0, -0.41), (-0.12, -0.05, -0.875), (-0.13, -0.20, -0.885)),
}
for s, sgn in (("L", 1), ("R", -1)):
    hp, kn, an, to = LEG_J[s]
    bone("upperleg01." + s, hp, kn, "pelvis", 0.13)
    bone("lowerleg01." + s, kn, an, "upperleg01." + s, 0.095)
    bone("foot." + s, an, to, "lowerleg01." + s, 0.11)

# ---- armature
arm_data = bpy.data.armatures.new("Armature")
rig = bpy.data.objects.new("Armature", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for n, (h, t, p, r) in B.items():
    eb = arm_data.edit_bones.new(n)
    eb.head, eb.tail = Vector(h), Vector(t)
for n, (h, t, p, r) in B.items():
    if p:
        arm_data.edit_bones[n].parent = arm_data.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
print("MR bones:", len(arm_data.bones))


# ---- skin weights
def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


names = [n for n in B if n != "root"]
W = np.zeros((len(V), len(names)))
x, y, z = V[:, 0], V[:, 1], V[:, 2]
for j, n in enumerate(names):
    h, t, p, r = B[n]
    d = seg_dist(V, h, t)
    w = np.exp(-(d / r) ** 2)
    side = n[-1] if n.endswith((".L", ".R")) else None
    if side:
        sgn = 1 if side == "L" else -1
        w = w * smooth((x * sgn + 0.02) / 0.05)                           # own side only
    if n.startswith("upperleg") or n.startswith("lowerleg") or n.startswith("foot"):
        w = w * smooth((-0.18 - z) / 0.10) if n.startswith("upperleg") else w                # thighs act only below the jacket hem
    if n.startswith(("lowerarm", "wrist")):
        w = w * smooth((z + 0.14) / 0.05)                               # forearm/hand bones never reach the trousers
    W[:, j] = w
W[:, names.index("pelvis")] += 0.02 * np.exp(-((z + 0.02) / 0.3) ** 2)       # a floor of weight so no vertex has all-zero influence
hh = smooth((z - 0.66) / 0.08)                                              # head and everything on it
W *= (1 - hh)[:, None]
W[:, names.index("head")] += hh
rowsum = W.sum(1, keepdims=True)
W = W / np.maximum(rowsum, 1e-9)
# keep the 4 strongest influences
idx = np.argsort(-W, axis=1)[:, :4]
Wp = np.zeros_like(W)
rows = np.arange(len(V))[:, None]
Wp[rows, idx] = W[rows, idx]
Wp /= np.maximum(Wp.sum(1, keepdims=True), 1e-9)
for j, n in enumerate(names):
    g = body.vertex_groups.new(name=n)
    nz = np.flatnonzero(Wp[:, j] > 0.005)
    for i in nz:
        g.add([int(i)], float(Wp[i, j]), "REPLACE")
print("MR weights: bones with influence %d of %d; vertices without weight %d" % (int((Wp.sum(0) > 0).sum()), len(names), int((Wp.sum(1) <= 0).sum())))
mod = body.modifiers.new("Armature", "ARMATURE")
mod.object = rig
body.parent = rig
body.matrix_parent_inverse = rig.matrix_world.inverted()
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("MR saved", E["OUT_BLEND"])
