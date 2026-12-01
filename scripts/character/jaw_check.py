"""Jaw/lower-face width check on the frontal photos: positive = fitted head is NARROWER than the photo at the jaw outline.

usage: jaw_check.py TAG [TAG ...]     env FIT_WORK
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
tags = sys.argv[1:]
sys.argv = ["fit_head.py", "probe"]
src = open(os.path.join(HERE, "fit_head.py")).read().split("# ---- pose-only refinement")[0]
ns = {"__name__": "fitlib"}
exec(compile(src, "fit_head_setup", "exec"), ns)
W, names, project, head_vertices, views = ns["WORK"], ns["names"], ns["project"], ns["head_vertices"], ns["views"]
for tag in tags:
    F = np.load(os.path.join(W, f"fit_{tag}.npz"), allow_pickle=True)
    fn = {str(n): i for i, n in enumerate(F["view_names"])}
    w = np.array([dict(zip([str(n) for n in F["names"]], F["w"])).get(n, 0.0) for n in names])
    Vh = head_vertices(w)
    out = []
    for v in views:
        if v["jaw"] is None or v["name"] not in fn:
            continue
        i = fn[v["name"]]
        uv = project(Vh, F["rv"][i], F["tv"][i])[0]
        d = []
        for side, y, xo in v["jaw"]:
            m = np.abs(uv[:, 1] - y) < 6
            if m.any():
                xm = uv[m, 0].min() if side == "min" else uv[m, 0].max()
                d.append((xm - xo) if side == "min" else (xo - xm))
        out.append((v["name"][9:15], round(float(np.mean(d)), 1), round(float(np.mean(d)) / v["size"] * 100, 1)))
    print(tag, "jaw narrower-than-photo (px, % of face size):", out)
