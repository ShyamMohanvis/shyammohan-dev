"""Fit the MPFB2 face modifiers (and one camera pose per photo) to MediaPipe landmarks of the ORIGINAL photographs.

Linear face model:  L(w) = L0 + sum_i  max(w_i,0)*LD[i,+] + max(-w_i,0)*LD[i,-]   (landmarks are barycentric surface points)
Cameras: pinhole, f from EXIF (25 mm equivalent), one pose per photo, joint bundle adjustment.
env FIT_WORK (work dir), RIDGE, SYM (regularisation, px units); arg 1 = output tag.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import least_squares

WORK = os.environ["FIT_WORK"]
TAG = sys.argv[1] if len(sys.argv) > 1 else "v01"
RIDGE, SYM = float(os.environ.get("RIDGE", 30)), float(os.environ.get("SYM", 40))
FREEZE = [s for s in os.environ.get("FREEZE", "").split(",") if s]   # modifier-name substrings with no measurement behind them
FRONT_W = float(os.environ.get("FRONT_W", 1))      # extra weight for near-frontal photos (lips and nose are best seen there)
F_SCALE = float(os.environ.get("F_SCALE", 3))      # robust-loss scale in px
W_IMG, H_IMG = 1536, 2048
F_PX = 25.0 * math.hypot(W_IMG, H_IMG) / 43.267
CX, CY = W_IMG / 2, H_IMG / 2
# model frame (X = subject's left, -Y = forward, Z = up) -> camera-like head frame (x right, y down, z forward/away)
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)

OVAL = {10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
        172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109}
BROWS = {46, 53, 52, 65, 55, 70, 63, 105, 66, 107, 276, 283, 282, 295, 285, 300, 293, 334, 296, 336}
LIPS = {61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 185, 40, 39, 37, 0, 267, 269, 270, 409, 78, 95, 88, 178, 87, 14,
        317, 402, 318, 324, 308, 191, 80, 81, 82, 13, 312, 311, 310, 415}

M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
V0 = M["V0"].astype(np.float64)
T = np.load(os.path.join(WORK, "face_targets.npz"), allow_pickle=True)
D, vidx, names = T["D"].astype(np.float64) * 0.1, T["vidx"], [str(n) for n in T["names"]]
LM = np.load(os.path.join(WORK, "landmark_map.npz"))
P = D.shape[0]
row = -np.ones(V0.shape[0], int)
row[vidx] = np.arange(len(vidx))

good = LM["ok"] & (LM["spread"] < 0.004) & (LM["nviews"] >= 4)
sel = np.array([k for k in np.flatnonzero(good) if k not in OVAL and k not in BROWS])
tri, bary, nrm = LM["tri"][sel], LM["bary"][sel], LM["normal"][sel]
L0 = np.einsum("kc,kcx->kx", bary, V0[tri])
LD = np.zeros((len(sel), P, 2, 3))
for c in range(3):
    r = row[tri[:, c]]
    ok = r >= 0
    LD[ok] += bary[ok, c][:, None, None, None] * np.transpose(D[:, :, r[ok], :], (2, 0, 1, 3))
is_lip = np.array([k in LIPS for k in sel])
CEN = L0.mean(axis=0)
nB = nrm @ B.T

det = json.load(open(os.path.join(WORK, "photo_landmarks.json")))
views = []
DROP = {s.strip() + ".jpg" for s in os.environ.get("DROP", "").split(",") if s.strip()}
for name, d in det.items():
    if d["landmarks"] is None or name in DROP:
        continue
    pts = np.array(d["landmarks"])
    size = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]))
    views.append(dict(name=name, obs=pts[sel], size=float(size), mouth_ok=(d["smile"] < 0.2 and d["jaw_open"] < 0.15),
                      vw=FRONT_W if abs(d["yaw"]) < 20 else 1.0))


# ---- outline constraints: face silhouette against the plain wall (profile / 3/4 views) and jaw outline (frontal views)
SIL_W = float(os.environ.get("SIL_W", 3))
JAW_R, JAW_L = [58, 172, 136, 150, 149, 176], [288, 397, 365, 379, 378, 400]


def photo_boundary(img, y0, y1, facing):
    """Silhouette x of the face against the wall, scanning inward from the facing side, row by row."""
    lab = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2LAB).astype(np.float32)
    width = lab.shape[1]
    rows = np.arange(int(y0), int(y1))
    xs = np.full(len(rows), np.nan)
    for n, y in enumerate(rows):
        line = lab[y] if facing == "L" else lab[y][::-1]
        wall = np.median(line[:40], axis=0)
        far = np.linalg.norm(line[60:] - wall, axis=1) > 22
        run = np.convolve(far.astype(int), np.ones(12, int), "valid") == 12
        if run.any():
            x = 60 + int(np.argmax(run))
            xs[n] = x if facing == "L" else width - 1 - x
    k = 9
    pad = np.pad(xs, k // 2, mode="edge")
    med = np.array([np.nanmedian(pad[i:i + k]) if np.isfinite(pad[i:i + k]).any() else np.nan for i in range(len(xs))])
    return rows, np.where(np.abs(xs - med) < 20, med, np.nan)


for v in views:
    d = det[v["name"]]
    pts = np.array(d["landmarks"])[:, :2]
    img = Image.open(os.path.join(WORK, "unmirrored", v["name"])).convert("RGB")
    v["facing"] = "L" if pts[1, 0] < (pts[234, 0] + pts[454, 0]) / 2 else "R"
    v["sil"], v["jaw"] = None, None
    if abs(d["yaw"]) > 35:
        rows, xs = photo_boundary(img, np.median(pts[[33, 133, 159, 145], 1]), pts[152, 1], v["facing"])
        ok = np.isfinite(xs)
        by, bx = [], []
        for e in range(int(rows[0]), int(rows[-1]), 8):
            m = ok & (rows >= e) & (rows < e + 8)
            if m.sum() >= 4:
                by.append(e + 4)
                bx.append(float(np.median(xs[m])))
        if len(by) >= 6:
            v["sil"] = (np.array(by), np.array(bx))
    else:
        # frontal views: face outline from the photo itself (cheek/jaw against the wall), NOT from MediaPipe's face-oval
        # landmarks, which sit inside the true outline and biased the fit toward a narrow face
        fs = []
        for facing, side in (("L", "min"), ("R", "max")):
            rows, xs = photo_boundary(img, pts[2, 1], pts[152, 1] - 6, facing)
            okx = np.isfinite(xs)
            for e in range(int(rows[0]), int(rows[-1]), 8):
                m = okx & (rows >= e) & (rows < e + 8)
                if m.sum() >= 4:
                    fs.append((side, float(e + 4), float(np.median(xs[m]))))
        v["jaw"] = fs

HEAD = np.flatnonzero(np.isin(np.arange(len(V0)), M["visible"]) & (V0[:, 2] > np.median(V0[M["visible"], 2]) * 0 + (L0[:, 2].mean() - 0.14)))
V0H = V0[HEAD]
rh = row[HEAD]
DH = np.zeros((P, 2, len(HEAD), 3))
DH[:, :, rh >= 0, :] = D[:, :, rh[rh >= 0], :]


def head_vertices(w):
    return (V0H + np.einsum("p,pvc->vc", np.maximum(-w, 0), DH[:, 0]) + np.einsum("p,pvc->vc", np.maximum(w, 0), DH[:, 1]))


def outline_residual(Vh, rv, tv, v):
    out = []
    uv = project(Vh, rv, tv)[0]
    if v["sil"] is not None:
        for y, xb in zip(*v["sil"]):
            m = np.abs(uv[:, 1] - y) < 5
            out.append((uv[m, 0].min() if v["facing"] == "L" else uv[m, 0].max()) - xb if m.any() else 0.0)
    for side, y, xo in v["jaw"] or []:
        m = np.abs(uv[:, 1] - y) < 6
        out.append(((uv[m, 0].min() if side == "min" else uv[m, 0].max()) - xo) if m.any() else 0.0)
    return np.array(out) * SIL_W * 400 / v["size"]


def landmarks(w):
    return (L0 + np.einsum("p,kpc->kc", np.maximum(-w, 0), LD[:, :, 0, :])
            + np.einsum("p,kpc->kc", np.maximum(w, 0), LD[:, :, 1, :]))


def project(Lw, rv, tv):
    R, _ = cv2.Rodrigues(rv)
    Xc = (R @ (B @ (Lw - CEN).T)).T + tv
    return np.stack([F_PX * Xc[:, 0] / Xc[:, 2] + CX, F_PX * Xc[:, 1] / Xc[:, 2] + CY], 1), Xc, R


def weights(Lw, rv, tv, v):
    _, Xc, R = project(Lw, rv, tv)
    ncam = (R @ nB.T).T
    ray = Xc / np.linalg.norm(Xc, axis=1, keepdims=True)
    wt = np.clip((-(ncam * ray).sum(1) - 0.15) / 0.35, 0, 1)
    return np.where(is_lip, 0.0, wt) if not v["mouth_ok"] else wt


def umeyama(src, dst):
    ms, md = src.mean(0), dst.mean(0)
    S, Dm = src - ms, dst - md
    U, sg, Vt = np.linalg.svd(Dm.T @ S / len(src))
    E = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        E[2, 2] = -1
    R = U @ E @ Vt
    s = np.trace(np.diag(sg) @ E) / (S ** 2).sum(1).mean()
    return R, s, md - s * R @ ms


def init_pose(v):
    R, s, t = umeyama((B @ (L0 - CEN).T).T, v["obs"])
    Z = F_PX / s
    return cv2.Rodrigues(R)[0].ravel(), np.array([(t[0] - CX) / F_PX * Z, (t[1] - CY) / F_PX * Z, Z])


for v in views:
    v["rv"], v["tv"] = init_pose(v)

# ---- pose-only refinement at the neutral shape (visibility re-evaluated each pass)
w0 = np.zeros(P)
Lw0 = landmarks(w0)
for v in views:
    for _ in range(3):
        wt = weights(Lw0, v["rv"], v["tv"], v)
        res = least_squares(
            lambda x: ((project(Lw0, x[:3], x[3:])[0] - v["obs"][:, :2]) * wt[:, None] * (400 / v["size"])).ravel(),
            np.r_[v["rv"], v["tv"]], loss="soft_l1", f_scale=3.0)
        v["rv"], v["tv"] = res.x[:3], res.x[3:]


def view_rms(Lw, v):
    wt = weights(Lw, v["rv"], v["tv"], v)
    e = np.linalg.norm(project(Lw, v["rv"], v["tv"])[0] - v["obs"][:, :2], axis=1)
    return float(np.sqrt((wt * e ** 2).sum() / max(wt.sum(), 1e-9))) / v["size"] * 100, float(wt.sum())


before = {v["name"]: view_rms(Lw0, v) for v in views}
bad = [n for n, (e, s) in before.items() if e > 6.0 or s < 25]      # views the neutral head cannot explain at all
views = [v for v in views if v["name"] not in bad]

# warm start from an earlier fit and drop outline samples that disagree with it (wall clutter, hair, objects)
w_start, dropped_outline = w0, 0
INIT = os.environ.get("INIT_TAG")
if INIT:
    Fi = np.load(os.path.join(WORK, f"fit_{INIT}.npz"), allow_pickle=True)
    w_start = np.array([dict(zip([str(n) for n in Fi["names"]], Fi["w"])).get(n, 0.0) for n in names])   # by name: new modifiers start at 0
    pose = {str(n): (Fi["rv"][i], Fi["tv"][i]) for i, n in enumerate(Fi["view_names"])}
    Vh0 = head_vertices(w_start)
    for v in views:
        if v["name"] in pose:
            v["rv"], v["tv"] = pose[v["name"]]
        uv0 = project(Vh0, v["rv"], v["tv"])[0]
        if v["sil"] is not None:
            by, bx = v["sil"]
            keep = []
            for y, xb in zip(by, bx):
                m = np.abs(uv0[:, 1] - y) < 5
                keep.append(bool(m.any()) and abs((uv0[m, 0].min() if v["facing"] == "L" else uv0[m, 0].max()) - xb) < 18)
            keep = np.array(keep)
            dropped_outline += int((~keep).sum())
            v["sil"] = (by[keep], bx[keep]) if keep.sum() >= 6 else None
        if v["jaw"]:
            kept = []
            for side, y, xo in v["jaw"]:
                m = np.abs(uv0[:, 1] - y) < 6
                # jaw points come from landmarks (no wall clutter), so keep them even when the starting head is far narrower
                if m.any() and abs((uv0[m, 0].min() if side == "min" else uv0[m, 0].max()) - xo) < 70:
                    kept.append((side, y, xo))
            dropped_outline += len(v["jaw"]) - len(kept)
            v["jaw"] = kept
            print("jaw outline terms kept for", v["name"], len(kept), "of", len(JAW_R) + len(JAW_L))
NV = len(views)
pair = [(i, j) for i, a in enumerate(names) for j, b in enumerate(names) if a.endswith("-l") and b == a[:-2] + "-r"]


def unpack(x):
    return x[:P], x[P:P + 3 * NV].reshape(NV, 3), x[P + 3 * NV:].reshape(NV, 3)


WTS = [None] * NV


def residuals(x):
    w, rvs, tvs = unpack(x)
    Lw = landmarks(w)
    out = [((project(Lw, rvs[i], tvs[i])[0] - v["obs"][:, :2]) * WTS[i][:, None] * (400 / v["size"]) * v["vw"]).ravel()
           for i, v in enumerate(views)]
    if SIL_W > 0:
        Vh = head_vertices(w)
        out += [outline_residual(Vh, rvs[i], tvs[i], v) for i, v in enumerate(views) if v["sil"] is not None or v["jaw"]]
    out.append(RIDGE * w)
    out.append(SYM * np.array([w[i] - w[j] for i, j in pair]))
    return np.concatenate(out)


x = np.r_[w_start, np.concatenate([v["rv"] for v in views]), np.concatenate([v["tv"] for v in views])]
frozen = np.array([any(s in n for s in FREEZE) for n in names])
x[:P][frozen] = 0.0
lo = np.r_[np.where(frozen, -1e-6, -1.0), np.full(6 * NV, -np.inf)]
hi = np.r_[np.where(frozen, 1e-6, 1.0), np.full(6 * NV, np.inf)]
for outer in range(4):
    w, rvs, tvs = unpack(x)
    Lw = landmarks(w)
    WTS = [weights(Lw, rvs[i], tvs[i], v) for i, v in enumerate(views)]
    x = least_squares(residuals, x, bounds=(lo, hi), loss="soft_l1", f_scale=F_SCALE, max_nfev=25, x_scale="jac").x
w, rvs, tvs = unpack(x)
for i, v in enumerate(views):
    v["rv"], v["tv"] = rvs[i], tvs[i]
Lw = landmarks(w)
after = {v["name"]: view_rms(Lw, v) for v in views}

Vw = V0.copy()
Vw[vidx] += np.einsum("p,pvc->vc", np.maximum(-w, 0), D[:, 0]) + np.einsum("p,pvc->vc", np.maximum(w, 0), D[:, 1])
np.savez_compressed(os.path.join(WORK, f"fit_{TAG}.npz"), w=w, names=np.array(names), V=Vw.astype(np.float32),
                    view_names=np.array([v["name"] for v in views]), rv=rvs, tv=tvs, f_px=F_PX)
json.dump(dict(cen=CEN.tolist()), open(os.path.join(WORK, f"fit_{TAG}_cen.json"), "w"))
order = np.argsort(-np.abs(w))
report = dict(
    f_px=round(F_PX, 1), landmarks_used=int(len(sel)), views_used=[v["name"] for v in views], views_dropped=bad,
    rms_percent_of_face_size_before={k: round(e, 2) for k, (e, s) in before.items()},
    rms_percent_of_face_size_after={k: round(e, 2) for k, (e, s) in after.items()},
    mean_before=round(float(np.mean([e for e, s in before.values()])), 2),
    mean_after=round(float(np.mean([e for e, s in after.values()])), 2),
    saturated_params=int((np.abs(w) > 0.98).sum()), params=P,
    top_params=[(names[i], round(float(w[i]), 2)) for i in order[:14]])
json.dump(report, open(os.path.join(WORK, f"fit_{TAG}.json"), "w"), indent=1)

# overlay sheet: observed (green rings) vs fitted (red dots) landmarks on the photos
tiles = []
for v in views[:12]:
    img = Image.open(os.path.join(WORK, "unmirrored", v["name"])).convert("RGB")
    dr = ImageDraw.Draw(img)
    uv = project(Lw, v["rv"], v["tv"])[0]
    wt = weights(Lw, v["rv"], v["tv"], v)
    for (a, b), c in zip(v["obs"][:, :2], wt):
        if c > 0.3:
            dr.ellipse((a - 4, b - 4, a + 4, b + 4), outline=(0, 255, 0), width=2)
    for (a, b), c in zip(uv, wt):
        if c > 0.3:
            dr.ellipse((a - 3, b - 3, a + 3, b + 3), fill=(255, 40, 40))
    cx0, cy0, half = np.median(uv[:, 0]), np.median(uv[:, 1]), v["size"] * 0.85
    tile = img.crop((int(cx0 - half), int(cy0 - half), int(cx0 + half), int(cy0 + half))).resize((340, 340))
    ImageDraw.Draw(tile).text((6, 6), f"{v['name'][9:15]} {after[v['name']][0]:.1f}%", fill=(255, 255, 0))
    tiles.append(tile)
sheet = Image.new("RGB", (340 * 4, 340 * ((len(tiles) + 3) // 4)))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 4) * 340, (i // 4) * 340))
sheet.save(os.path.join(WORK, f"fit_{TAG}_overlay.jpg"), quality=88)

# outline overlay: photo boundary (yellow) vs fitted model silhouette (cyan)
Vh = head_vertices(w)
tiles = []
for v in views:
    if v["sil"] is None:
        continue
    img = Image.open(os.path.join(WORK, "unmirrored", v["name"])).convert("RGB")
    dr = ImageDraw.Draw(img)
    uv = project(Vh, v["rv"], v["tv"])[0]
    errs = []
    for y, xb in zip(*v["sil"]):
        m = np.abs(uv[:, 1] - y) < 5
        if m.any():
            xm = uv[m, 0].min() if v["facing"] == "L" else uv[m, 0].max()
            errs.append(xm - xb)
            dr.ellipse((xb - 5, y - 5, xb + 5, y + 5), fill=(255, 230, 0))
            dr.ellipse((xm - 5, y - 5, xm + 5, y + 5), outline=(0, 255, 255), width=3)
    cx0, cy0, half = float(v["sil"][1].mean()), float(v["sil"][0].mean()), v["size"] * 0.85
    tile = img.crop((int(cx0 - half), int(cy0 - half), int(cx0 + half), int(cy0 + half))).resize((340, 340))
    ImageDraw.Draw(tile).text((6, 6), f"{v['name'][9:15]} sil rms {np.sqrt(np.mean(np.square(errs))):.1f}px", fill=(255, 255, 0))
    tiles.append(tile)
if tiles:
    sheet = Image.new("RGB", (340 * 4, 340 * ((len(tiles) + 3) // 4)))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 4) * 340, (i // 4) * 340))
    sheet.save(os.path.join(WORK, f"fit_{TAG}_outline.jpg"), quality=88)
print(json.dumps({k: v for k, v in report.items() if k != "views_used"}, indent=1))
