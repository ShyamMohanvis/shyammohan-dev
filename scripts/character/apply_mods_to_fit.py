"""Make a new fit file (DST_TAG) from an existing one (SRC_TAG) with hand-chosen modifier values applied to the vertices.

usage: apply_mods_to_fit.py SRC_TAG DST_TAG "name=value;name=value"      env FIT_WORK
These values are chosen by eye against the photographs (eyes, ears); they are NOT produced by the optimiser.
Camera poses are kept: only local eyelid/ear geometry moves.
"""
import json
import os
import shutil
import sys

import numpy as np

W = os.environ["FIT_WORK"]
src, dst, spec = sys.argv[1:4]
F = np.load(os.path.join(W, f"fit_{src}.npz"), allow_pickle=True)
T = np.load(os.path.join(W, "face_targets.npz"), allow_pickle=True)
names, D, vidx = [str(n) for n in T["names"]], T["D"].astype(np.float64) * 0.1, T["vidx"]
fit_names = [str(n) for n in F["names"]]
w = dict(zip(fit_names, map(float, F["w"])))
V = F["V"].astype(np.float64).copy()
for item in [s for s in spec.split(";") if s]:
    k, v = item.split("=")
    k, new = k.strip(), float(v)
    i, old = names.index(k), w.get(k, 0.0)
    f = lambda x: np.maximum(x, 0) * D[i, 1] + np.maximum(-x, 0) * D[i, 0]
    V[vidx] += f(new) - f(old)
    w[k] = new
out = {k: F[k] for k in F.files}
out["V"] = V.astype(np.float32)
out["w"] = np.array([w.get(n, 0.0) for n in fit_names])
np.savez_compressed(os.path.join(W, f"fit_{dst}.npz"), **out)
shutil.copy(os.path.join(W, f"fit_{src}_cen.json"), os.path.join(W, f"fit_{dst}_cen.json"))
json.dump(dict(derived_from=src, manual_modifiers=spec), open(os.path.join(W, f"fit_{dst}.json"), "w"), indent=1)
print(f"fit_{dst}.npz written from {src}; {len([s for s in spec.split(';') if s])} manual modifier values; max vertex move "
      f"{np.abs(V - F['V']).max() * 1000:.1f} mm")
