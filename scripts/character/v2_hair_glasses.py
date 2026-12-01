"""v2 stage 4b (headless Blender): curly hair (Cycles Curves) and black acetate glasses on the new head. The hair/glasses generators are the ones used for the first
character (hl_hair_glasses_v02.py), re-targeted from the FaceBuilder head (mesh units) to the new head (metres): roots grow on the new scalp above a hairline height
measured on the front photo, the glasses sit relative to the eye globes and the nose bridge of the new head.
env: IN_BLEND (v2_body_eyes), OUT_BLEND, OUT_DIR, TAG, SAMPLES, RES, HAIRLINE_MM (mm above the eye line, default 72), GUIDES, CHILDREN
"""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
head = bpy.data.objects["Body"]
S = 1.0
u = lambda mm: mm * 1e-3                               # metres
rng = np.random.default_rng(11)
bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
head.data.calc_loop_triangles()
Vall = np.array([v.co[:] for v in head.data.vertices])
tri_all = np.array([t.vertices[:] for t in head.data.loop_triangles])
EYE_C = {k: bpy.data.objects["Eye_" + k].location.copy() for k in ("R", "L")}
z_e = float((EYE_C["R"].z + EYE_C["L"].z) / 2)
keep = Vall[tri_all].mean(axis=1)[:, 2] > z_e - u(160)
tri = tri_all[keep]
V = Vall
meta = {"globe_C": {k: list(v) for k, v in EYE_C.items()}, "eye_radius_units": 0.012}
fwd_head = Vector((0, -1, 0))


def ear_centres():
    """Outermost vertices in the ear band on each side: x>0 is the person's left (L eye at +x)."""
    band = np.flatnonzero((np.abs(V[:, 2] - (z_e - u(5))) < u(40)) & (V[:, 2] > z_e - u(60)))
    out = {}
    for sgn in (1, -1):
        side_idx = band[np.sign(V[band, 0]) == sgn]
        out[sgn] = V[side_idx[np.argsort(-np.abs(V[side_idx, 0]))[:60]]].mean(axis=0)
    return out


EAR = ear_centres()
print("V2HG ear centres (mm from eye line z):", {k: [round(float(c) * 1000, 1) for c in (v[0], v[1], v[2] - z_e)] for k, v in EAR.items()})


def hairline_z():
    return z_e + u(float(E.get("HAIRLINE_MM", 72)))


# ----------------------------------------------------------------- hair
def curves_object(name, strands, radii, material):
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([len(s) for s in strands])
    hc.points.foreach_set("position", np.concatenate(strands).astype(np.float32).ravel())
    hc.points.foreach_set("radius", np.concatenate(radii).astype(np.float32))
    hc.surface = head
    hc.materials.append(material)
    ob = bpy.data.objects.new(name, hc)
    sc.collection.objects.link(ob)
    return ob


