"""Camera pose of a photo that was NOT part of the fit (e.g. glasses on), by robust PnP against the fitted head.

usage: pose_extra.py TAG PHOTO_KEY LANDMARKS.json LANDMARK_FILE_KEY      env FIT_WORK
Writes/updates extra_poses_<TAG>.json using the fit's convention  X_cv = R * B * (P - cen) + t.
"""
import json
import math
import os
import sys

import cv2
import numpy as np

W = os.environ["FIT_WORK"]
tag, photo_key, lm_json, lm_key = sys.argv[1:5]
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
F = np.load(os.path.join(W, f"fit_{tag}.npz"), allow_pickle=True)
V = F["V"].astype(float)
cen = np.array(json.load(open(os.path.join(W, f"fit_{tag}_cen.json")))["cen"])
LM = np.load(os.path.join(W, "landmark_map.npz"))
OVAL = {10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136,
        172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109}
BROWS = {46, 53, 52, 65, 55, 70, 63, 105, 66, 107, 276, 283, 282, 295, 285, 300, 293, 334, 296, 336}
sel = np.array([k for k in np.flatnonzero(LM["ok"] & (LM["spread"] < 0.004) & (LM["nviews"] >= 4)) if k not in OVAL and k not in BROWS])
P3 = np.einsum("kc,kcx->kx", LM["bary"][sel], V[LM["tri"][sel]])
obs = np.array(json.load(open(lm_json))[lm_key]["landmarks"])[sel][:, :2]
f = float(F["f_px"])
K = np.array([[f, 0, 768], [0, f, 1024], [0, 0, 1]], float)
ok, rvec, tvec, inl = cv2.solvePnPRansac(P3.astype(np.float64), obs.astype(np.float64), K, None, reprojectionError=6.0, iterationsCount=500)
rvec, tvec = cv2.solvePnPRefineLM(P3[inl[:, 0]], obs[inl[:, 0]], K, None, rvec, tvec)
proj = cv2.projectPoints(P3, rvec, tvec, K, None)[0][:, 0]
err = np.linalg.norm(proj - obs, axis=1)
Rp = cv2.Rodrigues(rvec)[0]
R = Rp @ B.T                      # R_pnp = R B  ->  R = R_pnp B^T
t = tvec.ravel() + Rp @ cen       # t_pnp = t - R B cen
path = os.path.join(W, f"extra_poses_{tag}.json")
d = json.load(open(path)) if os.path.exists(path) else {}
d[photo_key] = dict(rv=cv2.Rodrigues(R)[0].ravel().tolist(), tv=t.tolist())
json.dump(d, open(path, "w"))
size = max(np.ptp(obs[:, 0]), np.ptp(obs[:, 1]))
print(f"{photo_key}: inliers {len(inl)}/{len(sel)}, median reprojection error {np.median(err):.1f}px ({np.median(err) / size * 100:.2f}% of face size)")
