"""v2 stage 6c (headless Blender): black leather dress shoes and a silver wristwatch.

Shoes: the foot surface of the body is the last. The shell is fitted snugly (ease 7 mm, relaxed + pushed out like the garments), the toe box is lengthened, the opening is
cut at the ankle, a welted outsole 12 mm thick is built from the bottom faces, plus laces and a toe-cap seam. Watch: stainless case with bezel, dial, markers, hands and
crown on the back of the left wrist, bracelet band around the wrist. env: IN_BLEND, OUT_BLEND, OUT_DIR, TAG, SAMPLES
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

leather = bpy.data.materials.new("shoe_leather")
leather.use_nodes = True
b = leather.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.008, 0.008, 0.009, 1)
b.inputs["Roughness"].default_value = 0.34
for k, v in (("Coat Weight", 0.35), ("Coat Roughness", 0.12), ("Specular IOR Level", 0.5)):
    b.inputs[k].default_value = v
nt = leather.node_tree
tc = nt.nodes.new("ShaderNodeTexCoord")
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 900
noise.inputs["Detail"].default_value = 4
bump = nt.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.15
bump.inputs["Distance"].default_value = 0.0004
nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
sole_mat = solid_material("shoe_sole", (0.02, 0.018, 0.017, 1), rough=0.55, spec=0.4)
lace_mat = solid_material("shoe_lace", (0.015, 0.015, 0.016, 1), rough=0.6, spec=0.3)

SOLE = 0.012


def sgnpow(v, e):
    return np.sign(v) * np.abs(v) ** e


def loft(name, stations, mat, close_ends=True):
    """stations: list of rings (each an (M, 3) array) from the back to the front; ends are closed with an apex."""
    M = len(stations[0])
    verts = [np.mean(stations[0], axis=0)] + [p for ring in stations for p in ring] + [np.mean(stations[-1], axis=0)]
    faces = []
    for k in range(len(stations) - 1):
        for m in range(M):
            a, b2 = 1 + k * M + m, 1 + k * M + (m + 1) % M
            faces.append((a, b2, b2 + M, a + M))
    last = 1 + (len(stations) - 1) * M
    for m in range(M):
        faces.append((0, 1 + (m + 1) % M, 1 + m))
        faces.append((len(verts) - 1, last + m, last + (m + 1) % M))
    ob = to_object(name, np.array(verts), faces, coll, mat)
    return ob


for sgn, nm in ((1, "L"), (-1, "R")):
    foot = V[(V[:, 2] < 0.125) & (V[:, 0] * sgn > 0.09) & (V[:, 0] * sgn < 0.30)]
    y_back, y_front = foot[:, 1].max() + 0.012, foot[:, 1].min() - 0.042
    ys = np.linspace(y_back, y_front, 96)
    bins = np.arange(foot[:, 1].min() - 0.002, foot[:, 1].max() + 0.012, 0.008)
    xlo, xhi, ztop = [], [], []
    for lo in bins:
        sl = foot[(foot[:, 1] >= lo) & (foot[:, 1] < lo + 0.008)]
        if len(sl):
            xlo.append(sl[:, 0].min() * sgn if sgn > 0 else (-sl[:, 0].max()))
            xhi.append(sl[:, 0].max() * sgn if sgn > 0 else (-sl[:, 0].min()))
            ztop.append(min(sl[:, 2].max(), 0.100))
        else:
            xlo.append(np.nan)
            xhi.append(np.nan)
            ztop.append(np.nan)
    yc_b = bins + 0.004
    good = ~np.isnan(xlo)
    def smooth5(a):
        return np.convolve(np.pad(a, 2, mode="edge"), np.ones(5) / 5, mode="valid")          # edge-padded so the ends do not shrink toward zero

    xl = smooth5(np.interp(yc_b, yc_b[good], np.array(xlo)[good]))
    xh = smooth5(np.interp(yc_b, yc_b[good], np.array(xhi)[good]))
    zt = smooth5(np.interp(yc_b, yc_b[good], np.array(ztop)[good]))
    up_rings, so_rings = [], []
    M = 56
    for y in ys:
        xl_, xh_, zt_ = (np.interp(y, yc_b, a_) for a_ in (xl, xh, zt))
        # cap the two ends: heel cap (back 3 cm) and toe cap (the shoe extends 26 mm past the toes, cap over the last 34 mm)
        cap_b = np.clip(1 - np.abs((y_back - 0.034 - y) / 0.034) ** 2.4, 0, 1) ** (1 / 2.4) if y > y_back - 0.034 else 1.0
        cap_f = np.clip(1 - np.abs((y - (y_front + 0.046)) / 0.046) ** 2.4, 0, 1) ** (1 / 2.4) if y < y_front + 0.046 else 1.0
        taper = min(cap_b, cap_f)
        xc, half = sgn * (xl_ + xh_) / 2, (xh_ - xl_) / 2 + 0.006
        u_ = (y_back - y) / (y_back - y_front)                       # 0 at the heel, 1 at the toe
        height = float(np.interp(u_, [0.0, 0.10, 0.28, 0.45, 0.58, 0.80, 0.92, 1.0], [0.052, 0.074, 0.088, 0.088, 0.078, 0.054, 0.046, 0.042]))
        height = max(height, min(zt_ + 0.011, 0.096))                  # never lower than the foot it covers
        ring_u, ring_s = [], []
        for m in range(M):
            t = 2 * math.pi * m / M
            c, sn = math.cos(t), math.sin(t)
            xu = xc + half * taper * sgnpow(c, 2 / 2.2)
            zu = (height * taper) / 2 * (1 + sgnpow(sn, 2 / 2.0)) if sn > 0 else (height * taper) / 2 * (1 + sgnpow(sn, 2 / 7.0))
            ring_u.append((xu, y, zu * 1.0 + 0.0))
            xs_ = xc + (half + 0.004) * taper * sgnpow(c, 2 / 3.0)
            zs_ = -SOLE + (SOLE + 0.002) / 2 * (1 + sgnpow(sn, 2 / 5.0))
            ring_s.append((xs_, y, zs_ * 1.0))
        up_rings.append(np.array(ring_u))
        so_rings.append(np.array(ring_s))
    upper = loft("Shoe_upper_" + nm, up_rings, leather)
    sole = loft("Shoe_sole_" + nm, so_rings, sole_mat)
    # toe-cap seam: a low ridge across the vamp
    Pv = np.array([v.co[:] for v in upper.data.vertices])
    y_seam = y_front + 0.068
    ridge = 0.0014 * np.exp(-((Pv[:, 1] - y_seam) / 0.0035) ** 2) * (Pv[:, 2] > 0.012)
    for v, r in zip(upper.data.vertices, ridge):
        if r > 1e-5:
            v.co.z += r
    for ob in (upper, sole):
        for p in ob.data.polygons:
            p.use_smooth = True
    print("V2SW shoe %s: length %.0f mm, width %.0f mm, height %.0f mm" % (nm, 1000 * (y_back - y_front), 1000 * ((xh - xl).max() + 0.02), 1000 * zt.max()))
    # laces: five bars across the instep
    bvh_u = mesh_bvh(upper)
    xc_mid = sgn * float(np.interp(y_front + 0.14, yc_b, (xl + xh) / 2))
    for k, y in enumerate(np.linspace(y_front + 0.105, y_front + 0.200, 5)):
        loc, nor, idx, dist = bvh_u.ray_cast(Vector((sgn * float(np.interp(y, yc_b, (xl + xh) / 2)), y, 0.25)), Vector((0, 0, -1)))
        if loc is None:
            continue
        bmz = bmesh.new()
        bmesh.ops.create_cone(bmz, cap_ends=True, segments=10, radius1=0.0017, radius2=0.0017, depth=0.036)
        mz = bpy.data.meshes.new("lace")
        bmz.to_mesh(mz)
        bmz.free()
        lace = bpy.data.objects.new("Lace_%s_%d" % (nm, k), mz)
        lace.location = Vector(loc) + Vector(nor) * 0.0016
        lace.rotation_mode = "QUATERNION"
        nrm = Vector(nor)
        lat = Vector((1, 0, 0))
        lat = (lat - nrm * lat.dot(nrm)).normalized()
        lace.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(lat)
        mz.materials.append(lace_mat)
        coll.objects.link(lace)

# ---------------------------------------------------------------- watch on the left wrist (x > 0)
steel = solid_material("watch_steel", (0.62, 0.64, 0.66, 1), rough=0.28, metal=1.0)
dial_mat = solid_material("watch_dial", (0.80, 0.82, 0.86, 1), rough=0.35, spec=0.5)
hand_mat = solid_material("watch_hands", (0.02, 0.02, 0.025, 1), rough=0.4)
glass = solid_material("watch_glass", (0.9, 0.95, 1.0, 1), rough=0.05, spec=1.0)
ARM_L = (np.array([0.19, 0.0, 1.36]), np.array([0.287, -0.017, 1.06]), np.array([0.365, -0.09, 0.855]))
El, Wr = ARM_L[1], ARM_L[2]
df = (Wr - El) / np.linalg.norm(Wr - El)
s_w = 0.172 + 0.040
c = El + df * s_w
u = np.cross(df, [0, 0, 1.0])
u /= np.linalg.norm(u)
w = np.cross(df, u)
out_dir = np.array([1.0, 0, 0]) - (np.array([1.0, 0, 0]) @ df) * df
out_dir /= np.linalg.norm(out_dir)
loc, nor, idx, dist = bvh.ray_cast(Vector(c + out_dir * 0.12), Vector(-out_dir))
print("V2SW wrist surface at", tuple(round(v, 3) for v in loc))
# bracelet ring
verts, faces = [], []
ns, nth = 5, 48
for a in range(ns + 1):
    cc = c + df * (-0.011 + 0.022 * a / ns)
    for bidx in range(nth):
        th = 2 * math.pi * bidx / nth
        d = math.cos(th) * u + math.sin(th) * w
        l2, n2, i2, d2 = bvh.ray_cast(Vector(cc + d * 0.12), Vector(-d))
        verts.append(np.array(l2) + np.array(n2) * 0.0022 if l2 is not None else cc + d * 0.03)
for a in range(ns):
    for bidx in range(nth):
        faces.append((a * nth + bidx, a * nth + (bidx + 1) % nth, (a + 1) * nth + (bidx + 1) % nth, (a + 1) * nth + bidx))
band = to_object("Watch_band", np.array(verts), faces, coll, steel)
solidify(band, 0.0030, offset=1.0)
top = np.array(loc) + np.array(nor) * 0.0045
q = Vector((0, 0, 1)).rotation_difference(Vector(nor))


def cyl(name, r, h, offset, mat, seg=48):
    bmc = bmesh.new()
    bmesh.ops.create_cone(bmc, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(name)
    bmc.to_mesh(me)
    bmc.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = top + np.array(nor) * offset
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = q
    coll.objects.link(ob)
    return ob


cyl("Watch_case", 0.0195, 0.0090, 0.0040, steel)
cyl("Watch_bezel", 0.0188, 0.0016, 0.0092, steel)
cyl("Watch_dial", 0.0170, 0.0010, 0.0096, dial_mat)
cyl("Watch_glass", 0.0172, 0.0008, 0.0104, glass)
for k in range(12):                                         # hour markers
    th = 2 * math.pi * k / 12
    bmm = bmesh.new()
    bmesh.ops.create_cube(bmm, size=1.0, matrix=Matrix.Diagonal((0.0010 if k % 3 else 0.0018, 0.0034 if k % 3 else 0.0046, 0.0008, 1.0)))
    me = bpy.data.meshes.new("mk")
    bmm.to_mesh(me)
    bmm.free()
    me.materials.append(hand_mat)
    mk = bpy.data.objects.new("Watch_marker_%d" % k, me)
    ax, ay = math.sin(th), math.cos(th)
    lat = np.array(u) * ax + np.array(df) * ay
    lat = lat - np.dot(lat, nor) * np.array(nor)
    lat = lat / np.linalg.norm(lat)
    mk.location = top + np.array(nor) * 0.0106 + lat * 0.0140
    mk.rotation_mode = "QUATERNION"
    zq = Vector((0, 0, 1)).rotation_difference(Vector(nor))
    mk.rotation_quaternion = zq @ Vector((0, 1, 0)).rotation_difference(zq.inverted() @ Vector(lat))
    coll.objects.link(mk)
for nm, length, ang in (("hour", 0.0095, math.radians(305)), ("minute", 0.0140, math.radians(60))):
    bmh = bmesh.new()
    bmesh.ops.create_cube(bmh, size=1.0, matrix=Matrix.Translation((0, length / 2, 0)) @ Matrix.Diagonal((0.0012, length, 0.0008, 1.0)))
    me = bpy.data.meshes.new(nm)
    bmh.to_mesh(me)
    bmh.free()
    me.materials.append(hand_mat)
    hd = bpy.data.objects.new("Watch_hand_" + nm, me)
    hd.location = top + np.array(nor) * 0.0112
    lat = np.array(df) * math.cos(ang) + np.array(u) * math.sin(ang)
    lat = lat - np.dot(lat, nor) * np.array(nor)
    lat = lat / np.linalg.norm(lat)
    zq = Vector((0, 0, 1)).rotation_difference(Vector(nor))
    hd.rotation_mode = "QUATERNION"
    hd.rotation_quaternion = zq @ Vector((0, 1, 0)).rotation_difference(zq.inverted() @ Vector(lat))
    coll.objects.link(hd)
crown = cyl("Watch_crown", 0.0032, 0.0050, 0.0040, steel, seg=16)
crown.location = top + np.array(nor) * 0.0040 + df * 0.0 + (-np.array(u) * 0.0 + np.array(df) * -0.0)
# crown on the hand side of the case (toward the fingers)
crown.location = top + np.array(nor) * 0.0070 + np.array(df) * 0.0215
crown.rotation_quaternion = (Vector((0, 0, 1)).rotation_difference(Vector(df)))
print("V2SW watch built")

bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2SW saved", E["OUT_BLEND"])

if E.get("OUT_DIR"):
    setup_cycles(int(E.get("SAMPLES", 32)))
    sc.render.resolution_x, sc.render.resolution_y = 700, 700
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
    wrist_c = Vector(c)
    for view, yaw, dist, ctr in (("feet", 25, 1.5, Vector((0.0, -0.02, 0.06))), ("feet_side", 90, 1.3, Vector((0.0, 0.0, 0.07))), ("watch", 0, 0.6, wrist_c), ("watch_q", -50, 0.6, wrist_c)):
        pivot.rotation_euler = (0, 0, math.radians(yaw))
        cam.data.lens = 85
        cc = Matrix.Rotation(math.radians(yaw), 3, "Z") @ ctr
        cam.location = cc + Vector((0, -dist, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
        bpy.context.view_layer.update()
        studio_v2(cam, cc, floor_z=-SOLE, key_scale=0.4)
        sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "sw"), view))
        bpy.ops.render.render(write_still=True)