def hair_mat(name, rough=0.42, color=(0.004, 0.0037, 0.0037, 1)):
    m, nt, out = fresh_material(name)
    h = N(nt, "ShaderNodeBsdfHairPrincipled", parametrization="COLOR")
    setin(h, "Color", color)
    setin(h, "Roughness", rough)
    setin(h, "Radial Roughness", 0.30)
    setin(h, "Coat", 0.0)
    setin(h, "Random Roughness", 0.15)
    nt.links.new(h.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_hair():
    head_c = V[(V[:, 2] > z_e - u(30)) & (V[:, 2] < z_e + u(100))][:, :2].mean(axis=0)
    z_front = hairline_z()
    az_knots = [0.0, 0.55, 1.0, 1.45, 1.9, 2.4, 3.14]
    z_knots = [z_front, z_front - u(8), z_e + u(50), z_e + u(12), z_e - u(20), z_e - u(55), z_e - u(60)]
    tri_c = V[tri].mean(axis=1)
    fn_ = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
    area = np.linalg.norm(fn_, axis=1) / 2
    nrm_ = fn_ / np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-12)
    az = np.arctan2(np.abs(tri_c[:, 0] - head_c[0]), -(tri_c[:, 1] - head_c[1]))
    in_region = (tri_c[:, 2] > np.interp(az, az_knots, z_knots)) & (tri_c[:, 2] > z_e - u(70)) & (nrm_[:, 2] > -0.3)
    ids = np.flatnonzero(in_region)
    prob = area[ids] / area[ids].sum()
    n_guides, n_children = int(E.get("GUIDES", 1700)), int(E.get("CHILDREN", 8))
    pick = rng.choice(ids, size=n_guides, p=prob)
    r1, r2 = rng.uniform(size=n_guides), rng.uniform(size=n_guides)
    flip = r1 + r2 > 1
    r1, r2 = np.where(flip, 1 - r1, r1), np.where(flip, 1 - r2, r2)
    A, Bv, Cv = V[tri[pick, 0]], V[tri[pick, 1]], V[tri[pick, 2]]
    roots = A + (Bv - A) * r1[:, None] + (Cv - A) * r2[:, None]
    normals = nrm_[pick]
    up = np.array([0, 0, 1.0])
    ear_cs = [EAR[1], EAR[-1]]
    stp = u(1.6)
    strands, radii = [], []
    for gi in range(n_guides):
        p0, n0 = roots[gi], normals[gi]
        if min(np.linalg.norm(p0 - ec) for ec in ear_cs) < u(30):
            continue
        zr = p0[2]
        azg = np.arctan2(abs(p0[0] - head_c[0]), -(p0[1] - head_c[1]))
        top = float(np.clip((zr - (z_e + u(60))) / u(50), 0, 1))
        fringe = (azg < 0.6) and (zr > z_e + u(60))
        side = float(np.clip(1.0 - top, 0, 1))
        L_c = u(22 + 13 * top + (4 if azg > 1.9 else 0)) if not fringe else u(36)
        L_c *= rng.uniform(0.85, 1.15)
        down_t = -up + n0 * (up @ n0)
        down_t /= np.linalg.norm(down_t) + 1e-9
        fwd = np.array([0, -1.0, 0])
        d0 = n0 * (0.25 + 0.65 * top) + down_t * (0.75 * side)
        if fringe:
            d0 = n0 * 0.6 + fwd * 0.3 + up * 0.25
        d0 /= np.linalg.norm(d0)
        r_h, lam, ph = u(rng.uniform(3.2, 6.4)), u(rng.uniform(14, 22)), rng.uniform(0, 6.28)
        n_pts = int(L_c / stp) + 1
        c_pts, d = [p0.copy()], d0.copy()
        for k in range(1, n_pts):
            d = d + np.array([0, 0, -1.0]) * (2.2 + 2.0 * top) * (0.35 if fringe else 1.0) * stp + rng.normal(0, 0.012, 3)
            d /= np.linalg.norm(d)
            c_pts.append(c_pts[-1] + d * stp)
        c_pts = np.array(c_pts)
        tan = np.gradient(c_pts, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
        ref = np.where(np.abs(tan[:, 2:3]) < 0.9, up, np.array([1.0, 0, 0]))
        uu = np.cross(tan, ref)
        uu /= np.linalg.norm(uu, axis=1, keepdims=True) + 1e-12
        vv = np.cross(tan, uu)
        s = np.arange(n_pts) * stp
        env = np.minimum(1.0, s / u(7))
        ang = 2 * math.pi * s / lam + ph
        curl = r_h * ((np.cos(ang) - np.cos(ph)) * env)[:, None] * uu + r_h * ((np.sin(ang) - np.sin(ph)) * env)[:, None] * vv
        r_b, lam_b, ph_b = u(rng.uniform(5, 9)) * (0.4 + top), u(rng.uniform(50, 85)), rng.uniform(0, 6.28)
        env_b = np.minimum(1.0, s / u(20))
        ang_b = 2 * math.pi * s / lam_b + ph_b
        wave = r_b * ((np.cos(ang_b) - np.cos(ph_b)) * env_b)[:, None] * uu + r_b * ((np.sin(ang_b) - np.sin(ph_b)) * env_b)[:, None] * vv
        guide = c_pts + curl + wave
        cut = n_pts
        for ec in ear_cs:
            near = np.flatnonzero(np.linalg.norm(guide - ec, axis=1) < u(17))
            if len(near):
                cut = min(cut, max(int(near[0]), 3))
        for ci in range(n_children + 1):
            if ci == 0:
                off_v, root_shift = np.zeros(3), np.zeros(3)
            else:
                a, rr = rng.uniform(0, 6.28), u(rng.uniform(1.2, 4.5))
                tu = np.cross(n0, up if abs(n0[2]) < 0.9 else np.array([1.0, 0, 0]))
                tu /= np.linalg.norm(tu)
                tv = np.cross(n0, tu)
                off_v = (np.cos(a) * tu + np.sin(a) * tv) * rr
                loc, nor, idx, dd = bvh.find_nearest(Vector(p0 + off_v))
                root_shift = np.array(loc) - p0
            frac = (s / max(s[-1], 1e-9))[:, None]
            kid = guide + root_shift + off_v * frac * 0.35 * (1 if ci else 0)
            kid = kid + rng.normal(0, u(0.18), kid.shape) * frac
            keep = min(int(n_pts * (1.0 if ci == 0 else rng.uniform(0.8, 1.0))), cut)
            strands.append(kid[:keep])
            radii.append(np.linspace(u(0.30), u(0.11), keep))
    ob = curves_object("Hair", strands, radii, hair_mat("hair_mat"))
    print("hair strands:", len(strands))
    return ob


# ----------------------------------------------------------------- glasses
def build_glasses():
    coll = bpy.data.collections.new("Glasses")
    sc.collection.children.link(coll)
    frame_mat = solid_material("frame_black", (0.008, 0.008, 0.009, 1), rough=0.36, spec=0.5, coat=0.0)
    lens_mat = glass_material("lens", ior=1.5)
    cornea_y = float(EYE_C["R"].y) - u(13.3)
    loc, _, _, _ = bvh.ray_cast(Vector((0, -5.0, z_e - u(4))), Vector((0, 1, 0)))
    y_bridge = loc.y if loc is not None else cornea_y - u(8)
    y_front = min(cornea_y - u(10.0), y_bridge - u(3.0))   # in front of the bridge pads, at least 10 mm clear of the cornea (lashes)
    print("glasses plane: bridge y %.1f mm, cornea y %.1f mm, chosen %.1f mm (relative, forward is negative)" % (y_bridge * S * 1000, cornea_y * S * 1000, y_front * S * 1000))
    cx = u(35.5)                                          # lens centres 71 mm apart (pupils are 63.5 mm apart)
    cz = z_e + u(2.0)
    in_w, in_h = u(53.0), u(34.5)
    t_side, t_bot, t_top, depth, EXP = u(3.2), u(2.8), u(5.0), u(4.5), 2.6

    def se(th, rx, rz):
        c_, s_ = math.cos(th), math.sin(th)
        return rx * math.copysign(abs(c_) ** (2 / EXP), c_), rz * math.copysign(abs(s_) ** (2 / EXP), s_)

    def add(name, b, mat, smooth=True):
        me = bpy.data.meshes.new(name)
        b.to_mesh(me)
        b.free()
        for p in me.polygons:
            p.use_smooth = smooth
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob

    def tube(b, pts, ra, rb, n=10):
        pts = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(pts):
            tv = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            ref = Vector((0, 0, 1)) if abs(tv.z) < 0.9 else Vector((1, 0, 0))
            a_ax = tv.cross(ref).normalized()
            b_ax = tv.cross(a_ax).normalized()
            rings.append([b.verts.new(p + a_ax * ra * math.cos(2 * math.pi * k / n) + b_ax * rb * math.sin(2 * math.pi * k / n)) for k in range(n)])
        for i in range(len(rings) - 1):
            for k in range(n):
                b.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))

    n = 96
    for side, sgn in (("L", 1), ("R", -1)):
        ctr = Vector((sgn * cx, y_front, cz))
        b = bmesh.new()
        ring_fi, ring_fo, ring_bi, ring_bo = [], [], [], []
        for i in range(n):
            th = 2 * math.pi * i / n
            ix, iz = se(th, in_w / 2, in_h / 2)
            t = t_side * abs(math.cos(th)) + (t_top if math.sin(th) > 0 else t_bot) * abs(math.sin(th))   # thicker on top (browline)
            ox, oz = se(th, in_w / 2 + t, in_h / 2 + t)
            ring_fi.append(b.verts.new(ctr + Vector((ix, 0, iz))))
            ring_fo.append(b.verts.new(ctr + Vector((ox, -u(0.3), oz))))
            ring_bi.append(b.verts.new(ctr + Vector((ix, depth, iz))))
            ring_bo.append(b.verts.new(ctr + Vector((ox, depth, oz))))
        for i in range(n):
            j = (i + 1) % n
            for r0, r1 in ((ring_fi, ring_fo), (ring_fo, ring_bo), (ring_bo, ring_bi), (ring_bi, ring_fi)):
                b.faces.new((r0[i], r0[j], r1[j], r1[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        rim = add("Rim_" + side, b, frame_mat)
        bev = rim.modifiers.new("bevel", "BEVEL")
        bev.width, bev.segments, bev.limit_method = u(0.5), 2, "ANGLE"
        b = bmesh.new()
        disc = [b.verts.new(ctr + Vector((se(2 * math.pi * k / 64, in_w / 2 + u(0.2), in_h / 2 + u(0.2))[0], depth * 0.5,
                                          se(2 * math.pi * k / 64, in_w / 2 + u(0.2), in_h / 2 + u(0.2))[1]))) for k in range(64)]
        b.faces.new(disc)
        add("Lens_" + side, b, lens_mat)
        # temple arm: straight back along the side of the head to just above the ear, then a downward hook behind it
        x_out = sgn * (cx + in_w / 2 + t_side)
        z_arm = cz + in_h * 0.28
        y_ear = float(EAR[sgn][1])
        ys = [y_front + depth * 0.5, y_front + u(45), (y_front + y_ear) / 2, y_ear + u(8)]
        pts = []
        for y in ys:
            origin = Vector((sgn * 5.0, y, z_arm))
            loc, nor, idx, dist = bvh.ray_cast(origin, Vector((-sgn, 0, 0)))
            x_surf = loc.x if loc is not None else sgn * u(70)
            pts.append((max(abs(x_out), abs(x_surf) + u(2.5)) * sgn if y > y_front + u(10) else x_out, y, z_arm))
        pts.append((pts[-1][0], pts[-1][1] + u(22), z_arm - u(20)))
        b = bmesh.new()
        tube(b, pts, u(1.5), u(2.6))
        add("Temple_" + side, b, frame_mat)
    b = bmesh.new()
    tube(b, [(-cx + in_w / 2 + t_side, y_front, cz + in_h * 0.22), (0, y_front - u(2.5), cz + in_h * 0.28), (cx - in_w / 2 - t_side, y_front, cz + in_h * 0.22)], u(2.0), u(1.8))
    add("Bridge", b, frame_mat)
    return coll

build_hair()
build_glasses()
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2HG saved", E["OUT_BLEND"])

# review renders in the bright studio
setup_cycles(int(E.get("SAMPLES", 64)))
sc.render.resolution_x = sc.render.resolution_y = int(E.get("RES", 800))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.lens = 85
sc.camera = cam
os.makedirs(E["OUT_DIR"], exist_ok=True)
for n in ("FBHead", "fbCamera"):
    if n in bpy.data.objects:
        bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = True
chin_z = 1.5073
head_c = Vector((0.0, -0.05, chin_z + 0.085))
pivot = bpy.data.objects.new("turntable", None)
sc.collection.objects.link(pivot)
for o in bpy.data.objects:
    if o.type in {"MESH", "CURVES"} and o.name not in ("studio_sweep",) and o.parent is None:
        o.parent = pivot
for view, yaw, dist in (("front", 0, 1.1), ("three_q", 38, 1.1), ("profile", 90, 1.1), ("back", 180, 1.3)):
    pivot.rotation_euler = (0, 0, math.radians(yaw))
    cr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ head_c
    cam.location = cr + Vector((0, -dist, 0.0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    studio_v2(cam, cr, floor_z=0.0, key_scale=float(E.get("KEY", 0.4)))
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "hair"), view))
    bpy.ops.render.render(write_still=True)
