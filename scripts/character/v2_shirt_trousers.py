"""v2 stage 6b (headless Blender): lavender-blue dress shirt (collar, placket, buttons, cuffs) and black flat-front trousers (crease, waistband, belt) on the
slimmed body, using the same shell-fitting approach as the blazer (v2_garment_lib).
env: IN_BLEND (blazer file), OUT_BLEND, OUT_DIR, TAG, SAMPLES
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_garment_lib.py").read())
E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
body = bpy.data.objects["Body"]
coll = bpy.data.collections["Garments"]
V, N, F = body_arrays(body)
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
cen = face_centres(V, F)

ARM = {1: (np.array([0.19, 0.0, 1.36]), np.array([0.287, -0.017, 1.06]), np.array([0.365, -0.09, 0.855])),
       -1: (np.array([-0.19, 0.0, 1.36]), np.array([-0.287, -0.017, 1.06]), np.array([-0.365, -0.09, 0.855]))}
NECK = np.array([0.0, -0.013])
WRIST_S = 0.17


def seg_dist(P, A, B):
    ab = B - A
    t = np.clip(((P - A) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (A + t[:, None] * ab), axis=1)


def arm_dist(P, sgn):
    S, El, Wr = ARM[sgn]
    return np.minimum(seg_dist(P, S, El), seg_dist(P, El, Wr))


def forearm_dir(sgn):
    S, El, Wr = ARM[sgn]
    d = Wr - El
    return d / np.linalg.norm(d)


def smooth_series(a, k=9):
    pad = k // 2
    return np.convolve(np.r_[[a[0]] * pad, a, [a[-1]] * pad], np.ones(k) / k, mode="valid")


shirt_mat = fabric_material("shirt_fabric", (0.66, 0.70, 0.86), rough=0.55, sheen=0.45, bump=0.06, scale=2600.0)       # lavender blue
trs_mat = fabric_material("trouser_fabric", (0.085, 0.09, 0.098), rough=0.62, sheen=0.25, bump=0.07, scale=1800.0)
btn_white = solid_material("shirt_button", (0.78, 0.80, 0.86, 1), rough=0.3, spec=0.5)
leather = solid_material("belt_leather", (0.012, 0.012, 0.013, 1), rough=0.42, spec=0.5, coat=0.15)
silver = solid_material("buckle_silver", (0.78, 0.79, 0.80, 1), rough=0.22, metal=1.0)

# ================================================================ SHIRT
Z_TOP = 1.47
sel = (cen[:, 2] > 0.93) & (cen[:, 2] < Z_TOP)
P0, F0, old = sub_mesh(V, F, sel)
N0 = N[old]
z = P0[:, 2]
w_arm = np.zeros(len(P0))
for sgn in (1, -1):
    w_arm = np.maximum(w_arm, smoothstep((0.085 - arm_dist(P0, sgn)) / 0.03) * (P0[:, 0] * sgn > 0.17))
ease = np.interp(z, [0.93, 1.05, 1.25, 1.40, 1.50], [0.016, 0.011, 0.009, 0.008, 0.007])
ease = ease * (1 - w_arm) + w_arm * 0.007
P1 = fit_shell(P0, N0, F0, ease, bvh, np.where(w_arm > 0.5, 0.004, 0.005), iters=14, lam=0.5)
SHIRT_CUFF_END = WRIST_S + 0.034


def f_shirt(P):
    P = np.atleast_2d(P)
    x, y, zz = P[:, 0], P[:, 1], P[:, 2]
    f_hem = 0.95 - zz
    f_neck = np.where(zz > 1.36, 0.062 - np.hypot(x - NECK[0], y - NECK[1]), -1.0)
    f_wr = np.full(len(P), -1.0)
    for sgn in (1, -1):
        S, El, Wr = ARM[sgn]
        plane = (P - El) @ forearm_dir(sgn) - SHIRT_CUFF_END
        f_wr = np.maximum(f_wr, np.where((arm_dist(P, sgn) < 0.14) & (x * sgn > 0.2), plane, -1.0))
    front = y < -0.02
    f_v = np.where(front & (zz > 1.355), (0.010 + 0.8 * (zz - 1.355)) - np.abs(x), -1.0)         # open collar: the top button is undone
    return np.maximum.reduce([f_hem, f_neck, f_wr, f_v])


P2, F2, _ = cut_by(P1, F0, f_shirt, snap_iters=3)
P2, F2, _, nd = drop_long_faces(P2, F2, 0.06)
P2 = smooth_boundary(P2, F2, iters=6)
shirt = to_object("Shirt", P2, F2, coll, shirt_mat)
solidify(shirt, 0.0016, offset=-1.0)
bvh_s = mesh_bvh(shirt)
print("V2ST shirt shell: %d vertices (dropped %d)" % (len(P2), nd))

# cuffs: a slightly thicker band over the last 3 cm of each sleeve
# placket strip down the centre front
def strip(name, x0, x1, z0, z1, offset, thick, mat, nu=6, nv=60):
    verts, faces = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            x, zz = x0 + (x1 - x0) * i / nu, z0 + (z1 - z0) * j / nv
            loc, nor, idx, dist = bvh_s.ray_cast(Vector((x, -0.7, zz)), Vector((0, 1, 0)))
            if loc is None:
                loc, nor, idx, dist = bvh_s.find_nearest(Vector((x, -0.12, zz)))
            verts.append(np.array(loc) + np.array(nor) * offset)
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    ob = to_object(name, np.array(verts), faces, coll, mat)
    solidify(ob, thick, offset=-1.0)
    return ob


placket = strip("Shirt_placket", -0.016, 0.016, 0.95, 1.355, 0.0014, 0.0016, shirt_mat, nv=50)
cuffs = []
for sgn, nm in ((1, "L"), (-1, "R")):
    S, El, Wr = ARM[sgn]
    df = forearm_dir(sgn)
    u = np.cross(df, [0, 0, 1.0])
    u /= np.linalg.norm(u)
    w = np.cross(df, u)
    verts, faces = [], []
    ns, nth = 6, 40
    for a in range(ns + 1):
        s = SHIRT_CUFF_END - 0.034 + 0.034 * a / ns
        c = El + df * s
        for b in range(nth):
            th = 2 * math.pi * b / nth
            d = math.cos(th) * u + math.sin(th) * w
            loc, nor, idx, dist = bvh_s.ray_cast(Vector(c + d * 0.12), Vector(-d))
            verts.append(np.array(loc) + np.array(nor) * 0.0022 if loc is not None else c + d * 0.04)
    for a in range(ns):
        for b in range(nth):
            faces.append((a * nth + b, a * nth + (b + 1) % nth, (a + 1) * nth + (b + 1) % nth, (a + 1) * nth + b))
    cf = to_object("Shirt_cuff_" + nm, np.array(verts), faces, coll, shirt_mat)
    solidify(cf, 0.0018, offset=-1.0)
    cuffs.append(cf)
    out_dir = np.array([sgn, 0, 0.0]) - (np.array([sgn, 0, 0.0]) @ df) * df
    out_dir /= np.linalg.norm(out_dir)
    loc, nor, idx, dist = bvh_s.ray_cast(Vector(El + df * (SHIRT_CUFF_END - 0.012) + out_dir * 0.12), Vector(-out_dir))
    if loc is not None:
        cuffs.append(button(coll, "Shirt_cuff_button_" + nm, np.array(loc) + np.array(nor) * 0.0045, nor, 0.0048, 0.0030, btn_white))

# collar: band + points, open at the front
def neck_z(theta, r=0.072):
    x, y = NECK[0] + r * math.sin(theta), NECK[1] + r * math.cos(theta)
    loc, nor, idx, dist = bvh_s.ray_cast(Vector((x, y, 1.65)), Vector((0, 0, -1)))
    return loc.z if loc is not None else None


SPROF = [(0.003, 0.0), (-0.004, 0.010), (-0.006, 0.023), (-0.002, 0.030), (0.008, 0.031), (0.021, 0.023), (0.035, 0.010), (0.047, 0.003)]
TH_E, NS_C, R0 = math.radians(128), 64, 0.066
th_ = np.linspace(-TH_E, TH_E, NS_C)
zz0 = [neck_z(t) for t in th_]
ok = np.array([q is not None for q in zz0])
zc = smooth_series(np.interp(th_, th_[ok], np.array([q for q in zz0 if q is not None], float)), 9)
verts, faces = [], []
for si, th in enumerate(th_):
    taper = smoothstep((TH_E - abs(th)) / 0.5) * 0.75 + 0.25
    for pi_, (dr, dz) in enumerate(SPROF):
        r = R0 + dr * (1.0 + 0.5 * (1 - taper) * (1 if dr > 0 else 0))
        x, y = NECK[0] + r * math.sin(th), NECK[1] + r * math.cos(th)
        zv = zc[si] + dz * taper
        if pi_ >= 5:
            loc, nor, idx, dist = bvh_s.ray_cast(Vector((x, y, zv + 0.05)), Vector((0, 0, -1)))
            if loc is not None:
                zv = min(zv, loc.z + 0.003 + 0.002 * (pi_ - 5))
        verts.append((x, y, zv))
for si in range(NS_C - 1):
    for pi_ in range(len(SPROF) - 1):
        a = si * len(SPROF) + pi_
        faces.append((a, a + len(SPROF), a + len(SPROF) + 1, a + 1))
scollar = to_object("Shirt_collar", np.array(verts), faces, coll, shirt_mat)
solidify(scollar, 0.0025, offset=0.0)
# buttons down the placket
sbuttons = []
for zz in (1.325, 1.245, 1.165, 1.085, 1.005):
    loc, nor, idx, dist = bvh_s.ray_cast(Vector((0.0, -0.7, zz)), Vector((0, 1, 0)))
    if loc is not None:
        sbuttons.append(button(coll, "Shirt_button_%.0f" % (zz * 100), np.array(loc) + np.array(nor) * 0.0036, nor, 0.0048, 0.0030, btn_white))
print("V2ST shirt parts: placket, 2 cuffs, collar, %d buttons" % (len(sbuttons) + 2))

# ================================================================ TROUSERS
Z_WAIST, Z_ANKLE = 1.062, 0.074
sel = (cen[:, 2] > Z_ANKLE - 0.03) & (cen[:, 2] < Z_WAIST + 0.03)
sel &= np.abs(cen[:, 0]) < 0.235                               # legs and pelvis only, never the arms and hands
P0, F0, old = sub_mesh(V, F, sel)
N0 = N[old]
z = P0[:, 2]
ease = np.interp(z, [0.06, 0.20, 0.45, 0.62, 0.74, 0.80, 0.95, 1.06], [0.034, 0.030, 0.032, 0.034, 0.026, 0.018, 0.014, 0.012])     # loose below the jacket hem, close under it
inner = smoothstep((0.07 - np.abs(P0[:, 0])) / 0.05) * smoothstep((0.85 - z) / 0.1)          # keep the inseams from crossing each other
ease = ease * (1 - 0.7 * inner)
P1 = fit_shell(P0, N0, F0, ease, bvh, 0.008, iters=30, lam=0.5)
# taper toward the hem: a straight tailored leg, slightly narrower below the knee


def f_trs(P):
    P = np.atleast_2d(P)
    return np.maximum(Z_ANKLE - P[:, 2], P[:, 2] - Z_WAIST)


P2, F2, _ = cut_by(P1, F0, f_trs, snap_iters=3)
P2, F2, _, nd = drop_long_faces(P2, F2, 0.06)
P2 = smooth_boundary(P2, F2, iters=6)
# crease: a pressed ridge down the front and back of each leg
Nv = np.zeros_like(P2)
for f in F2:
    n = np.cross(P2[f[1]] - P2[f[0]], P2[f[2]] - P2[f[0]])
    for i in f:
        Nv[i] += n
Nv /= np.maximum(np.linalg.norm(Nv, axis=1, keepdims=True), 1e-9)
for sgn in (1, -1):
    leg = (P2[:, 0] * sgn > 0.01) & (P2[:, 2] < 0.86)
    zz_ = P2[:, 2]
    xc = np.interp(zz_, [0.09, 0.3, 0.5, 0.7, 0.86], [0.165, 0.158, 0.148, 0.140, 0.120]) * sgn
    ridge = 0.0028 * np.exp(-((P2[:, 0] - xc) / 0.0075) ** 2) * (np.abs(Nv[:, 1]) > 0.7) * leg * smoothstep((zz_ - 0.09) / 0.05)
    P2 = P2 + Nv * ridge[:, None]
trs = to_object("Trousers", P2, F2, coll, trs_mat)
solidify(trs, 0.0035, offset=-1.0)
bvh_t = mesh_bvh(trs)
print("V2ST trousers: %d vertices (dropped %d)" % (len(P2), nd))

# waistband + belt: a ring around the waist projected onto the trouser shell
def ring(name, z0, z1, offset, thick, mat, nth=96, nz=4):
    verts, faces = [], []
    for j in range(nz + 1):
        zz = z0 + (z1 - z0) * j / nz
        for b in range(nth):
            th = 2 * math.pi * b / nth
            d = np.array([math.sin(th), math.cos(th), 0.0])
            c = np.array([0.0, -0.02, zz])
            loc, nor, idx, dist = bvh_t.ray_cast(Vector(c + d * 0.4), Vector(-d))
            verts.append(np.array(loc) + np.array(nor) * offset if loc is not None else c + d * 0.15)
    for j in range(nz):
        for b in range(nth):
            faces.append((j * nth + b, j * nth + (b + 1) % nth, (j + 1) * nth + (b + 1) % nth, (j + 1) * nth + b))
    ob = to_object(name, np.array(verts), faces, coll, mat)
    solidify(ob, thick, offset=-1.0)
    return ob


waistband = ring("Waistband", 1.005, 1.055, 0.0012, 0.0030, trs_mat)
belt = ring("Belt", 1.014, 1.046, 0.0040, 0.0035, leather)
loc, nor, idx, dist = bvh_t.ray_cast(Vector((0.0, -0.7, 1.03)), Vector((0, 1, 0)))
bm_ = bmesh.new()
W_, H_, T_, B_ = 0.046, 0.034, 0.0045, 0.0055          # outer width/height, thickness, bar width
for cx, cz, bw, bh in ((0, H_ / 2 - B_ / 2, W_, B_), (0, -H_ / 2 + B_ / 2, W_, B_), (-W_ / 2 + B_ / 2, 0, B_, H_), (W_ / 2 - B_ / 2, 0, B_, H_), (0.004, 0, 0.0035, H_ * 0.7)):
    bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation((cx, 0, cz)) @ Matrix.Diagonal((bw, T_, bh, 1.0)))
frame_me = bpy.data.meshes.new("Buckle")
bm_.to_mesh(frame_me)
bm_.free()
frame_me.materials.append(silver)
buckle = bpy.data.objects.new("Buckle", frame_me)
buckle.location = np.array(loc) + np.array(nor) * 0.0070 if loc is not None else (0, -0.16, 1.027)
coll.objects.link(buckle)
print("V2ST waistband, belt, buckle done")

for o in coll.objects:
    if o.type == "MESH" and not o.name.startswith(("Button", "Shirt_button", "Buckle")):
        Pv = np.array([v.co[:] for v in o.data.vertices])
        L = max(np.linalg.norm(Pv[e.vertices[0]] - Pv[e.vertices[1]]) for e in o.data.edges)
        print("V2ST %-16s verts %6d longest edge %.3f m" % (o.name, len(Pv), L))
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2ST saved", E["OUT_BLEND"])

if E.get("OUT_DIR"):
    setup_cycles(int(E.get("SAMPLES", 32)))
    sc.render.resolution_x, sc.render.resolution_y = 600, 900
    for n in ("FBHead", "fbCamera"):
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    pivot = bpy.data.objects.get("turntable") or bpy.data.objects.new("turntable", None)
    if pivot.name not in sc.collection.objects:
        sc.collection.objects.link(pivot)
    for o in bpy.data.objects:
        if o.type in {"MESH", "CURVES"} and o.parent is None and not o.name.startswith("studio_"):
            o.parent = pivot
    centre = Vector((0, 0, 0.90))
    for view, yaw, dist, ctr in (("front", 0, 4.9, centre), ("three_q", 35, 4.9, centre), ("side", 90, 4.9, centre), ("back", 180, 4.9, centre), ("torso", 0, 2.6, Vector((0, 0, 1.22))), ("lower", 20, 3.0, Vector((0, 0, 0.55)))):
        pivot.rotation_euler = (0, 0, math.radians(yaw))
        cam.data.lens = 85
        cam.location = ctr + Vector((0, -dist, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
        bpy.context.view_layer.update()
        studio_v2(cam, ctr, floor_z=0.0, key_scale=0.35)
        sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "outfit"), view))
        bpy.ops.render.render(write_still=True)
