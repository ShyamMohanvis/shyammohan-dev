"""Feature proportions (relative to inter-pupil distance): photo landmarks vs the fitted model projected through the fit's camera.

usage: proportions.py TAG   (env FIT_WORK)   -> prints a table and writes proportions_<TAG>.json
"""
import json
import os
import sys

import numpy as np

W, TAG = os.environ["FIT_WORK"], sys.argv[1]
F = np.load(os.path.join(W, f"fit_{TAG}.npz"), allow_pickle=True)
LM = np.load(os.path.join(W, "landmark_map.npz"))
det = json.load(open(os.path.join(W, "photo_landmarks.json")))
V = F["V"].astype(float)
cen = np.array(json.load(open(os.path.join(W, f"fit_{TAG}_cen.json")))["cen"])
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
f = float(F["f_px"])
vn = [str(n) for n in F["view_names"]]
FRONT = ["20260105_153113.jpg", "20260105_153107.jpg", "20260105_153221.jpg"]
METRICS = {"eye width R (33-133)": (33, 133), "eye width L (362-263)": (362, 263), "nose width (98-327)": (98, 327),
           "mouth width (61-291)": (61, 291), "lip height (0-17)": (0, 17), "nose length (168-2)": (168, 2)}


def rod(r):
    th = np.linalg.norm(r)
    k = r / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def model_pts(i, ids):
    R, t = rod(F["rv"][i]), F["tv"][i]
    out = {}
    for k in ids:
        p = (LM["bary"][k][:, None] * V[LM["tri"][k]]).sum(0)
        X = R @ (B @ (p - cen)) + t
        out[k] = np.array([f * X[0] / X[2] + 768, f * X[1] / X[2] + 1024])
    return out


ids = sorted({468, 473} | {k for ab in METRICS.values() for k in ab})
result, errs = {}, []
print(f"{'metric / IPD (photo vs model)':32}", *(f"{n[9:15]:>15}" for n in FRONT))
for label, (a, b) in METRICS.items():
    row = []
    for n in FRONT:
        i = vn.index(n)
        obs, mp = np.array(det[n]["landmarks"])[:, :2], model_pts(i, ids)
        ro = np.linalg.norm(obs[a] - obs[b]) / np.linalg.norm(obs[468] - obs[473])
        rm = np.linalg.norm(mp[a] - mp[b]) / np.linalg.norm(mp[468] - mp[473])
        row.append((ro, rm))
        if n != "20260105_153221.jpg" or "mouth" not in label:       # smiling view excluded for mouth metrics
            errs.append(abs(rm - ro) / ro)
    result[label] = [(round(a_, 3), round(b_, 3)) for a_, b_ in row]
    print(f"{label:32}", *(f"{a_:.2f} vs {b_:.2f}".rjust(15) for a_, b_ in row))
print(f"mean relative proportion error: {100 * np.mean(errs):.1f}%")
json.dump(dict(metrics=result, mean_relative_error=float(np.mean(errs))), open(os.path.join(W, f"proportions_{TAG}.json"), "w"), indent=1)
