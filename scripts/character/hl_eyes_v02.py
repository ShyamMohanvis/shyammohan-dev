"""Headless Blender: turn the FaceBuilder head's painted eyes into real ones.

Eye contours come from the MediaPipe landmarks of the front photo (ray-cast through the FaceBuilder front camera onto the head), so the
openings sit where the photographed lids are. Steps: scale the head to real size (interpupillary distance 63.5 mm, outer canthal 91 mm),
carve both eye openings, let the lid margins rest on the globe with a thickness ring behind them, add globes with procedural iris and
a cornea dome, a caruncle at each inner corner and upper/lower lashes. Skin gets the physical shader. Writes OUT_BLEND and a json sidecar.
env: IN_BLEND, OUT_BLEND, TEXTURE, RENDER_DIR (optional test renders), SAMPLES
"""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())

E = os.environ
IN, OUT, TEX = E["IN_BLEND"], E["OUT_BLEND"], E["TEXTURE"]
RENDER_DIR, SAMPLES = E.get("RENDER_DIR", ""), int(E.get("SAMPLES", 96))
LM_FILE = r"D:/shyammohan-dev/assets/character/blender_source/_work/photo_landmarks.json"
lm = np.array(json.load(open(LM_FILE))["20260105_153113.jpg"]["landmarks"])[:, :2]

bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
head = bpy.data.objects["FBHead"]
cam = bpy.data.objects["fbCamera"]                 # the camera registered to the front photo
W, H = 1536, 2048
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.camera = cam
print("head matrix identity:", head.matrix_world == head.matrix_world.Identity(4), "location", tuple(head.location))
for o in bpy.data.objects:                          # hide the scene's default cube and other stand-ins
    if o.type == "MESH" and o is not head:
        o.hide_render = o.hide_viewport = True

# ----------------------------------------------------------------- camera rays
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(head, dg)
fr = [Vector(v) for v in cam.data.view_frame(scene=sc)]
fx0, fx1 = min(v.x for v in fr), max(v.x for v in fr)
fy0, fy1 = min(v.y for v in fr), max(v.y for v in fr)
fz = fr[0].z
cam_loc = cam.matrix_world.translation.copy()


def ray_hit(px, py):
    local = Vector((fx0 + px / W * (fx1 - fx0), fy1 - py / H * (fy1 - fy0), fz))
    d = (cam.matrix_world.to_3x3() @ local).normalized()
    loc, nor, idx, dist = bvh.ray_cast(cam_loc, d)
    return loc, nor


err = []
for vi in (100, 2000, 5000, 9000, 12000):
    co = head.matrix_world @ head.data.vertices[vi].co
    ndc = world_to_camera_view(sc, cam, co)
    hit, _ = ray_hit(ndc.x * W, (1 - ndc.y) * H)
    err.append((hit - co).length if hit else -1)
print("ray round-trip error (units, hidden vertices excluded by -1 when missed):", [round(e, 5) for e in err])

EYES = {
    "R": dict(ids=[33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], outer=33, inner=133),    # person's right = image left
    "L": dict(ids=[362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398], outer=263, inner=362),
}
iris_ids = sorted((468, 473), key=lambda i: lm[i][0])
EYES["R"]["iris"], EYES["L"]["iris"] = iris_ids
for k, e in EYES.items():
    e["P"], e["N"] = ray_hit(*lm[e["iris"]])
    e["poly"] = lm[e["ids"]]
    e["Pin"], _ = ray_hit(*lm[e["inner"]])
    e["Pout"], _ = ray_hit(*lm[e["outer"]])
