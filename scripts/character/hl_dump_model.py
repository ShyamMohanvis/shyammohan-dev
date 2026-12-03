"""Headless Blender: dump the MPFB2 male base mesh and every face-modifier delta to numpy for photo fitting.

env: FIT_WORK = output directory.  Output: model_v0.npz (mesh, uv, groups) and face_targets.npz (linear face model).
"""
import gzip
import inspect
import json
import os
import sys
import traceback

import addon_utils
import bpy
import numpy as np

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=False, persistent=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

WORK = os.environ["FIT_WORK"]
os.makedirs(WORK, exist_ok=True)
TARGETS = os.path.join(os.path.dirname(sys.modules[MOD].__file__), "data", "targets")
FACE_GROUPS = ["head", "forehead", "eyebrows", "eyes", "nose", "mouth", "chin", "cheek", "ears", "neck", "asym"]
log = {}

# ---- macro baseline: adult male, everything else neutral
md = TargetService.get_default_macro_info_dict()
log["default_macro_dict"] = md
md = dict(md, gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5)
base = HumanService.create_human(macro_detail_dict=md)
me = base.data
n = len(me.vertices)
sk = me.shape_keys
log.update(object=base.name, verts=n, shape_keys=[k.name for k in sk.key_blocks] if sk else [],
           modifiers=[(m.type, getattr(m, "vertex_group", None), getattr(m, "invert_vertex_group", None)) for m in base.modifiers])


def mixed_positions():
    """Basis + sum(value * (key - basis)) without evaluating modifiers (the MASK would drop helper vertices)."""
    basis = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get("co", basis)
    out = basis.copy()
    if sk:
        ref = np.empty(n * 3, dtype=np.float64)
        sk.reference_key.data.foreach_get("co", ref)
        out = ref.copy()
        for kb in sk.key_blocks:
            if kb == sk.reference_key or kb.mute or kb.value == 0.0:
                continue
            co = np.empty(n * 3, dtype=np.float64)
            kb.data.foreach_get("co", co)
            out += kb.value * (co - ref)
    return out.reshape(-1, 3)


V0 = mixed_positions()
head_h = float(V0[:, 2].max() - V0[:, 2].min())
log["height_m"] = round(head_h, 3)

polys = [list(p.vertices) for p in me.polygons]
uv = me.uv_layers.active
loop_uv = np.empty(len(me.loops) * 2)
uv.data.foreach_get("uv", loop_uv)
loop_uv = loop_uv.reshape(-1, 2)
vg_names = [g.name for g in base.vertex_groups]
membership = {}
for g in base.vertex_groups:
    idx = [v.index for v in me.vertices if any(vg.group == g.index and vg.weight > 0.5 for vg in v.groups)]
    membership[g.name] = np.array(idx, dtype=np.int32)
mask_vg = next((m.vertex_group for m in base.modifiers if m.type == "MASK"), None)
log["mask_vertex_group"] = mask_vg
log["groups_of_interest"] = {k: len(v) for k, v in membership.items() if any(s in k.lower() for s in ("head", "eye", "body", "helper", "teeth", "tongue", "hair", "lash", "brow", "mhmask"))}

poly_flat = np.concatenate([np.array(p, dtype=np.int32) for p in polys])
poly_len = np.array([len(p) for p in polys], dtype=np.int32)
loop_vert = np.empty(len(me.loops), dtype=np.int32)
me.loops.foreach_get("vertex_index", loop_vert)
np.savez_compressed(
    os.path.join(WORK, "model_v0.npz"), V0=V0.astype(np.float32), poly_flat=poly_flat, poly_len=poly_len,
    loop_uv=loop_uv.astype(np.float32), loop_vert=loop_vert,
    visible=(membership[mask_vg] if mask_vg in membership else np.arange(n)),
    group_names=np.array(list(membership.keys())),
    **{"g__" + k: v for k, v in membership.items() if any(s in k.lower() for s in ("head", "eye", "mhmask", "helper", "body", "joint-head"))})

# ---- linear face model from the modifier catalogue
cfg = json.load(open(os.path.join(TARGETS, "target.json")))
index = {}
for root, _, files in os.walk(TARGETS):
    for f in files:
        if f.endswith(".target.gz"):
            index[f[:-len(".target.gz")]] = os.path.join(root, f)


def read_target(name):
    if not name or name not in index:
        return None
    ids, vals = [], []
    with gzip.open(index[name], "rt") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a = line.split()
            ids.append(int(a[0]))
            vals.append((float(a[1]), float(a[2]), float(a[3])))
    return np.array(ids, dtype=np.int32), np.array(vals, dtype=np.float32)


params = []
for g in FACE_GROUPS:
    for c in cfg[g]["categories"]:
        o = c.get("opposites")
        if not o:
            log.setdefault("categories_without_opposites", []).append((g, c.get("name"), sorted(c.keys())))
            continue
        sides = ("left", "right") if c["has_left_and_right"] else (None,)
        for s in sides:
            neg = o[f"negative-{s}"] if s else o["negative-unsided"]
            pos = o[f"positive-{s}"] if s else o["positive-unsided"]
            params.append(dict(group=g, name=c["name"], side=(s[0] if s else ""), neg=neg, pos=pos))
kept, missing = [], []
sparse = []
for p in params:
    tn, tp = read_target(p["neg"]), read_target(p["pos"])
    if tn is None and tp is None:
        missing.append(p["name"] + p["side"])
        continue
    kept.append(p)
    sparse.append((tn, tp))
union = np.unique(np.concatenate([t[0] for pair in sparse for t in pair if t is not None]))
pos_of = {int(v): i for i, v in enumerate(union)}
D = np.zeros((len(kept), 2, len(union), 3), dtype=np.float32)   # [param, 0=negative 1=positive, vertex, xyz]
for i, pair in enumerate(sparse):
    for j, t in enumerate(pair):
        if t is not None:
            D[i, j, [pos_of[int(v)] for v in t[0]]] = t[1]
np.savez_compressed(os.path.join(WORK, "face_targets.npz"), D=D, vidx=union,
                    names=np.array([f"{p['group']}/{p['name']}{('-' + p['side']) if p['side'] else ''}" for p in kept]),
                    sides=np.array([p["side"] for p in kept]))
log.update(params=len(kept), params_missing=missing[:10], union_vertices=int(len(union)),
           max_abs_delta=round(float(np.abs(D).max()), 4))

# ---- unit check: does MPFB's own loader agree with  V0 + 0.1 * D ?
try:
    probe = next(i for i, p in enumerate(kept) if p["name"].startswith("nose-width") and p["side"] == "")
    path = index[kept[probe]["pos"]]
    log["load_target_signature"] = str(inspect.signature(TargetService.load_target))
    TargetService.load_target(base, path, weight=1.0, name="probe_pos")
    after = mixed_positions()
    mine = np.zeros_like(V0)
    mine[union] = D[probe, 1] * 0.1
    got = after - V0
    log["unit_check"] = dict(target=kept[probe]["pos"], mpfb_max=float(np.abs(got).max()), mine_x0p1_max=float(np.abs(mine).max()),
                             max_abs_diff=float(np.abs(got - mine).max()))
except Exception as exc:
    log["unit_check"] = "ERROR " + repr(exc)
    log["unit_check_tb"] = traceback.format_exc()[-600:]
print("RESULT_JSON " + json.dumps(log, default=str))
