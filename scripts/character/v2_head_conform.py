"""v2 stage 2 (headless Blender): conform the Blender Studio head (better topology: real ear, eyelid and lip loops) to Shyam's FaceBuilder shape.

Both heads are ray-cast with the same 478 MediaPipe landmarks (the clay render of the new head, the front photo for the FaceBuilder head),
the FaceBuilder head is placed in the new head's frame (rotation + translation from stable landmarks, fixed metric scale), and a smooth
thin-plate warp (landmarks + skull/ear anchors + zero-motion neck anchors) moves the new head onto the FaceBuilder shape. Everything below the
jaw is untouched (smooth blend), so the neck and body stay as authored and there is no head/neck seam to hide.
env: V2_BLEND (v2_body_L1), FB_BLEND (preserved neutral FaceBuilder head), HBM_LM (landmark json for hbm_head_front.png), OUT_BLEND, OUT_DIR, HEAD_SCALE
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["V2_BLEND"])
sc = bpy.context.scene
body = bpy.data.objects["Body"]
with bpy.data.libraries.load(E["FB_BLEND"], link=False) as (src, dst):
    dst.objects = ["FBHead", "fbCamera"]
fb, fbcam = dst.objects
for o in (fb, fbcam):
    sc.collection.objects.link(o)
S_FB = 0.1062542404015567                       # metres per FaceBuilder unit (from the eye measurements)
HEAD_SCALE = float(E.get("HEAD_SCALE", 0.97))
print("V2C appended", fb.name, fbcam.name)

# ---- 3D landmarks
LM_FB = np.array(json.load(open(r"D:/shyammohan-dev/assets/character/blender_source/_work/photo_landmarks.json"))["20260105_153113.jpg"]["landmarks"])[:, :2]
LM_HB = np.array(json.load(open(E["HBM_LM"]))["hbm_head_front.png"]["landmarks"])[:, :2]


def cast_all(cam, obj, lms, W, H):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.camera = cam
    bpy.context.view_layer.update()
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    fr = [Vector(v) for v in cam.data.view_frame(scene=sc)]
    x0, x1, y0, y1, z = min(v.x for v in fr), max(v.x for v in fr), min(v.y for v in fr), max(v.y for v in fr), fr[0].z
    out = np.full((len(lms), 3), np.nan)
    for i, (px, py) in enumerate(lms):
        local = Vector((x0 + px / W * (x1 - x0), y1 - py / H * (y1 - y0), z))
        d = (cam.matrix_world.to_3x3() @ local).normalized()
        loc, nor, idx, dist = bvh.ray_cast(cam.matrix_world.translation, d)
        if loc is not None:
            out[i] = (obj.matrix_world @ loc)[:]
    return out


Vb = np.array([v.co[:] for v in body.data.vertices])
head_top = Vb[:, 2].max()
cam = bpy.data.objects.new("hbmcam", bpy.data.cameras.new("hbmcam"))
sc.collection.objects.link(cam)
cam.data.lens = 85
cam.location = (0.0, -1.5, head_top - 0.11)
cam.rotation_euler = (math.radians(90), 0, 0)
P_hb = cast_all(cam, body, LM_HB, 1024, 1024)
P_fb = cast_all(fbcam, fb, LM_FB, 1536, 2048) * S_FB * HEAD_SCALE
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
ok = ~(np.isnan(P_hb).any(1) | np.isnan(P_fb).any(1))
ok_all = ok.copy()
ok[OVAL] = False
EYE_INTERIOR = [7, 163, 144, 145, 153, 154, 155, 246, 161, 160, 159, 158, 157, 173, 382, 381, 380, 374, 373, 390, 249, 466, 388, 387, 386, 385, 384, 398] + list(range(468, 478))
ok[EYE_INTERIOR] = False
INNER_LIP = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]   # lip-contact line: the two heads close the mouth differently
ok[INNER_LIP] = False
print("V2C landmarks hit on both heads: %d of 478" % ok.sum())

# ---- place the FaceBuilder head in the new head's frame: rotation + translation from stable landmarks (scale fixed to the metric estimate)
STABLE = [33, 133, 362, 263, 1, 61, 291, 152, 10, 234, 454, 168, 6]
st = [i for i in STABLE if ok_all[i]]
A, B = P_fb[st], P_hb[st]
ca, cb = A.mean(0), B.mean(0)
U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
Rm = Vt.T @ U.T
if np.linalg.det(Rm) < 0:
    Vt[-1] *= -1
    Rm = Vt.T @ U.T
t = cb - Rm @ ca
P_fb_al = (P_fb @ Rm.T) + t
rms = np.sqrt(((P_fb_al[st] - B) ** 2).sum(1).mean())
ang = math.degrees(math.acos(max(-1, min(1, (np.trace(Rm) - 1) / 2))))
print("V2C stable-landmark alignment rms %.1f mm, rotation %.1f deg" % (rms * 1000, ang))
M = Matrix.Translation(Vector(t)) @ Matrix(Rm.tolist()).to_4x4() @ Matrix.Scale(S_FB * HEAD_SCALE, 4)
fb.matrix_world = M
bpy.context.view_layer.update()

okidx = np.flatnonzero(ok)
gap = P_fb_al[okidx] - P_hb[okidx]
for _ in range(2):
    keep = []
    for k, i in enumerate(okidx):
        d = np.linalg.norm(P_hb[okidx] - P_hb[i], axis=1)
        nb = np.argsort(d)[1:9]
        keep.append(np.linalg.norm(gap[k] - np.median(gap[nb], axis=0)) < float(E.get("OUTLIER_MM", 8.0)) / 1000)
    keep = np.array(keep)
    print("V2C rejected as outliers:", [int(i) for i in okidx[~keep]])
    ok[okidx[~keep]] = False
    okidx = np.flatnonzero(ok)
    gap = P_fb_al[okidx] - P_hb[okidx]

# ---- anchors for what MediaPipe does not see: skull top, back of the head, ears; neck stays put
def head_pts(verts, z_min):
    return verts[verts[:, 2] > z_min]


FBV = np.array([(M @ v.co)[:] for v in fb.data.vertices])
chin_z = P_hb[152, 2]
eye_z = P_hb[[33, 133, 362, 263]].mean(0)[2]
zmin_head = chin_z - 0.03
hb_h, fb_h = head_pts(Vb, zmin_head), head_pts(FBV, zmin_head)
# pins: vertices of the new head behind the ears and on the crown stay exactly where they are (hair covers them), so only the face is reshaped
ear_y = P_hb[[234, 454], 1].mean()
cand = np.flatnonzero((Vb[:, 2] > chin_z + 0.02) & (Vb[:, 1] > ear_y + 0.012))
pick = [cand[0]]
dmin = np.linalg.norm(Vb[cand] - Vb[pick[0]], axis=1)
for _ in range(int(E.get("N_PINS", 60)) - 1):
    j = int(np.argmax(dmin))
    pick.append(cand[j])
    dmin = np.minimum(dmin, np.linalg.norm(Vb[cand] - Vb[cand[j]], axis=1))
anch_src = [Vb[i] for i in pick]
anch_dst = list(anch_src)
src = np.vstack([P_hb[ok], np.array(anch_src)])
dst = np.vstack([P_fb_al[ok], np.array(anch_dst)])
print("V2C control points:", len(src), "anchors:", len(anch_src))

# ---- thin-plate (biharmonic) RBF in 3D with a small smoothing term
def tps_fit(P, Q, lam):
    n = len(P)
    K = np.linalg.norm(P[:, None] - P[None], axis=2)
    L = np.zeros((n + 4, n + 4))
    L[:n, :n] = K + lam * np.eye(n)
    L[:n, n] = 1
    L[:n, n + 1:] = P
    L[n, :n] = 1
    L[n + 1:, :n] = P.T
    rhs = np.zeros((n + 4, 3))
    rhs[:n] = Q
    return np.linalg.solve(L, rhs)


def tps_eval(P, coef, X):
    n = len(P)
    K = np.linalg.norm(X[:, None] - P[None], axis=2)
    return K @ coef[:n] + coef[n] + X @ coef[n + 1:]


okidx = np.flatnonzero(ok)
dd = np.linalg.norm(P_fb_al[okidx] - P_hb[okidx], axis=1) * 1000
order = np.argsort(-dd)[:24]
print("V2C largest landmark gaps after alignment (index: mm, dz mm, dy mm):", "; ".join("%d: %.1f, %.1f, %.1f" % (okidx[i], dd[i], (P_fb_al[okidx[i]][2] - P_hb[okidx[i]][2]) * 1000, (P_fb_al[okidx[i]][1] - P_hb[okidx[i]][1]) * 1000) for i in order))
coef = tps_fit(src, dst, float(E.get("LAMBDA", 2e-4)))
res = tps_eval(src, coef, src) - dst
print("V2C control-point residual rms %.2f mm max %.2f mm" % (np.sqrt((res ** 2).sum(1).mean()) * 1000, np.sqrt((res ** 2).sum(1)).max() * 1000))
sel = np.flatnonzero(Vb[:, 2] > chin_z - 0.20)
newp = tps_eval(src, coef, Vb[sel])
w = np.clip((Vb[sel, 2] - (chin_z - 0.17)) / 0.15, 0, 1)
w = w * w * (3 - 2 * w)
disp = (newp - Vb[sel]) * w[:, None] * float(E.get("STRENGTH", 1.0))
out = Vb.copy()
out[sel] += disp
print("V2C warped %d vertices, max displacement %.1f mm, median %.1f mm" % (len(sel), np.linalg.norm(disp, axis=1).max() * 1000, np.median(np.linalg.norm(disp, axis=1)) * 1000))
for v, p in zip(body.data.vertices, out):
    v.co = Vector(p)
body.data.update()

# ---- how close is the conformed head to the FaceBuilder surface?
bvh_fb = BVHTree.FromObject(fb, bpy.context.evaluated_depsgraph_get())
face = [i for i in sel if out[i][1] < P_hb[1][1] + 0.02 and out[i][2] > chin_z - 0.01 and out[i][2] < eye_z + 0.07 and abs(out[i][0]) < 0.075]
d = []
for i in face:
    loc, nor, idx, dist = bvh_fb.find_nearest(M.inverted() @ Vector(out[i]))
    if loc is not None:
        d.append((M @ loc - Vector(out[i])).length)
d = np.array(d) * 1000
print("V2C face-front vertices %d: distance to FaceBuilder surface median %.2f mm, p90 %.2f mm, max %.2f mm" % (len(d), np.median(d), np.percentile(d, 90), d.max()))

# ---- review renders: conformed head vs the FaceBuilder head, clay, same cameras
os.makedirs(E["OUT_DIR"], exist_ok=True)
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.78, 0.60, 0.50)
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.color = (0.55, 0.55, 0.58)
c2 = bpy.data.objects.new("rv", bpy.data.cameras.new("rv"))
sc.collection.objects.link(c2)
sc.camera = c2
c2.data.lens = 85
sc.render.resolution_x = sc.render.resolution_y = 800
ctr = np.array([0, P_hb[1][1], eye_z - 0.03])
for obj_name, objs in (("conformed", [body]), ("facebuilder", [fb])):
    for o in (body, fb):
        o.hide_render = o not in objs
    for view, off in (("front", (0, -1.3, 0)), ("profile", (1.3, 0, 0)), ("three_q", (0.92, -0.92, 0))):
        c2.location = Vector(ctr + np.array(off))
        direction = Vector(ctr) - c2.location
        c2.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(E["OUT_DIR"], "headconf_%s_%s.png" % (obj_name, view))
        bpy.ops.render.render(write_still=True)
for o in (body, fb):
    o.hide_render = False
fb.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2C saved", E["OUT_BLEND"])