ipd = (EYES["R"]["P"] - EYES["L"]["P"]).length
canth = (EYES["R"]["Pout"] - EYES["L"]["Pout"]).length
S1, S2 = 0.0635 / ipd, 0.091 / canth
S = 0.5 * (S1 + S2)                                  # metres per mesh unit
print("scale: IPD-based %.5f, outer-canthal-based %.5f -> %.5f m/unit (disagreement %.1f%%)" % (S1, S2, S, 100 * abs(S1 - S2) / S))
u = lambda mm: mm * 1e-3 / S                         # millimetres -> mesh units
fwd = ((EYES["R"]["N"] + EYES["L"]["N"]) * 0.5).normalized()
upw = (cam.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
R_EYE = u(12.0)

# ----------------------------------------------------------------- carve the openings
bm = bmesh.new()
bm.from_mesh(head.data)
bm.transform(head.matrix_world)
head.matrix_world.identity()
bm.faces.ensure_lookup_table()
centres = np.array([f.calc_center_median() for f in bm.faces])
normals = np.array([f.normal for f in bm.faces])
ndc = np.array([world_to_camera_view(sc, cam, Vector(c)) for c in centres])
img = np.c_[ndc[:, 0] * W, (1 - ndc[:, 1]) * H]
facing = (normals * (np.array(cam_loc) - centres)).sum(1) > 0


def inside(poly, pts):
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        res ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        j = i
    return res


for k, e in EYES.items():
    c2 = e["poly"].mean(0)
    poly = c2 + (e["poly"] - c2) * 1.02
    near = np.linalg.norm(centres - np.array(e["P"]), axis=1) < u(32)
    e["sel"] = [bm.faces[i] for i in np.nonzero(inside(poly, img) & facing & near)[0]]
    print(k, "faces in opening:", len(e["sel"]))
    e["C"] = e["P"] + fwd * u(0.3) - fwd * u(13.0)       # globe centre: cornea apex 0.3 mm in front of the painted eye surface
for k, e in EYES.items():
    bmesh.ops.delete(bm, geom=[f for f in e["sel"] if f.is_valid], context="FACES")
bm.verts.ensure_lookup_table()


def boundary_loop(centre, radius):
    edges = [ed for ed in bm.edges if len(ed.link_faces) == 1 and (ed.verts[0].co - centre).length < radius and (ed.verts[1].co - centre).length < radius]
    adj = {}
    for ed in edges:
        a, b = ed.verts
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    start = next(iter(adj))
    loop, prev, cur = [start], None, start
    while True:
        nxt = [v for v in adj[cur] if v is not prev]
        if not nxt or nxt[0] is start:
            break
        prev, cur = cur, nxt[0]
        loop.append(cur)
        if len(loop) > len(adj) + 2:
            break
    return loop, edges


def relax(loop, C, rings=3, iters=4):
    fixed = set(loop)
    layer, seen = list(loop), set(loop)
    groups = []
    for _ in range(rings):
        nxt = []
        for v in layer:
            for ed in v.link_edges:
                w = ed.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    nxt.append(w)
        groups.append(nxt)
        layer = nxt
    movable = [v for g in groups for v in g]
    for _ in range(iters):
        new = {}
        for v in movable:
            nb = [ed.other_vert(v).co for ed in v.link_edges]
            new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), 0.5)
        for v, p in new.items():
            v.co = p


report = {}
for k, e in EYES.items():
    C = e["C"]
    loop, edges = boundary_loop(e["P"], u(26))
    # smooth the jagged quad boundary along the loop, then let the margin rest on the globe
    for _ in range(6):
        pts = [v.co.copy() for v in loop]
        for i, v in enumerate(loop):
            v.co = 0.5 * pts[i] + 0.25 * (pts[i - 1] + pts[(i + 1) % len(pts)])
    off = []
    for v in loop:
        d = v.co - C
        off.append(abs(d.length - R_EYE) * S * 1000)
        v.co = C + d.normalized() * (R_EYE + u(0.25))
    relax(loop, C)
    ret = bmesh.ops.extrude_edge_only(bm, edges=[ed for ed in edges if ed.is_valid])
    for g in ret["geom"]:
        if isinstance(g, bmesh.types.BMVert):
            g.co = C + (g.co - C).normalized() * (R_EYE - u(1.6))
    e["loop_pts"] = [v.co.copy() for v in loop]
    report[k] = dict(loop_vertices=len(loop), margin_to_globe_mm_mean=round(float(np.mean(off)), 2), margin_to_globe_mm_max=round(float(np.max(off)), 2))
print("lid margins:", report)
bm.normal_update()
bm.to_mesh(head.data)
bm.free()
head.data.update()

# ----------------------------------------------------------------- materials, globes, caruncles, lashes
tex = bpy.data.images.load(TEX)
tex.pack()
skin = skin_material("skin_shyam", tex, S)
head.data.materials.clear()
head.data.materials.append(skin)
for p in head.data.polygons:
    p.material_index = 0
    p.use_smooth = True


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


