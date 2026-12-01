"""Headless Blender: formal outfit modelled from the body surface and skinned to the same rig.

Slate-grey blazer (open V-front, notch lapels, buttons, pocket flaps, breast welt, lapel pin), light-blue shirt with collar and cuffs, black
trousers with belt, black leather shoes with soles, silver wristwatch (left wrist). Shells are cut from the MPFB body faces (so they inherit
its skin weights), pushed out along smoothed normals, then solidified. The FaceBuilder neck is narrowed to a real neck and the bowl cut off
below the collar. env: IN_BLEND (v03a), OUT_BLEND, RENDER_DIR, SAMPLES
"""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())

E = os.environ
IN, OUT, RENDER_DIR = E["IN_BLEND"], E["OUT_BLEND"], E.get("RENDER_DIR", "")
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
OBJ = bpy.data.objects
body, rig, head = OBJ["Body"], OBJ["Armature"], OBJ["FBHead"]
gnames = {vg.index: vg.name for vg in body.vertex_groups}
group_order = [vg.name for vg in body.vertex_groups]

bm0 = bmesh.new()
bm0.from_mesh(body.data)
bm0.verts.ensure_lookup_table()
bm0.normal_update()
dl0 = bm0.verts.layers.deform.verify()


def vclass(v):
    acc = dict(torso=0.0, arm=0.0, hand=0.0, leg=0.0, foot=0.0, neck=0.0)
    for gi, w in v[dl0].items():
        n = gnames[gi]
        if n.startswith(("spine", "clavicle", "shoulder01", "breast", "root")):
            acc["torso"] += w
        elif n.startswith(("upperarm", "lowerarm")):
            acc["arm"] += w
        elif n.startswith(("wrist", "finger", "metacarpal")):
            acc["hand"] += w
        elif n.startswith(("pelvis", "upperleg", "lowerleg")):
            acc["leg"] += w
        elif n.startswith(("foot", "toe")):
            acc["foot"] += w
        elif n.startswith(("neck", "head")):
            acc["neck"] += w
    return max(acc, key=acc.get) if sum(acc.values()) > 0 else "torso"


VC = {v.index: vclass(v) for v in bm0.verts}
print("class counts:", {c: list(VC.values()).count(c) for c in set(VC.values())})

