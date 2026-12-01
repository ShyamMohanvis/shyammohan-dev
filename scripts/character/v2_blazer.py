"""v2 stage 6a (headless Blender): the slate-grey two-button notch-lapel blazer, tailored on the slimmed body.

Main shell: fitted with ease + push-out (v2_garment_lib), pattern edges cut with smooth functions (hem with rounded cutaway corners, sleeve ends just past the
wrist, neckline, V front opening above the button), thickness added. Lapels are the front-edge patch folded over the roll line and laid on the jacket front;
the collar is a stand + fall swept around the neck; buttons (4-hole, front and cuff), chest welt pocket and two hip flap pockets sit on the shell surface.
env: IN_BLEND, OUT_BLEND, OUT_DIR, TAG, ITERS, SAMPLES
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
V, N, F = body_arrays(body)
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
coll = bpy.data.collections.new("Garments")
sc.collection.children.link(coll)

ARM = {1: (np.array([0.19, 0.0, 1.36]), np.array([0.287, -0.017, 1.06]), np.array([0.365, -0.09, 0.855])),
       -1: (np.array([-0.19, 0.0, 1.36]), np.array([-0.287, -0.017, 1.06]), np.array([-0.365, -0.09, 0.855]))}
NECK = np.array([0.0, -0.013])
Z_BTN, Z_HEM, Z_NECK = 1.08, 0.80, 1.44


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


# wrist = narrowest forearm section between 12 and 22 cm from the elbow
WRIST_S = {}
for sgn in (1, -1):
    S, El, Wr = ARM[sgn]
    df = forearm_dir(sgn)
    u = np.cross(df, [0, 0, 1.0])
    u /= np.linalg.norm(u)
    w = np.cross(df, u)
    prof = []
    for s in np.arange(0.12, 0.221, 0.01):
        sel = (np.abs((V - El) @ df - s) < 0.006) & (arm_dist(V, sgn) < 0.08) & (V[:, 0] * sgn > 0.2)
        if sel.sum() > 6:
            perp = (V[sel] - El) - ((V[sel] - El) @ df)[:, None] * df
            prof.append((s, float(np.ptp(perp @ u) * np.ptp(perp @ w))))
    WRIST_S[sgn] = min(prof, key=lambda r: r[1])[0]
    print("V2BZ side %+d wrist at %.2f m from the elbow (%.3f, %.3f, %.3f)" % (sgn, WRIST_S[sgn], *(El + df * WRIST_S[sgn])))
SLEEVE_END = {k: v + 0.010 for k, v in WRIST_S.items()}

cen = face_centres(V, F)
P0, F0, old = sub_mesh(V, F, (cen[:, 2] > Z_HEM - 0.03) & (cen[:, 2] < 1.47))
N0 = N[old]
z = P0[:, 2]
ease = np.interp(z, [0.78, 0.95, 1.08, 1.20, 1.30, 1.40, 1.50], [0.034, 0.030, 0.026, 0.024, 0.020, 0.016, 0.014])
w_arm = np.zeros(len(P0))
for sgn in (1, -1):
    w_arm = np.maximum(w_arm, smoothstep((0.085 - arm_dist(P0, sgn)) / 0.03) * (P0[:, 0] * sgn > 0.17))
ease = ease * (1 - w_arm) + w_arm * np.interp(z, [0.80, 1.00, 1.20, 1.36], [0.012, 0.016, 0.020, 0.020])
for sgn in (1, -1):
    ease = ease + 0.011 * np.exp(-np.sum((P0 - np.array([sgn * 0.205, 0.0, 1.395])) ** 2, axis=1) / (2 * 0.055 ** 2))
P1 = fit_shell(P0, N0, F0, ease, bvh, np.where(w_arm > 0.5, 0.007, 0.010), iters=int(E.get("ITERS", 18)), lam=0.5)
bvh1 = build_bvh(P1, F0)

ybins = np.arange(0.7, 1.5, 0.05)
yc = np.array([(V[(V[:, 2] >= a) & (V[:, 2] < a + 0.05) & (np.abs(V[:, 0]) < 0.15), 1].min() + V[(V[:, 2] >= a) & (V[:, 2] < a + 0.05) & (np.abs(V[:, 0]) < 0.15), 1].max()) / 2 for a in ybins])
y_mid = lambda zz: np.interp(zz, ybins + 0.025, yc)
x_roll = lambda zz: 0.078 * np.clip((zz - Z_BTN) / (Z_NECK - Z_BTN), 0, 1.2) ** 0.85
cutaway = lambda zz: 0.0012 + 0.064 * np.clip((Z_BTN - zz - 0.09) / (Z_BTN - Z_HEM - 0.09), 0, 1.5) ** 1.6
RHO = 0.05


def f_all(P):
    P = np.atleast_2d(P)
    x, y, zz = P[:, 0], P[:, 1], P[:, 2]
    front = y < y_mid(zz) - 0.012
    gap = np.where(zz > Z_BTN, x_roll(zz), cutaway(zz)) - np.abs(x)
    f_open = np.where(front, gap, -1.0)
    cx = cutaway(Z_HEM)
    in_sq = front & (np.abs(x) > cx) & (np.abs(x) < cx + RHO) & (zz < Z_HEM + RHO)
    f_corner = np.where(in_sq, np.hypot(np.abs(x) - (cx + RHO), zz - (Z_HEM + RHO)) - RHO, -1.0)
    f_hem = Z_HEM - zz
    f_neck = np.where(zz > 1.30, 0.078 - np.hypot(x - NECK[0], y - NECK[1]), -1.0)
    f_wr = np.full(len(P), -1.0)
    for sgn in (1, -1):
        S, El, Wr = ARM[sgn]
        plane = (P - El) @ forearm_dir(sgn) - SLEEVE_END[sgn]
        f_wr = np.maximum(f_wr, np.where((arm_dist(P, sgn) < 0.14) & (x * sgn > 0.2), plane, -1.0))
    return np.maximum.reduce([f_open, f_corner, f_hem, f_neck, f_wr])


P2, F2, _ = cut_by(P1, F0, f_all, snap_iters=3)
P2, F2, _, ndrop = drop_long_faces(P2, F2, 0.06)
P2 = smooth_boundary(P2, F2, iters=8)
print("V2BZ main shell: dropped %d over-long faces" % ndrop)
fab = fabric_material("blazer_fabric", (0.306, 0.353, 0.384), rough=0.60, sheen=0.30, bump=0.10, scale=1400.0)       # sRGB #4e5a62
btn_mat = solid_material("blazer_button", (0.012, 0.014, 0.016, 1), rough=0.25, spec=0.6)
blz = to_object("Blazer", P2, F2, coll, fab)
solidify(blz, 0.0035, offset=-1.0)
bvh_b = mesh_bvh(blz)
print("V2BZ main shell: %d vertices after cuts" % len(P2))

# ---------------------------------------------------------------- lapels: front-edge patch folded over the roll line
def roll_frame(sgn):
    zs = np.linspace(Z_BTN, Z_NECK, 41)
    pts, nrm = [], []
    for zz in zs:
        loc, nor, idx, dist = bvh1.ray_cast(Vector((sgn * x_roll(zz), -0.6, zz)), Vector((0, 1, 0)))
        pts.append(np.array(loc))
        nrm.append(np.array(nor))
    pts, nrm = np.array(pts), np.array(nrm)
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = nrm - (nrm * t).sum(1, keepdims=True) * t
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    t_in = np.cross(nrm, t) * sgn
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return pts, nrm, t, t_in, s


def lapel(sgn):
    Lp, Ln, Lt, Lin, Ls = roll_frame(sgn)
    Ltot = Ls[-1]
    w_max = 0.074
    wfun = lambda s: w_max * smoothstep(s / 0.20) ** 0.7
    s_top = lambda d: Ltot + 0.004 - 0.36 * d

    def sd(P):
        P = np.atleast_2d(P)
        i = np.argmin(((P[:, None, :] - Lp[None]) ** 2).sum(2), axis=1)
        dl = ((P - Lp[i]) * Lt[i]).sum(1)
        q = Lp[i] + Lt[i] * dl[:, None]
        return Ls[i] + dl, ((P - q) * Lin[i]).sum(1), q, i

    def f_lapel(P):
        s, d, q, i = sd(P)
        return np.maximum.reduce([d - wfun(s), -d - 0.006, s - s_top(d), -s - 0.004])

    cen1 = np.array([P1[f].mean(axis=0) for f in F0])
    s, d, q, i = sd(cen1)
    sel = (cen1[:, 1] < y_mid(cen1[:, 2]) - 0.0) & (cen1[:, 2] > Z_BTN - 0.03) & (cen1[:, 2] < Z_NECK + 0.04) & (d > -0.02) & (d < 0.10) & (s > -0.03) & (s < Ltot + 0.03)
    Pp, Fp, _ = sub_mesh(P1, F0, sel)
    Pp, Fp, _ = cut_by(Pp, Fp, f_lapel, snap_iters=4)
    Pp, Fp, _, _ = drop_long_faces(Pp, Fp, 0.05)
    Pp = smooth_boundary(Pp, Fp, iters=16)
    s, d, q, i = sd(Pp)
    out = np.zeros_like(Pp)
    for k in range(len(Pp)):
        T = q[k] - d[k] * Lin[i[k]]                                         # fold: mirror the in-surface offset across the roll line
        n = Ln[i[k]]
        loc, nor, idx, dist = bvh_b.ray_cast(Vector(T + n * 0.07), Vector(-n))
        lift = 0.0045 + 0.007 * smoothstep(d[k] / 0.03)
        out[k] = (np.array(loc) + np.array(nor) * lift) if loc is not None else T + n * lift
    ob = to_object("Lapel_" + ("L" if sgn > 0 else "R"), out, Fp, coll, fab)
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    sub.boundary_smooth = "PRESERVE_CORNERS"
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sub.name)
    solidify(ob, 0.0045, offset=-1.0)
    return ob, Ltot


lap_objs = []
for sgn in (1, -1):
    ob, Ltot = lapel(sgn)
    lap_objs.append(ob)
print("V2BZ lapels built, roll line length %.3f m" % Ltot)

# ---------------------------------------------------------------- collar: stand + fall around the neck
def neckline_z(theta, r=0.086):
    x, y = NECK[0] + r * math.sin(theta), NECK[1] + r * math.cos(theta)
    loc, nor, idx, dist = bvh_b.ray_cast(Vector((x, y, 1.65)), Vector((0, 0, -1)))
    return loc.z if loc is not None else None


PROF = [(0.004, 0.0), (-0.006, 0.008), (-0.011, 0.020), (-0.008, 0.029), (0.0, 0.032), (0.012, 0.027), (0.025, 0.014), (0.036, 0.004)]
TH_END, NST, R0 = math.radians(114), 56, 0.080
Z_COLLAR_TOP = 1.484
thetas = np.linspace(-TH_END, TH_END, NST)
z0 = np.array([neckline_z(t) for t in thetas], dtype=object)
good = np.array([v is not None for v in z0])
z0f = np.interp(thetas, thetas[good], np.array([v for v in z0[good]], float))
kern = np.ones(9) / 9
z0f = np.convolve(np.r_[[z0f[0]] * 4, z0f, [z0f[-1]] * 4], kern, mode="valid")            # smooth the neckline height
verts, faces = [], []
for si, th in enumerate(thetas):
    taper = smoothstep((TH_END - abs(th)) / 0.55) * 0.6 + 0.4
    hs = float(np.clip((Z_COLLAR_TOP - z0f[si]) / 0.032, 0.25, 1.8))        # collar top stays level: tall at the back where the neckline dips, low at the shoulders
    for pi_, (dr, dz) in enumerate(PROF):
        r = R0 + dr * (1.0 + 0.4 * (1 - taper) * (1 if dr > 0 else 0))
        x, y = NECK[0] + r * math.sin(th), NECK[1] + r * math.cos(th)
        zz = z0f[si] + dz * taper * hs
        if pi_ >= 5:                                                         # the fall lies on the shoulders and back
            loc, nor, idx, dist = bvh_b.ray_cast(Vector((x, y, zz + 0.05)), Vector((0, 0, -1)))
            if loc is not None:
                zz = min(zz, loc.z + 0.004 + 0.003 * (pi_ - 5))
        verts.append((x, y, zz))
for si in range(NST - 1):
    for pi_ in range(len(PROF) - 1):
        a = si * len(PROF) + pi_
        faces.append((a, a + len(PROF), a + len(PROF) + 1, a + 1))
collar = to_object("Collar", np.array(verts), faces, coll, fab)
solidify(collar, 0.004, offset=0.0)
print("V2BZ collar: %d stations, neckline z %.3f..%.3f" % (NST, z0f.min(), z0f.max()))

# ---------------------------------------------------------------- buttons
def surface_point(origin, direction, bv=None):
    bv = bv or bvh_b
    loc, nor, idx, dist = bv.ray_cast(Vector(origin), Vector(direction))
    return (np.array(loc), np.array(nor)) if loc is not None else (None, None)


buttons = []
for k, zz in enumerate((1.08, 0.985)):
    p, n = surface_point((0.0, -0.6, zz), (0, 1, 0))
    if p is not None:
        buttons.append(button(coll, "Button_front_%d" % k, p + n * 0.0035, n, 0.0095, 0.0075, btn_mat))
for sgn in (1, -1):
    S, El, Wr = ARM[sgn]
    df = forearm_dir(sgn)
    out_dir = np.array([sgn, 0, 0.0])
    out_dir = out_dir - (out_dir @ df) * df
    out_dir /= np.linalg.norm(out_dir)
    for k in range(3):
        c = El + df * (SLEEVE_END[sgn] - 0.022 - 0.0175 * k)
        p, n = surface_point(c + out_dir * 0.15, -out_dir)
        if p is not None:
            buttons.append(button(coll, "Button_cuff_%s_%d" % ("L" if sgn > 0 else "R", k), p + n * 0.0028, n, 0.0070, 0.0060, btn_mat))
print("V2BZ buttons:", len(buttons))

# ---------------------------------------------------------------- pockets (patches projected onto the shell)
def patch(name, centre_xz, w, h, angle, round_bottom, offset, thick, nu=22, nv=8, notch=0.0):
    verts, faces = [], []
    ca, sa = math.cos(angle), math.sin(angle)
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = -w / 2 + w * i / nu, -h / 2 + h * j / nv
            if round_bottom > 0:
                cxr, czr = (w / 2 - round_bottom), (-h / 2 + round_bottom)
                for sx in (1, -1):
                    qx, qz = u - sx * cxr, v - czr
                    if qx * sx > 0 and qz < 0:
                        L = math.hypot(qx, qz)
                        if L > round_bottom:
                            u, v = sx * cxr + qx / L * round_bottom, czr + qz / L * round_bottom
            x, zz = centre_xz[0] + u * ca - v * sa, centre_xz[1] + u * sa + v * ca
            loc, nor, idx, dist = bvh_b.ray_cast(Vector((x, -0.7, zz)), Vector((0, 1, 0)))
            if loc is None:
                loc, nor, idx, dist = bvh_b.find_nearest(Vector((x, -0.12, zz)))
            p = np.array(loc) + np.array(nor) * offset
            verts.append(p)
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    ob = to_object(name, np.array(verts), faces, coll, fab)
    solidify(ob, thick, offset=-1.0)
    return ob


pockets = [patch("Pocket_welt", (0.092, 1.245), 0.100, 0.016, math.radians(7), 0.0, 0.0018, 0.0022, nu=24, nv=3)]
for sgn, nm in ((1, "L"), (-1, "R")):
    pockets.append(patch("Pocket_flap_" + nm, (sgn * 0.104, 0.915), 0.128, 0.050, math.radians(-4) * sgn, 0.010, 0.0045, 0.0040, nu=26, nv=8))
print("V2BZ pockets:", [p.name for p in pockets])

for o in coll.objects:
    if o.type == "MESH" and not o.name.startswith("Button"):
        Pv = np.array([v.co[:] for v in o.data.vertices])
        L = max(np.linalg.norm(Pv[e.vertices[0]] - Pv[e.vertices[1]]) for e in o.data.edges)
        print("V2BZ %-14s verts %6d longest edge %.3f m" % (o.name, len(Pv), L))
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2BZ saved", E["OUT_BLEND"])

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
    for view, yaw, dist, ctr, lens in (("front", 0, 4.9, centre, 85), ("three_q", 35, 4.9, centre, 85), ("side", 90, 4.9, centre, 85), ("torso", 0, 2.6, Vector((0, 0, 1.22)), 85), ("torso_q", 30, 2.2, Vector((0, 0, 1.25)), 85)):
        pivot.rotation_euler = (0, 0, math.radians(yaw))
        cam.data.lens = lens
        cam.location = ctr + Vector((0, -dist, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
        bpy.context.view_layer.update()
        studio_v2(cam, ctr, floor_z=0.0, key_scale=0.35)
        sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "blz"), view))
        bpy.ops.render.render(write_still=True)
