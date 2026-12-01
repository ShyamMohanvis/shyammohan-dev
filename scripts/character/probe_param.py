"""Probe: how does the fit error respond when one modifier is moved?  (diagnosis only; uses the setup half of fit_head.py)

usage: probe_param.py TAG PARAM_SUBSTRING v1 v2 ...     env FIT_WORK
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
tag, key, *vals = sys.argv[1:]
sys.argv = ["fit_head.py", "probe"]
src = open(os.path.join(HERE, "fit_head.py")).read().split("# ---- pose-only refinement")[0]
ns = {"__name__": "fitlib"}
exec(compile(src, "fit_head_setup", "exec"), ns)
W = ns["WORK"]
names, landmarks, project, weights, views, sel = ns["names"], ns["landmarks"], ns["project"], ns["weights"], ns["views"], ns["sel"]
F = np.load(os.path.join(W, f"fit_{tag}.npz"), allow_pickle=True)
fn = {str(n): i for i, n in enumerate(F["view_names"])}
wfit = np.array([dict(zip([str(n) for n in F["names"]], F["w"])).get(n, 0.0) for n in names])
views = [v for v in views if v["name"] in fn]
for v in views:
    i = fn[v["name"]]
    v["rv"], v["tv"] = F["rv"][i], F["tv"][i]
pi = [i for i, n in enumerate(names) if key in n]
print("params matched:", [names[i] for i in pi])
idx = {k: int(np.flatnonzero(sel == k)[0]) for k in (61, 291, 98, 327, 468, 473)}
FRONT = ("20260105_153113.jpg", "20260105_153107.jpg")


def evaluate(w):
    Lw = landmarks(w)
    allerr, fronterr, ratios = [], [], []
    for v in views:
        wt = weights(Lw, v["rv"], v["tv"], v)
        uv = project(Lw, v["rv"], v["tv"])[0]
        e = np.linalg.norm(uv - v["obs"][:, :2], axis=1)
        rms = float(np.sqrt((wt * e ** 2).sum() / max(wt.sum(), 1e-9))) / v["size"] * 100
        allerr.append(rms)
        if v["name"] in FRONT:
            fronterr.append(rms)
            ipd = np.linalg.norm(uv[idx[468]] - uv[idx[473]])
            ratios.append((np.linalg.norm(uv[idx[61]] - uv[idx[291]]) / ipd, np.linalg.norm(uv[idx[98]] - uv[idx[327]]) / ipd,
                           np.linalg.norm(v["obs"][idx[61], :2] - v["obs"][idx[291], :2]) / np.linalg.norm(v["obs"][idx[468], :2] - v["obs"][idx[473], :2]),
                           np.linalg.norm(v["obs"][idx[98], :2] - v["obs"][idx[327], :2]) / np.linalg.norm(v["obs"][idx[468], :2] - v["obs"][idx[473], :2])))
    r = np.mean(ratios, axis=0)
    return np.mean(allerr), np.mean(fronterr), r


print(f"{'value':>6} {'all-views err%':>15} {'front err%':>11} {'mouth w/ipd model|photo':>25} {'nose w/ipd model|photo':>24}")
for val in vals:
    w = wfit.copy()
    for i in pi:
        w[i] = float(val)
    a, f, r = evaluate(w)
    print(f"{float(val):6.2f} {a:15.2f} {f:11.2f} {r[0]:12.2f} | {r[2]:.2f} {r[1]:12.2f} | {r[3]:.2f}")