# ------------------------------------------------------------------ materials
def fabric(name, color, rough=0.75, sheen=0.4, weave=1500.0, bump=0.12, kind="twill"):
    m, nt, out = fresh_material(name)
    b = N(nt, "ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = color
    setin(b, "Roughness", rough)
    setin(b, "Sheen Weight", sheen)
    setin(b, "Sheen Roughness", 0.5)
    tc = N(nt, "ShaderNodeTexCoord")
    if kind == "twill":
        w = N(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="DIAGONAL")
        w.inputs["Scale"].default_value = weave
        w.inputs["Distortion"].default_value = 1.5
        w.inputs["Detail"].default_value = 2
    else:
        w = N(nt, "ShaderNodeTexChecker")
        w.inputs["Scale"].default_value = weave
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    bump_n = N(nt, "ShaderNodeBump")
    bump_n.inputs["Strength"].default_value = bump
    bump_n.inputs["Distance"].default_value = 0.0006
    nt.links.new(w.outputs[0] if kind == "twill" else w.outputs["Fac"], bump_n.inputs["Height"])
    nt.links.new(bump_n.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


mats = dict(
    blazer=fabric("blazer_slate", (0.098, 0.133, 0.122, 1), rough=0.78, sheen=0.5, weave=1100, bump=0.18),
    shirt=fabric("shirt_lightblue", (0.38, 0.46, 0.74, 1), rough=0.62, sheen=0.3, weave=2600, bump=0.10, kind="checker"),
    trousers=fabric("trousers_black", (0.010, 0.010, 0.011, 1), rough=0.82, sheen=0.2, weave=1300, bump=0.15),
    leather=solid_material("leather_black", (0.006, 0.006, 0.007, 1), rough=0.30, spec=0.6, coat=0.6),
    sole=solid_material("sole_brown", (0.025, 0.014, 0.009, 1), rough=0.65),
    steel=solid_material("steel_silver", (0.78, 0.78, 0.80, 1), rough=0.22, metal=1.0),
    dial=solid_material("watch_dial", (0.02, 0.025, 0.03, 1), rough=0.3, spec=0.6),
    button=solid_material("button_black", (0.008, 0.008, 0.009, 1), rough=0.35, spec=0.6),
    pin=solid_material("lapel_pin", (0.015, 0.015, 0.018, 1), rough=0.3, metal=0.6),
    glass=glass_material("watch_glass", ior=1.5),
)

parts = []                                              # every clothing object, skinned at the end


def new_object(name, bm, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    for gname in group_order:
        ob.vertex_groups.new(name=gname)
    parts.append(ob)
    return ob


def write_weights_from_bmesh(ob, bm):
    """bm still carries the body deform layer: copy its weights to the object's vertex groups."""
    dl = bm.verts.layers.deform.active
    for v in bm.verts:
        for gi, w in v[dl].items():
            ob.vertex_groups[gi].add([v.index], w, "REPLACE")


def shell(name, pred, offset, mat, smooth_iters=3, thickness=0.003, keep_bm=False, face_filter=None, cuts=()):
    """Cut a clothing shell from the body. Smoothing and normals are computed on the intact body (no boundary artefacts), the shell is pushed
    out along those normals, faces outside the selection are deleted, and each (point, normal) in `cuts` clips the shell to the plane's normal side."""
    bm = bm0.copy()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    sel = [v for v in bm.verts if pred(v)]
    for _ in range(smooth_iters):
        bmesh.ops.smooth_vert(bm, verts=sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    shifts = {v: v.normal * (offset(v) if callable(offset) else offset) for v in sel}
    for v, d in shifts.items():
        v.co += d
    selset = set(sel)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in selset for v in f.verts)], context="FACES")
    for co, no in cuts:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_inner=True, clear_outer=False)
    bm.normal_update()
    if face_filter is not None:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if face_filter(f)], context="FACES")
    return bm


def finish_shell(name, bm, mat, thickness=0.003):
    ob = new_object(name, bm, mat)
    write_weights_from_bmesh(ob, bm) if False else None
    return ob


def solidify_apply(ob, thickness, offset=-1.0):
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness, mod.offset, mod.use_rim = thickness, offset, True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    for p in me.polygons:
        p.use_smooth = True


def shell_object(name, pred, offset, mat, thickness=0.003, smooth_iters=3, face_filter=None, cuts=()):
    bm = shell(name, pred, offset, mat, smooth_iters=smooth_iters, face_filter=face_filter, cuts=cuts)
    me = bpy.data.meshes.new(name)
    dl = bm.verts.layers.deform.active
    weights = [{gi: w for gi, w in v[dl].items()} for v in bm.verts]
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    for gname in group_order:
        ob.vertex_groups.new(name=gname)
    for i, wd in enumerate(weights):
        for gi, w in wd.items():
            ob.vertex_groups[gi].add([i], w, "REPLACE")
    solidify_apply(ob, thickness)
    parts.append(ob)
    return ob


# ------------------------------------------------------------------ neck: narrow the FaceBuilder neck, cut the bowl under the collar
ztop = max(v.co.z for v in bm0.verts)
nb = [v.co for v in bm0.verts if v.co.z > ztop - 0.006]                 # top ring of the body = neck cross-section
ncx = (max(c.x for c in nb) - min(c.x for c in nb)) / 2
ncy = (max(c.y for c in nb) - min(c.y for c in nb)) / 2
ny = sum(c.y for c in nb) / len(nb)
print("MPFB neck top ring (z>%.3f): half-width %.1f mm, half-depth %.1f mm, centre y %.1f mm (%d verts)" % (ztop - 0.006, ncx * 1000, ncy * 1000, ny * 1000, len(nb)))
rx, ry = ncx + 0.003, ncy + 0.004
hv = np.array([v.co[:] for v in head.data.vertices])
front = (hv[:, 1] < -0.09) & (np.abs(hv[:, 0]) < 0.03)
chin_z = float(hv[front][:, 2].min())
z0, z1 = chin_z - 0.004, chin_z - 0.050
print("chin z %.4f; neck squeeze from %.4f to %.4f; target radii %.1f x %.1f mm" % (chin_z, z0, z1, rx * 1000, ry * 1000))
bmh = bmesh.new()
bmh.from_mesh(head.data)
for v in bmh.verts:
    if v.co.z < z0:
        f = min(1.0, (z0 - v.co.z) / (z0 - z1))
        f = f * f * (3 - 2 * f)
        dx, dy = v.co.x, v.co.y - ny
        r = math.hypot(dx / rx, dy / ry)
        if r > 1.0:
            k = 1.0 + (1.0 / r - 1.0) * f
            v.co.x, v.co.y = dx * k, ny + dy * k