quat = Vector((0, -1, 0)).rotation_difference(fwd)
objs = {}
for k, e in EYES.items():
    g = uv_sphere("Eye_" + k, R_EYE, e["C"])
    g.rotation_mode = "QUATERNION"
    g.rotation_quaternion = quat
    g.data.materials.append(eye_material("eye_mat_" + k))
    rc = u(7.8)
    c = uv_sphere("Eye_%s_cornea" % k, rc, e["C"] + fwd * (R_EYE - rc + u(1.3)), (48, 24))
    c.data.materials.append(glass_material("cornea_mat_" + k, rough=0.0))
    corner = min(e["loop_pts"], key=lambda p: (p - e["Pin"]).length)     # innermost vertex of the carved margin
    car = uv_sphere("Caruncle_" + k, u(1.5), corner + (e["C"] - corner).normalized() * u(1.4), (16, 8))
    car.scale = (1.0, 0.8, 1.35)
    car.data.materials.append(solid_material("caruncle_mat", (0.42, 0.13, 0.12, 1), rough=0.35, spec=0.6))
    objs[k] = (g, c, car)

rng = np.random.default_rng(7)
strands, radii = [], []
for k, e in EYES.items():
    img_pts = np.array([world_to_camera_view(sc, cam, p)[:2] for p in e["loop_pts"]])
    img_pts = np.c_[img_pts[:, 0] * W, (1 - img_pts[:, 1]) * H]
    po, pi_ = lm[e["outer"]], lm[e["inner"]]
    for p3, p2 in zip(e["loop_pts"], img_pts):
        t = (p2[0] - po[0]) / (pi_[0] - po[0] + 1e-9)
        line_y = po[1] + t * (pi_[1] - po[1])
        upper = p2[1] < line_y
        if t < 0.06 or t > 0.94:
            continue
        for _ in range(2 if upper else 1):
            length = u(rng.normal(8.0, 1.2) if upper else rng.normal(4.2, 0.8))
            d = (p3 - e["C"]).normalized()
            d = (d + fwd * 0.25 + (upw * (0.35 if upper else -0.25))).normalized()
            pts, cur = [], p3 + (p3 - e["C"]).normalized() * u(0.1) + Vector(rng.normal(0, u(0.15), 3))
            for s in range(6):
                pts.append(np.array(cur))
                bend = upw * (0.30 if upper else -0.15) + fwd * 0.10
                d = (d + bend / 5 + Vector(rng.normal(0, 0.03, 3))).normalized()
                cur = cur + d * (length / 5)
            strands.append(np.array(pts))
            radii.append(np.linspace(u(0.045), u(0.012), 6))
hc = bpy.data.hair_curves.new("Lashes")
hc.add_curves([len(s) for s in strands])
hc.points.foreach_set("position", np.concatenate(strands).astype(np.float32).ravel())
hc.points.foreach_set("radius", np.concatenate(radii).astype(np.float32))
hc.surface = head
hc.materials.append(hair_material("lash_mat", melanin=1.0, rough=0.35, coat=0.05))
lashes = bpy.data.objects.new("Lashes", hc)
sc.collection.objects.link(lashes)
print("lash strands:", len(strands))

meta = dict(m_per_unit=S, forward=list(fwd), up=list(upw), eye_radius_units=R_EYE, iris_P={k: list(e["P"]) for k, e in EYES.items()},
            globe_C={k: list(e["C"]) for k, e in EYES.items()}, carve=report, scale_estimates=dict(ipd=S1, canthal=S2))
json.dump(meta, open(OUT.replace(".blend", ".json"), "w"), indent=1)

# ----------------------------------------------------------------- test renders
setup_cycles(SAMPLES)
studio(cam, Vector(np.mean([e["P"] for e in EYES.values()], axis=0)))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
if RENDER_DIR:
    os.makedirs(RENDER_DIR, exist_ok=True)
    xs = np.r_[lm[EYES["R"]["ids"], 0], lm[EYES["L"]["ids"], 0]]
    ys = np.r_[lm[EYES["R"]["ids"], 1], lm[EYES["L"]["ids"], 1]]
    render_crop(os.path.join(RENDER_DIR, "eyes_v02a.png"), W, H, (xs.min() - 150, ys.min() - 150, xs.max() + 150, ys.max() + 130), 2.0)
    render_crop(os.path.join(RENDER_DIR, "face_v02a.png"), W, H, (430, 700, 1230, 1580), 1.5)
print("RESULT_JSON " + json.dumps(dict(out=OUT, S=S, carve=report)))
