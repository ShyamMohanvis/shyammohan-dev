"""v2 stage 4a (headless Blender): eyes for the new head. Globes + cornea domes + caruncles at the globe centres measured earlier (FaceBuilder frame -> new head
via the saved alignment), lashes seeded along the eyelid aperture found by a depth probe of the head from the front, review renders in the bright studio.
env: IN_BLEND, OUT_BLEND, OUT_DIR, TAG, SAMPLES, RES, EYE_DY (mm, + toward the back; default 0), EYE_R (mm, default 12.0)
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
body, fb = bpy.data.objects["Body"], bpy.data.objects["FBHead"]
for n in ("FBHead", "fbCamera"):
    bpy.data.objects[n].hide_render = bpy.data.objects[n].hide_viewport = True
M = fb.matrix_basis.copy()                      # saved alignment (loc/rot/scale); matrix_world can be stale right after loading
meta = json.load(open(r"D:/shyammohan-dev/assets/character/blender_source/shyam_human_v02a_eyes.json"))
R_EYE = float(E.get("EYE_R", 12.0)) / 1000
DY = float(E.get("EYE_DY", 0.0)) / 1000
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())


def uv_sphere(name, radius, location, segments=(64, 32)):
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=segments[0], v_segments=segments[1], radius=radius)
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = location
    sc.collection.objects.link(ob)
    return ob


fwd, upw = Vector((0, -1, 0)), Vector((0, 0, 1))
rng = np.random.default_rng(11)
strands, radii = [], []
EYES = {}
for k in ("R", "L"):
    C0 = M @ Vector(meta["globe_C"][k])
    C = C0 + Vector((0, DY, 0))
    # aperture from a front depth probe (the lids are open pockets in this mesh)
    xs, zs = np.arange(-0.026, 0.0261, 0.0004), np.arange(-0.016, 0.0161, 0.0004)
    D = np.full((len(zs), len(xs)), np.nan)
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            loc, nor, idx, dist = bvh.ray_cast(Vector((C0.x + x, C0.y - 0.2, C0.z + z)), Vector((0, 1, 0)))
            if loc is not None:
                D[i, j] = loc.y - C0.y
    gx, gz = np.meshgrid(xs, zs)
    deep = (np.nan_to_num(D, nan=-1.0) > -0.0050) & ((gx / 0.0145) ** 2 + (gz / 0.0085) ** 2 < 1)
    # connected aperture component containing (or nearest to) the globe centre: flood fill
    ci, cj = len(zs) // 2, len(xs) // 2
    if not deep[ci, cj]:
        zi, zj = np.nonzero(deep)
        m = np.argmin((zi - ci) ** 2 + (zj - cj) ** 2)
        ci, cj = zi[m], zj[m]
    ap = np.zeros_like(deep)
    stack = [(ci, cj)]
    while stack:
        a, b = stack.pop()
        if 0 <= a < deep.shape[0] and 0 <= b < deep.shape[1] and deep[a, b] and not ap[a, b]:
            ap[a, b] = True
            stack += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
    pad = np.pad(ap, 1)
    inner_px = pad[1:-1, 1:-1] & pad[2:, 1:-1] & pad[:-2, 1:-1] & pad[1:-1, 2:] & pad[1:-1, :-2]
    edge = ap & ~inner_px
    ei, ej = np.nonzero(edge)
    margin = []
    for i, j in zip(ei, ej):
        loc, nor, idx, dist = bvh.ray_cast(Vector((C0.x + xs[j], C0.y - 0.2, C0.z + zs[i])), Vector((0, 1, 0)))
        if loc is not None:
            margin.append(np.array(loc))
    margin = np.array(margin)
    zc = np.median(margin[:, 2])
    inner = margin[np.argmax(margin[:, 0])] if k == "R" else margin[np.argmin(margin[:, 0])]
    outer = margin[np.argmin(margin[:, 0])] if k == "R" else margin[np.argmax(margin[:, 0])]
    EYES[k] = dict(C=C, margin=margin, inner=inner, outer=outer)
    print("V2E eye %s: aperture %.1f x %.1f mm, %d margin points, globe centre %s" % (k, np.ptp(margin[:, 0]) * 1000, np.ptp(margin[:, 2]) * 1000, len(margin), tuple(round(v, 4) for v in C)))

    g = uv_sphere("Eye_" + k, R_EYE, C)
    g.data.materials.append(eye_material("eye_mat_" + k))
    rc = 0.0078
    cdome = uv_sphere("Eye_%s_cornea" % k, rc, C + fwd * (R_EYE - rc + 0.0013), (48, 24))
    cdome.data.materials.append(glass_material("cornea_mat_" + k, rough=0.0))
    car = uv_sphere("Caruncle_" + k, 0.0015, Vector(inner) + (C - Vector(inner)).normalized() * 0.0016, (16, 8))
    car.scale = (1.0, 0.8, 1.35)
    car.data.materials.append(solid_material("caruncle_mat", (0.42, 0.13, 0.12, 1), rough=0.35, spec=0.6))

    # lashes along the lid margin
    def line(x):
        return zc + (outer[2] - inner[2]) * (x - inner[0]) / (outer[0] - inner[0] + 1e-9)

    for p in margin:
        t = (p[0] - inner[0]) / (outer[0] - inner[0] + 1e-9)
        if t < 0.08 or t > 0.97:
            continue
        upper = p[2] > line(p[0]) - 0.0005
        for _ in range(2 if upper else 1):
            length = rng.normal(8.0, 1.2) / 1000 if upper else rng.normal(4.2, 0.8) / 1000
            d = (Vector(p) - C).normalized()
            d = (d + fwd * 0.3 + upw * (0.35 if upper else -0.25)).normalized()
            q = Vector(p) + (Vector(p) - C).normalized() * 0.0001 + Vector(rng.normal(0, 0.00015, 3))
            pts_ = []
            for s in range(6):
                pts_.append(np.array(q))
                d = (d + (upw * (0.30 if upper else -0.15) + fwd * 0.10) / 5 + Vector(rng.normal(0, 0.03, 3))).normalized()
                q = q + d * (length / 5)
            strands.append(np.array(pts_))
            radii.append(np.linspace(0.00005, 0.000015, 6))
hc = bpy.data.hair_curves.new("Lashes")
hc.add_curves([len(s) for s in strands])
hc.points.foreach_set("position", np.concatenate(strands).astype(np.float32).ravel())
hc.points.foreach_set("radius", np.concatenate(radii).astype(np.float32))
hc.surface = body
hc.materials.append(hair_material("lash_mat", melanin=1.0, rough=0.35, coat=0.05))
lashes = bpy.data.objects.new("Lashes", hc)
sc.collection.objects.link(lashes)
print("V2E lash strands:", len(strands))

# review renders: the character is turned, the camera and lights stay
setup_cycles(int(E.get("SAMPLES", 64)))
sc.render.resolution_x = sc.render.resolution_y = int(E.get("RES", 900))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.lens = 85
sc.camera = cam
os.makedirs(E["OUT_DIR"], exist_ok=True)
chin_z = 1.5073
head_c = Vector((0.0, -0.05, chin_z + 0.075))
eye_c = (EYES["R"]["C"] + EYES["L"]["C"]) / 2
turn = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n.startswith(("Body", "Eye", "Caruncle", "Lashes"))]
pivot = bpy.data.objects.new("turntable", None)
sc.collection.objects.link(pivot)
for o in turn:
    o.parent = pivot
for view, yaw, dist, c in (("front", 0, 1.0, head_c), ("three_q", 38, 1.0, head_c), ("eyes", 0, 0.42, eye_c), ("eyes_q", 30, 0.42, eye_c)):
    pivot.rotation_euler = (0, 0, math.radians(yaw))
    cr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ c
    cam.location = cr + Vector((0, -dist, 0.0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    studio_v2(cam, cr, floor_z=0.0, key_scale=float(E.get("KEY", 0.4)))
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "eyes"), view))
    bpy.ops.render.render(write_still=True)
pivot.rotation_euler = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2E saved", E["OUT_BLEND"])