bmesh.ops.delete(bmh, geom=[v for v in bmh.verts if v.co.z < 1.40], context="VERTS")
bmh.to_mesh(head.data)
bmh.free()
head.data.update()


# ------------------------------------------------------------------ head skin: fade the photo albedo into the body skin colour below the jaw
hm = head.data.materials[0]
nt = hm.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
img_node = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
tc_node = next(n for n in nt.nodes if n.type == "TEX_COORD")
body_col = body.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value if "Principled BSDF" in body.data.materials[0].node_tree.nodes else None
body_bsdf = next(n for n in body.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
flat = tuple(body_bsdf.inputs["Base Color"].default_value)
sepz = N(nt, "ShaderNodeSeparateXYZ")
nt.links.new(tc_node.outputs["Object"], sepz.inputs[0])
ramp = N(nt, "ShaderNodeMapRange")
ramp.clamp = True
ramp.inputs["From Min"].default_value = chin_z - 0.030          # fully body skin here
ramp.inputs["From Max"].default_value = chin_z - 0.004          # fully photo albedo here
ramp.inputs["To Min"].default_value = 1.0
ramp.inputs["To Max"].default_value = 0.0
nt.links.new(sepz.outputs["Z"], ramp.inputs["Value"])
mixc = N(nt, "ShaderNodeMix", data_type="RGBA")
mixc.inputs["B"].default_value = flat
nt.links.new(ramp.outputs["Result"], mixc.inputs["Factor"])
nt.links.new(img_node.outputs["Color"], mixc.inputs["A"])
nt.links.new(mixc.outputs["Result"], bsdf.inputs["Base Color"])

# ------------------------------------------------------------------ blazer
def wopen(z):
    return float(np.interp(z, [1.10, 1.20, 1.32, 1.40, 1.50], [0.0, 0.045, 0.085, 0.082, 0.074]))


def v_open(f):
    c = f.calc_center_median()
    return c.z > 1.10 and f.normal.y < -0.2 and abs(c.x) < wopen(c.z)


def wrist_cut(back):
    cuts = []
    for side in ("L", "R"):
        wb, lb = rig.data.bones["wrist." + side], rig.data.bones["lowerarm02." + side]
        ax = (wb.head_local - lb.head_local).normalized()
        cuts.append((wb.head_local - ax * back, -ax))        # keep the elbow side
    return cuts


upper = lambda v: VC[v.index] not in ("hand", "foot") and 0.80 < v.co.z < 1.52 and (VC[v.index] != "leg" or abs(v.co.x) < 0.2)
blazer = shell_object("Blazer", upper, lambda v: 0.014 if VC[v.index] != "arm" else 0.011, mats["blazer"], thickness=0.004,
                      cuts=[(Vector((0, 0, 0.84)), Vector((0, 0, 1))), (Vector((0, 0, 1.497)), Vector((0, 0, -1)))] + wrist_cut(0.022))
shirt = shell_object("Shirt", lambda v: VC[v.index] not in ("hand", "foot", "leg") and 0.88 < v.co.z < 1.52, 0.0055, mats["shirt"], thickness=0.002,
                     cuts=[(Vector((0, 0, 0.92)), Vector((0, 0, 1))), (Vector((0, 0, 1.497)), Vector((0, 0, -1)))] + wrist_cut(0.014))
trousers = shell_object("Trousers", lambda v: VC[v.index] not in ("hand", "arm") and 0.07 < v.co.z < 1.06 and abs(v.co.x) < 0.35, (lambda v: float(np.interp(v.co.z, [0.09, 0.50, 0.85, 1.0, 1.06], [0.014, 0.019, 0.020, 0.010, 0.010]))), mats["trousers"], thickness=0.003, smooth_iters=7,
                        cuts=[(Vector((0, 0, 1.03)), Vector((0, 0, -1))), (Vector((0, 0, 0.088)), Vector((0, 0, 1)))])
print("parts so far:", [(o.name, len(o.data.vertices)) for o in parts])
bpy.context.view_layer.update()

# ------------------------------------------------------------------ helpers for attached pieces
kd = KDTree(len(bm0.verts))
for v in bm0.verts:
    kd.insert(v.co, v.index)
kd.balance()


def skin_nearest(ob):
    """Weights of the nearest body vertices (4 neighbours, distance weighted) for pieces that are not cut from the body."""
    wl = {i: dict() for i in range(len(ob.data.vertices))}
    for i, v in enumerate(ob.data.vertices):
        co = ob.matrix_world @ v.co
        for _c, idx, dist in kd.find_n(co, 4):
            w = 1.0 / (dist + 1e-4)
            for gi, wt in bm0.verts[idx][dl0].items():
                wl[i][gi] = wl[i].get(gi, 0.0) + wt * w
        top = sorted(wl[i].items(), key=lambda kv: -kv[1])[:4]
        tot = sum(w for _g, w in top) or 1.0
        for gi, w in top:
            ob.vertex_groups[gi].add([i], w / tot, "REPLACE")


def mesh_object(name, bm, mat, smooth=True):
    return new_object(name, bm, mat, smooth)


def box(bm, centre, size, rot=None):
    mat = Matrix.Translation(centre) @ (rot.to_4x4() if rot is not None else Matrix.Identity(4)) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def cylinder(bm, centre, radius, depth, axis=(0, 0, 1), segs=24):
    z = Vector(axis).normalized()
    rot = z.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth, matrix=Matrix.Translation(centre) @ rot)


def front_y(x, z):
    """y of the blazer's outer front surface at (x, z): ray from in front onto the blazer shell."""
    dg = bpy.context.evaluated_depsgraph_get()
    ok, loc, nor, idx, ob_, mw = sc.ray_cast(dg, Vector((x, -2.0, z)), Vector((0, 1, 0)), distance=4.0)
    return (loc.y, nor) if ok else (None, None)


# ------------------------------------------------------------------ shirt panel, lapels, buttons, pockets, pin: patches projected onto the closed blazer
bpy.context.view_layer.update()


def surface_patch(name, poly_xz, offset, thickness, mat, subdiv=2):
    """Flat polygon in front of the torso (x, z), subdivided, projected along y onto the blazer, then solidified outward."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, -0.5, z)) for x, z in poly_xz]
    f = bm.faces.new(vs)
    if f.normal.y > 0:                                   # outward is -y; the solidify must grow away from the blazer
        bmesh.ops.reverse_faces(bm, faces=[f])
    bmesh.ops.triangulate(bm, faces=[f])
    for _ in range(subdiv):
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    ob = new_object(name, bm, mat)
    sw = ob.modifiers.new("wrap", "SHRINKWRAP")
    sw.target, sw.wrap_method, sw.use_project_y, sw.use_negative_direction, sw.use_positive_direction = blazer, "PROJECT", True, False, True
    sw.offset = offset
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness, sol.offset = thickness, 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    for p_ in me.polygons:
        p_.use_smooth = True
    skin_nearest(ob)
    return ob


lapel_zs = np.linspace(1.445, 1.10, 16)
lw_z = lambda z: float(np.interp(z, [1.10, 1.20, 1.30, 1.38, 1.42, 1.445], [0.0, 0.040, 0.062, 0.075, 0.080, 0.060]))
# shirt front panel (the V between the lapels)
left_edge = [(-wopen(z), z) for z in lapel_zs[::-1]]
right_edge = [(wopen(z), z) for z in lapel_zs]
surface_patch("ShirtPanel", right_edge + left_edge, 0.0030, 0.002, mats["shirt"])
for sgn, side in ((1, "L"), (-1, "R")):
    inner = [(sgn * (wopen(z) - 0.008), z) for z in lapel_zs]
    outer = [(sgn * (wopen(z) + lw_z(z)), z) for z in lapel_zs[::-1]]
    surface_patch("Lapel_" + side, inner + outer + [(sgn * 0.112, 1.446)], 0.0055, 0.0045, mats["blazer"])

for zb in (1.085, 0.985):                                # two-button front
    y, nor = front_y(0.0, zb)
    if y is not None:
        bm = bmesh.new()
        cylinder(bm, Vector((0.0, y - 0.0015, zb)), 0.0095, 0.005, axis=(0, 1, 0))
        skin_nearest(mesh_object("Button_%d" % int(zb * 1000), bm, mats["button"]))
for z_sb in (1.38, 1.30, 1.22):                          # shirt placket buttons inside the V
    y, nor = front_y(0.0, z_sb)
    if y is not None:
        bm = bmesh.new()
        cylinder(bm, Vector((0.0, y - 0.0035, z_sb)), 0.0045, 0.0025, axis=(0, 1, 0), segs=16)
        skin_nearest(mesh_object("ShirtButton_%d" % int(z_sb * 100), bm, mats["button"]))
for sgn, side in ((1, "L"), (-1, "R")):                  # hip pocket flaps (slightly raked)
    cxp, czp = sgn * 0.105, 0.905
    poly = [(cxp - 0.046, czp + 0.021 - 0.003 * sgn), (cxp + 0.046, czp + 0.021 + 0.003 * sgn), (cxp + 0.046, czp - 0.021 + 0.003 * sgn), (cxp - 0.046, czp - 0.021 - 0.003 * sgn)]
    surface_patch("PocketFlap_" + side, poly, 0.0045, 0.004, mats["blazer"], subdiv=1)
surface_patch("BreastWelt", [(0.062, 1.246), (0.142, 1.254), (0.142, 1.234), (0.062, 1.226)], 0.0040, 0.003, mats["blazer"], subdiv=1)
y, nor = front_y(0.128, 1.36)                            # small dark lapel pin as in the photographs
if y is not None:
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.0055, matrix=Matrix.Translation(Vector((0.128, y - 0.011, 1.36))) @ Matrix.Diagonal((1, 0.5, 1, 1)))
    skin_nearest(mesh_object("LapelPin", bm, mats["pin"]))

# ------------------------------------------------------------------ shirt collar and cuffs
n_seg, zc0, zc1 = 48, 1.455, 1.505
cx_, cy_ = rx + 0.006, ry + 0.006
bm = bmesh.new()
rows = []
for zr, k in ((zc0, 1.0), (zc1, 1.09)):
    rows.append([bm.verts.new((cx_ * k * math.cos(2 * math.pi * i / n_seg), ny + cy_ * k * math.sin(2 * math.pi * i / n_seg) * 1.0, zr)) for i in range(n_seg)])
for i in range(n_seg):
    j = (i + 1) % n_seg
    c = (rows[0][i].co + rows[0][j].co) / 2
    if c.y < ny - cy_ * 0.6 and abs(c.x) < 0.024:        # open at the throat
        continue
    bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
collar = new_object("Collar", bm, mats["shirt"])
solidify_apply(collar, 0.003)
skin_nearest(collar)
for sgn, side in ((1, "L"), (-1, "R")):                  # cuffs: short bands beyond the sleeve ends at the wrists
    wb = rig.data.bones["wrist." + side]
    lb = rig.data.bones["lowerarm02." + side]
    a = (wb.head_local - lb.head_local).normalized()
    c0 = wb.head_local - a * 0.045
    bm = bmesh.new()
    cylinder(bm, c0, 0.036, 0.040, axis=tuple(a), segs=28)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.dot(a)) > 0.9], context="FACES")
    cuff = new_object("Cuff_" + side, bm, mats["shirt"])
    skin_nearest(cuff)

# ------------------------------------------------------------------ belt, shoes, watch
bmt = bmesh.new()
bmt.from_mesh(trousers.data)
bmt.faces.ensure_lookup_table()
belt_f = [f for f in bmt.faces if 1.005 < f.calc_center_median().z < 1.040]
dup = bmesh.ops.duplicate(bmt, geom=belt_f)
bm = bmesh.new()
bm_map = {}
for g in dup["geom"]:
    if isinstance(g, bmesh.types.BMVert):
        bm_map[g] = bm.verts.new(g.co + g.normal * 0.0035)
for g in dup["geom"]:
    if isinstance(g, bmesh.types.BMFace):
        bm.faces.new([bm_map[v] for v in g.verts])
bmt.free()
belt = new_object("Belt", bm, mats["leather"])
skin_nearest(belt)
# ------------------------------------------------------------------ shoes: lofted oxford lasts fitted to each foot
def make_shoe(side):
    sgn = 1 if side == "L" else -1
    fv = np.array([v.co[:] for v in bm0.verts if VC[v.index] == "foot" and v.co.x * sgn > 0.02 and v.co.z < 0.20])
    c = fv[:, :2].mean(0)
    u_, s_, vt = np.linalg.svd(fv[:, :2] - c, full_matrices=False)
    ax = vt[0] if vt[0][1] < 0 else -vt[0]                  # toe-ward unit vector (towards -y)
    perp = np.array([-ax[1], ax[0]])
    s_all = (fv[:, :2] - c) @ ax
    t_all = (fv[:, :2] - c) @ perp
    s_toe, s_heel = s_all.max() + 0.014, s_all.min() - 0.010
    half_w = (np.percentile(t_all, 96) - np.percentile(t_all, 4)) / 2 + 0.013
    print("shoe", side, "length %.0f mm half width %.0f mm axis" % ((s_toe - s_heel) * 1000, half_w * 1000), ax.round(2))
    ts = np.linspace(0.0, 1.0, 34)                              # 0 = toe tip, 1 = heel back
    hgt = np.interp(ts, [0.0, 0.06, 0.22, 0.45, 0.70, 0.88, 1.0], [0.012, 0.050, 0.070, 0.092, 0.118, 0.124, 0.124])
    wid = half_w * (1 - np.abs(2 * ts - 1) ** 3.0) ** 0.5 * (0.86 + 0.14 * (1 - ts))
    wid = np.maximum(wid, 0.003)
    bm = bmesh.new()
    rings = []
    M = 18
    for t, h_, w_ in zip(ts, hgt, wid):
        sp = s_toe + (s_heel - s_toe) * t
        ring = []
        for k in range(M):
            phi = 2 * math.pi * k / M
            xy = c + ax * sp + perp * (w_ * math.cos(phi))
            z = h_ * (0.5 * (1 + math.sin(phi))) ** 0.8
            ring.append(bm.verts.new((xy[0], xy[1], max(z, 0.0))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(M):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % M], rings[i + 1][(k + 1) % M], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1])                                # toe cap
    upper = new_object("Shoe_" + side, bm, mats["leather"])
    skin_nearest(upper)
    # sole slab (22 mm) with a slightly wider footprint, plus a heel block
    bm = bmesh.new()
    sl = []
    for t, w_ in zip(ts, wid):
        sp = s_toe + (s_heel - s_toe) * t
        row = []
        for zz, ww in ((-0.022, w_ * 0.96), (-0.004, w_ * 1.02), (0.003, w_ * 1.02)):
            for side_ in (1, -1):
                xy = c + ax * sp + perp * (side_ * ww)
                row.append(bm.verts.new((xy[0], xy[1], zz)))
        sl.append(row)
    for i in range(len(sl) - 1):
        a_, b_ = sl[i], sl[i + 1]
        for (i0, i1) in ((0, 2), (2, 4)):
            bm.faces.new((a_[i0], b_[i0], b_[i1], a_[i1]))                      # left wall
        for (i0, i1) in ((1, 3), (3, 5)):
            bm.faces.new((a_[i1], b_[i1], b_[i0], a_[i0]))                      # right wall
        bm.faces.new((a_[0], a_[1], b_[1], b_[0]))                              # bottom
        bm.faces.new((a_[5], a_[4], b_[4], b_[5]))                              # top
    bm.faces.new((sl[0][0], sl[0][2], sl[0][4], sl[0][5], sl[0][3], sl[0][1]))
    bm.faces.new((sl[-1][1], sl[-1][3], sl[-1][5], sl[-1][4], sl[-1][2], sl[-1][0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    sole = new_object("Sole_" + side, bm, mats["sole"], smooth=False)
    skin_nearest(sole)


make_shoe("L")
make_shoe("R")

wr = rig.data.bones["wrist.L"]
low = rig.data.bones["lowerarm02.L"]
axis = (wr.head_local - low.head_local).normalized()
near = [v.co.copy() for v in bm0.verts if abs((v.co - wr.head_local).dot(axis)) < 0.008 and (v.co - wr.head_local).length < 0.085]
for _ in range(3):                                       # robust wrist slice: drop thumb-root vertices far from the centre
    cen = sum(near, Vector()) / max(len(near), 1)
    ds = sorted((p - cen).length for p in near)
    near = [p for p in near if (p - cen).length < 1.5 * ds[len(ds) // 2]]
cen = sum(near, Vector()) / max(len(near), 1)
side_dir = Vector((0, -1, 0)) - axis * Vector((0, -1, 0)).dot(axis)
side_dir.normalize()
up_dir = axis.cross(side_dir).normalized()
if up_dir.z < 0:
    up_dir = -up_dir
ra = max(abs((p - cen).dot(side_dir)) for p in near) + 0.0035
rb = max(abs((p - cen).dot(up_dir)) for p in near) + 0.0035
print("wrist ellipse radii mm:", round(ra * 1000, 1), round(rb * 1000, 1), "face direction", tuple(round(c, 2) for c in up_dir))
bm = bmesh.new()
n = 40
ring = []
for i in range(n):                                       # bracelet: steel band following the wrist ellipse
    th = 2 * math.pi * i / n
    c0 = cen + side_dir * ra * math.cos(th) + up_dir * rb * math.sin(th)
    ring.append([bm.verts.new(c0 + axis * dz) for dz in (-0.011, 0.011)])
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((ring[i][0], ring[j][0], ring[j][1], ring[i][1]))
brace = new_object("WatchBracelet", bm, mats["steel"])
solidify_apply(brace, 0.0025, offset=1.0)
skin_nearest(brace)
case_c = cen + up_dir * (rb + 0.0075)
bm = bmesh.new()
cylinder(bm, case_c, 0.0205, 0.011, axis=tuple(up_dir), segs=48)
case = new_object("WatchCase", bm, mats["steel"])
bm = bmesh.new()
cylinder(bm, case_c + up_dir * 0.0058, 0.0178, 0.0016, axis=tuple(up_dir), segs=48)
dial = new_object("WatchDial", bm, mats["dial"])
bm = bmesh.new()
cylinder(bm, case_c + up_dir * 0.0074, 0.0185, 0.0014, axis=tuple(up_dir), segs=48)
crystal = new_object("WatchCrystal", bm, mats["glass"])
bm = bmesh.new()
cylinder(bm, case_c + side_dir * -0.0 + axis * 0.0215, 0.0032, 0.006, axis=tuple(side_dir), segs=12)
crown = new_object("WatchCrown", bm, mats["steel"])
for ob in (case, dial, crystal, crown):
    skin_nearest(ob)

# ------------------------------------------------------------------ skin everything, raise the figure on the soles, save
for ob in parts:
    ob.parent = rig
    ob.parent_type = "OBJECT"
    ob.matrix_parent_inverse = rig.matrix_world.inverted()
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
rig.location.z += 0.022
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)

if RENDER_DIR:
    os.makedirs(RENDER_DIR, exist_ok=True)
    setup_cycles(int(E.get("SAMPLES", 64)))
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    for name, (lens, loc, rot, res) in {"front": (50, (0, -5.2, 0.94), (90, 0, 0), (1000, 1700)),
                                        "left45": (50, (3.7, -3.7, 0.94), (90, 0, 45), (1000, 1700)),
                                        "upper_front": (85, (0, -4.0, 1.30), (90, 0, 0), (1200, 1200))}.items():
        cam.data.lens = lens
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], 100
        studio(cam, Vector((0, 0, 1.0)))
        sc.render.filepath = os.path.join(RENDER_DIR, "outfit_%s.png" % name)
        bpy.ops.render.render(write_still=True)
print("RESULT_JSON " + json.dumps(dict(out=OUT, parts=[o.name for o in parts])))
