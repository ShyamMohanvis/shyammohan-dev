"""Headless Blender: assemble head_fit_v04 -- fitted mesh + photo-baked skin + eyes + brows/lashes + curly hair + glasses,
save the .blend, and render the identical-camera comparison views.

env: FIT_WORK, TAG (fit), TEXTURE (albedo png), OUT_BLEND, OUT_RENDERS, SCALE (render scale), SAMPLES, HAIR (1/0), GLASSES (1/0),
     VIEWS (comma list of keys: front,left34,profile,glasses_front), STAGE_NAME
Everything is built from measurements (fitted modifiers, photo landmarks, estimated cameras). No AI-generated references.
"""
import json
import math
import os

import addon_utils
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=False, persistent=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

E = os.environ
WORK, TAG = E["FIT_WORK"], E.get("TAG", "v04")
TEXTURE, OUT_BLEND, OUT_R = E["TEXTURE"], E["OUT_BLEND"], E["OUT_RENDERS"]
SCALE, SAMPLES = float(E.get("SCALE", 0.5)), int(E.get("SAMPLES", 96))
DO_HAIR, DO_GLASSES = E.get("HAIR", "1") == "1", E.get("GLASSES", "1") == "1"
PREFIX = E.get("PREFIX", "head_v05")
EYE_FWD = float(E.get("EYE_FWD", 0.0012))   # eyeballs moved forward to fill the fitted socket
VIEWS = [s for s in E.get("VIEWS", "front,left34,profile").split(",") if s]
os.makedirs(OUT_R, exist_ok=True)
rng = np.random.default_rng(11)
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)

M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
F = np.load(os.path.join(WORK, f"fit_{TAG}.npz"), allow_pickle=True)
V = F["V"].astype(np.float64)
EXTRA = {}
for item in [s for s in os.environ.get("EXTRA_MODS", "").split(";") if s]:
    k_, v_ = item.split("=")
    EXTRA[k_.strip()] = float(v_)
if EXTRA:
    T_ = np.load(os.path.join(WORK, "face_targets.npz"), allow_pickle=True)
    nm_ = [str(n) for n in T_["names"]]
    D_ = T_["D"].astype(np.float64) * 0.1
    vi_ = T_["vidx"]
    wfit_ = dict(zip([str(n) for n in F["names"]], map(float, F["w"])))
    dV_ = np.zeros_like(V)
    for k_, new_ in EXTRA.items():
        i_, old_ = nm_.index(k_), wfit_.get(k_, 0.0)
        dV_[vi_] += (max(new_, 0) * D_[i_, 1] + max(-new_, 0) * D_[i_, 0]) - (max(old_, 0) * D_[i_, 1] + max(-old_, 0) * D_[i_, 0])
    V = V + dV_
cen = np.array(json.load(open(os.path.join(WORK, f"fit_{TAG}_cen.json")))["cen"])
f_px = float(F["f_px"])
det = json.load(open(os.path.join(WORK, "photo_landmarks.json")))
view_names = [str(n) for n in F["view_names"]]


def rodrigues(r):
    th = float(np.linalg.norm(r))
    if th < 1e-12:
        return np.eye(3)
    k = np.asarray(r, float) / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


def pose_of(name):
    """(R, t) of a photo from the fit, or from extra_poses.json (photos not used in the fit, e.g. with glasses)."""
    if name in view_names:
        i = view_names.index(name)
        return rodrigues(F["rv"][i]), F["tv"][i]
    ex = json.load(open(os.path.join(WORK, f"extra_poses_{TAG}.json")))[name]
    return rodrigues(ex["rv"]), np.array(ex["tv"])


# ------------------------------------------------------------------ mesh
md = dict(TargetService.get_default_macro_info_dict(), gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5)
base = HumanService.create_human(macro_detail_dict=md, mask_helpers=True)
base.name = "Shyam_head_v04"
me = base.data
base.shape_key_clear()
me.vertices.foreach_set("co", V.astype(np.float32).ravel())
me.update()
for p in me.polygons:
    p.use_smooth = True
base["fit_tag"] = TAG
base["note"] = "Photo-fitted MPFB2 head, photo-baked skin, procedural eyes/brows/hair/glasses. Not a scan. Lighting is baked into the albedo."
for name, w in zip(F["names"], F["w"]):
    base[f"mod:{name}"] = float(w)
vis = set(int(i) for i in M["visible"])
polys, off = [], 0
for ln in M["poly_len"]:
    polys.append(M["poly_flat"][off:off + ln])
    off += ln
all_tris = [(int(p[0]), int(p[k]), int(p[k + 1])) for p in polys if all(int(v) in vis for v in p) for k in range(1, len(p) - 1)]
bvh = BVHTree.FromPolygons([Vector(v) for v in V], all_tris, all_triangles=True)
tri_arr = np.array(all_tris)

el, er = V[M["g__helper-l-eye"]], V[M["g__helper-r-eye"]]
cl, cr = el.mean(axis=0), er.mean(axis=0)
R_EYE = 0.0124      # eyeball radius (slightly generous so the globe fills the fitted socket); the 33 mm helper mesh is only a fitting placeholder (MakeHuman scales it down)
z_e = float((cl[2] + cr[2]) / 2)


def surface_hit(rv_t, uv):
    """Ray from a photo camera through pixel uv onto the fitted head -> (point, normal) or None."""
    R, t = rv_t
    C = cen - B.T @ R.T @ t
    d_cv = np.array([(uv[0] - 768) / f_px, (uv[1] - 1024) / f_px, 1.0])
    d = B.T @ R.T @ (d_cv / np.linalg.norm(d_cv))
    loc, nor, idx, dist = bvh.ray_cast(Vector(C), Vector(d))
    return (np.array(loc), np.array(nor)) if loc is not None else None


# ------------------------------------------------------------------ materials
def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def setin(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


def skin_material():
    m = bpy.data.materials.new("skin_photo")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf = N(nt, "ShaderNodeBsdfPrincipled")
    img = bpy.data.images.load(TEXTURE)
    img.colorspace_settings.name = "sRGB"
    img.pack()
    tex = N(nt, "ShaderNodeTexImage", image=img, interpolation="Cubic")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tc = N(nt, "ShaderNodeTexCoord")
    # roughness variation: broad blotches plus fine grain
    noise_r = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D"); noise_r.inputs["Scale"].default_value = 55; noise_r.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], noise_r.inputs["Vector"])
    rmap = N(nt, "ShaderNodeMapRange"); rmap.inputs["To Min"].default_value = 0.36; rmap.inputs["To Max"].default_value = 0.62
    nt.links.new(noise_r.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    # pores (Voronoi cells) + skin grain (fine noise) as a bump
    vor = N(nt, "ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1"); vor.inputs["Scale"].default_value = 1750
    warp = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D"); warp.inputs["Scale"].default_value = 160; warp.inputs["Detail"].default_value = 2
    wadd = N(nt, "ShaderNodeVectorMath", operation="ADD")
    wmul = N(nt, "ShaderNodeVectorMath", operation="SCALE"); wmul.inputs["Scale"].default_value = 0.0016   # break up the regular cell grid
    nt.links.new(tc.outputs["Object"], warp.inputs["Vector"]); nt.links.new(warp.outputs["Color"], wmul.inputs[0])
    nt.links.new(tc.outputs["Object"], wadd.inputs[0]); nt.links.new(wmul.outputs[0], wadd.inputs[1])
    nt.links.new(wadd.outputs[0], vor.inputs["Vector"])
    pore = N(nt, "ShaderNodeMapRange"); pore.inputs["From Min"].default_value = 0.0; pore.inputs["From Max"].default_value = 0.35
    nt.links.new(vor.outputs["Distance"], pore.inputs["Value"])
    grain = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D"); grain.inputs["Scale"].default_value = 3200; grain.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
    mix = N(nt, "ShaderNodeMath", operation="ADD")
    mulp = N(nt, "ShaderNodeMath", operation="MULTIPLY"); mulp.inputs[1].default_value = 0.40
    mulg = N(nt, "ShaderNodeMath", operation="MULTIPLY"); mulg.inputs[1].default_value = 0.35
    nt.links.new(pore.outputs["Result"], mulp.inputs[0]); nt.links.new(grain.outputs["Fac"], mulg.inputs[0])
    nt.links.new(mulp.outputs[0], mix.inputs[0]); nt.links.new(mulg.outputs[0], mix.inputs[1])
    bump = N(nt, "ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(mix.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    setin(bsdf, "Subsurface Weight", 0.55)
    setin(bsdf, "Subsurface Radius", (1.0, 0.38, 0.24))
    setin(bsdf, "Subsurface Scale", 0.0037)
    setin(bsdf, "Specular IOR Level", 0.5)
    setin(bsdf, "Coat Weight", 0.04)
    setin(bsdf, "Coat Roughness", 0.3)
    # below the neck the mesh turns into a black stand-in for the turtleneck seen in the photos (soft transition in object-space z)
    dark = N(nt, "ShaderNodeBsdfPrincipled")
    setin(dark, "Base Color", (0.016, 0.016, 0.018, 1))
    setin(dark, "Roughness", 0.85)
    sepz = N(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sepz.inputs[0])
    fac = N(nt, "ShaderNodeMapRange"); fac.clamp = True
    fac.inputs["From Min"].default_value = z_e - 0.185 + 0.014; fac.inputs["From Max"].default_value = z_e - 0.185 - 0.014
    nt.links.new(sepz.outputs["Z"], fac.inputs["Value"])
    mixs = N(nt, "ShaderNodeMixShader")
    nt.links.new(fac.outputs["Result"], mixs.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mixs.inputs[1]); nt.links.new(dark.outputs["BSDF"], mixs.inputs[2])
    nt.links.new(mixs.outputs["Shader"], out.inputs["Surface"])
    return m


def eye_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf = N(nt, "ShaderNodeBsdfPrincipled")
    tc = N(nt, "ShaderNodeTexCoord")
    nrm = N(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    dot = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT"); dot.inputs[1].default_value = (0, -1, 0)
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    # iris fibres: noise stretched with the angle around the gaze axis
    sep = N(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(nrm.outputs[0], sep.inputs[0])
    ang = N(nt, "ShaderNodeMath", operation="ARCTAN2")
    nt.links.new(sep.outputs["X"], ang.inputs[0]); nt.links.new(sep.outputs["Z"], ang.inputs[1])
    fib = N(nt, "ShaderNodeTexNoise", noise_dimensions="2D"); fib.inputs["Scale"].default_value = 18; fib.inputs["Detail"].default_value = 3
    comb = N(nt, "ShaderNodeCombineXYZ")
    nt.links.new(ang.outputs[0], comb.inputs["X"]); nt.links.new(dot.outputs["Value"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], fib.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.60, 0.56, 0.53, 1)    # sclera
    e1 = ramp.color_ramp.elements.new(0.862); e1.color = (0.012, 0.007, 0.004, 1)                           # limbal ring
    e2 = ramp.color_ramp.elements.new(0.876); e2.color = (0.026, 0.013, 0.007, 1)                           # iris (dark brown)
    e3 = ramp.color_ramp.elements.new(0.955); e3.color = (0.055, 0.027, 0.012, 1)                              # lighter collarette
    e4 = ramp.color_ramp.elements.new(0.978); e4.color = (0.003, 0.003, 0.003, 1)                           # pupil
    nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    mixc = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mixc.inputs["Factor"].default_value = 0.6
    nt.links.new(ramp.outputs["Color"], mixc.inputs["A"])
    fibc = N(nt, "ShaderNodeMapRange"); fibc.inputs["To Min"].default_value = 0.7; fibc.inputs["To Max"].default_value = 1.25
    nt.links.new(fib.outputs["Fac"], fibc.inputs["Value"])
    fcol = N(nt, "ShaderNodeCombineXYZ")
    for ch in ("X", "Y", "Z"):
        nt.links.new(fibc.outputs["Result"], fcol.inputs[ch])
    nt.links.new(fcol.outputs[0], mixc.inputs["B"])
    nt.links.new(mixc.outputs["Result"], bsdf.inputs["Base Color"])
    setin(bsdf, "Roughness", 0.18)
    setin(bsdf, "Subsurface Weight", 0.1)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def glass_material(name, ior=1.376, tint=(1, 1, 1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    g = N(nt, "ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = ior; g.inputs["Roughness"].default_value = 0.0
    g.inputs["Color"].default_value = tint
    nt.links.new(g.outputs["BSDF"], out.inputs["Surface"])
    return m


def solid_material(name, color, rough=0.3, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    setin(b, "Specular IOR Level", spec)
    return m


skin = skin_material()
me.materials.clear()
me.materials.append(skin)
for p in me.polygons:
    p.material_index = 0

# ------------------------------------------------------------------ eyes
def make_eye(name, centre):
    centre = np.asarray(centre) + np.array([0, -EYE_FWD, 0])
    bm_ = __import__("bmesh").new()
    __import__("bmesh").ops.create_uvsphere(bm_, u_segments=48, v_segments=24, radius=R_EYE)
    mesh = bpy.data.meshes.new(name)
    bm_.to_mesh(mesh)
    bm_.free()
    for p in mesh.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, mesh)
    ob.location = Vector(centre)
    bpy.context.scene.collection.objects.link(ob)
    mesh.materials.append(eye_material(name + "_mat"))
    # cornea dome: a smaller glass sphere bulging 1.3 mm beyond the globe
    bm2 = __import__("bmesh").new()
    r_c = 0.0078
    __import__("bmesh").ops.create_uvsphere(bm2, u_segments=40, v_segments=20, radius=r_c)
    cm = bpy.data.meshes.new(name + "_cornea")
    bm2.to_mesh(cm)
    bm2.free()
    for p in cm.polygons:
        p.use_smooth = True
    co = bpy.data.objects.new(name + "_cornea", cm)
    co.location = Vector(centre) + Vector((0, -(R_EYE - r_c + 0.0013), 0))
    bpy.context.scene.collection.objects.link(co)
    cm.materials.append(glass_material(name + "_cornea_mat"))
    return ob, co


eye_objs = [make_eye("Eye_L", cl), make_eye("Eye_R", cr)]


# ------------------------------------------------------------------ strands (brows, lashes, hair) as Curves
def curves_object(name, strands, radii, material):
    counts = [len(s) for s in strands]
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves(counts)
    pos = np.concatenate(strands).astype(np.float32).ravel()
    hc.points.foreach_set("position", pos)
    rad = np.concatenate([np.full(len(s), r) if np.isscalar(r) else r for s, r in zip(strands, radii)]).astype(np.float32)
    hc.points.foreach_set("radius", rad)
    hc.surface = base
    hc.materials.append(material)
    ob = bpy.data.objects.new(name, hc)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def hair_material(name, melanin=1.0, rough=0.32, color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    h = N(nt, "ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"                  # direct colour: black hair without the red cast of the melanin model
    setin(h, "Color", color or (0.005, 0.0045, 0.0045, 1))
    setin(h, "Roughness", rough)
    setin(h, "Radial Roughness", 0.22)
    setin(h, "Coat", 0.0)
    setin(h, "Random Roughness", 0.15)
    setin(h, "Random Color", 0.0)
    nt.links.new(h.outputs["BSDF"], out.inputs["Surface"])
    return m


front_pose = pose_of("20260105_153113.jpg")
front_lm = np.array(det["20260105_153113.jpg"]["landmarks"])[:, :2]
BROW = {"R": ([70, 63, 105, 66, 107], [46, 53, 52, 65, 55]), "L": ([300, 293, 334, 296, 336], [276, 283, 282, 295, 285])}
brow_strands, brow_pts = [], {}
for side, (upper, lower) in BROW.items():
    up, lo = front_lm[upper], front_lm[lower]
    for _ in range(380):
        t, s = rng.uniform(0, 1), rng.uniform(0.0, 1.0)
        fu = np.array([np.interp(t * (len(up) - 1), np.arange(len(up)), up[:, c]) for c in (0, 1)])
        fl = np.array([np.interp(t * (len(lo) - 1), np.arange(len(lo)), lo[:, c]) for c in (0, 1)])
        # brow runs medial (low index) -> lateral; hairs rise at the medial end and lie flat/down laterally
        hit = surface_hit(front_pose, fl + (fu - fl) * s)
        if hit is None:
            continue
        p0, n0 = hit
        t2 = min(t + 0.04, 1.0)
        fu2 = np.array([np.interp(t2 * (len(up) - 1), np.arange(len(up)), up[:, c]) for c in (0, 1)])
        fl2 = np.array([np.interp(t2 * (len(lo) - 1), np.arange(len(lo)), lo[:, c]) for c in (0, 1)])
        hit2 = surface_hit(front_pose, fl2 + (fu2 - fl2) * s)
        tang = (hit2[0] - p0) if hit2 is not None else np.array([1.0 if side == "L" else -1.0, 0, 0])
        tang = tang / (np.linalg.norm(tang) + 1e-9)
        up_s = np.array([0, 0, 1.0]) - n0 * n0[2]
        up_s /= np.linalg.norm(up_s) + 1e-9
        rise = 0.75 * (1 - t) ** 1.6 - 0.15 * t
        d = tang + up_s * rise
        d /= np.linalg.norm(d)
        L = rng.uniform(0.006, 0.0095)
        brow_strands.append(np.array([p0 + n0 * 0.0003 + d * L * k / 4 + n0 * 0.0007 * (k / 4) for k in range(5)]))
if brow_strands and E.get('BARE') != '1':
    curves_object("Eyebrows", brow_strands, [0.000055] * len(brow_strands), hair_material("brow_mat", rough=0.42, color=(0.02, 0.014, 0.011, 1)))

LASH = {"R": [246, 161, 160, 159, 158, 157, 173], "L": [466, 388, 387, 386, 385, 384, 398]}
lash_strands = []
for side, idxs in LASH.items():
    pts = front_lm[idxs]
    for _ in range(95):
        t = rng.uniform(0, 1)
        uv = np.array([np.interp(t * (len(pts) - 1), np.arange(len(pts)), pts[:, c]) for c in (0, 1)])
        hit = surface_hit(front_pose, uv)
        if hit is None:
            continue
        p0, n0 = hit
        d = n0 * 0.55 + np.array([0, 0, 1.0]) * 0.75 + np.array([0, -0.3, 0])
        d /= np.linalg.norm(d)
        L = rng.uniform(0.008, 0.012) * (1.0 - 0.35 * abs(t - 0.45))
        curve = [p0 + d * L * (k / 4) + np.array([0, 0, 1.0]) * 0.0022 * (k / 4) ** 2 for k in range(5)]
        lash_strands.append(np.array(curve))
if lash_strands and E.get('BARE') != '1':
    curves_object("Eyelashes", lash_strands, [0.00007] * len(lash_strands), hair_material("lash_mat", rough=0.4))


# ------------------------------------------------------------------ curly hair
def hairline_z():
    """Front hairline height measured on the frontal photo: first dark (hair) run above the brows, along the face midline."""
    img = bpy.data.images.load(os.path.join(WORK, "unmirrored", "20260105_153113.jpg"))
    img.colorspace_settings.name = "Non-Color"
    h_, w_ = img.size[1], img.size[0]
    px = np.empty(w_ * h_ * 4, np.float32)
    img.pixels.foreach_get(px)
    luma = px.reshape(h_, w_, 4)[::-1, :, :3] @ np.array([0.2126, 0.7152, 0.0722])
    bpy.data.images.remove(img)
    ipd = float(np.linalg.norm(front_lm[468] - front_lm[473]))
    mid_x, brow_y = float(front_lm[168, 0]), float(front_lm[[105, 334, 66, 296], 1].mean())
    found = []
    for dx in np.linspace(-0.4, 0.4, 11) * ipd:
        x = int(mid_x + dx)
        col = luma[:, x - 3:x + 4].mean(axis=1)
        rows = np.arange(int(brow_y) - 30, int(brow_y - 2.4 * ipd), -1)
        run = np.convolve((col[rows] < 0.24).astype(int), np.ones(7, int), "valid") == 7
        if run.any():
            found.append(rows[int(np.argmax(run))])
    if not found:
        return z_e + 0.075
    hit = surface_hit(front_pose, (mid_x, float(np.median(found))))
    print("hairline pixel row", float(np.median(found)), "brow row", brow_y, "ipd px", ipd)
    return float(hit[0][2]) if hit is not None else z_e + 0.075


def build_hair():
    head_c = V[(V[:, 2] > z_e - 0.03) & (V[:, 2] < z_e + 0.10)][:, :2].mean(axis=0)
    z_front = hairline_z()
    print("hairline z above eye line (mm):", round((z_front - z_e) * 1000, 1))
    az_knots = [0.0, 0.55, 1.0, 1.45, 1.9, 2.4, 3.14]
    z_knots = [z_front, z_front - 0.008, z_e + 0.05, z_e + 0.012, z_e - 0.02, z_e - 0.055, z_e - 0.06]
    tri_c = V[tri_arr].mean(axis=1)
    fn_ = np.cross(V[tri_arr[:, 1]] - V[tri_arr[:, 0]], V[tri_arr[:, 2]] - V[tri_arr[:, 0]])
    area = np.linalg.norm(fn_, axis=1) / 2
    nrm_ = fn_ / np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-12)
    az = np.arctan2(np.abs(tri_c[:, 0] - head_c[0]), -(tri_c[:, 1] - head_c[1]))
    in_region = (tri_c[:, 2] > np.interp(az, az_knots, z_knots)) & (tri_c[:, 2] > z_e - 0.07) & (nrm_[:, 2] > -0.3)
    ids = np.flatnonzero(in_region)
    prob = area[ids] / area[ids].sum()
    n_guides, n_children = 1500, 8
    pick = rng.choice(ids, size=n_guides, p=prob)
    r1, r2 = rng.uniform(size=n_guides), rng.uniform(size=n_guides)
    flip = r1 + r2 > 1
    r1, r2 = np.where(flip, 1 - r1, r1), np.where(flip, 1 - r2, r2)
    A, Bv, Cv = V[tri_arr[pick, 0]], V[tri_arr[pick, 1]], V[tri_arr[pick, 2]]
    roots = A + (Bv - A) * r1[:, None] + (Cv - A) * r2[:, None]
    normals = nrm_[pick]
    up = np.array([0, 0, 1.0])
    strands, radii = [], []
    # ear centres from the fitted mesh (outermost vertices in the ear band): keep hair off and above the ears
    vis_idx = np.array(sorted(vis))
    band = vis_idx[np.abs(V[vis_idx, 2] - (z_e - 0.005)) < 0.04]
    ear_cs = []
    for sgn in (1, -1):
        side_idx = band[np.sign(V[band, 0]) == sgn]
        top = side_idx[np.argsort(-np.abs(V[side_idx, 0]))[:60]]
        ear_cs.append(V[top].mean(axis=0))
    for gi in range(n_guides):
        p0, n0 = roots[gi], normals[gi]
        if min(np.linalg.norm(p0 - ec) for ec in ear_cs) < 0.032:
            continue
        zr = p0[2]
        azg = np.arctan2(abs(p0[0] - head_c[0]), -(p0[1] - head_c[1]))
        top = float(np.clip((zr - (z_e + 0.06)) / 0.05, 0, 1))
        fringe = (azg < 0.6) and (zr > z_e + 0.06)
        side = float(np.clip(1.0 - top, 0, 1))
        L_c = (0.019 + 0.034 * top + (0.004 if azg > 1.9 else 0.0)) if not fringe else 0.046
        L_c *= rng.uniform(0.85, 1.15)
        down_t = -up + n0 * (up @ n0)
        down_t /= np.linalg.norm(down_t) + 1e-9
        fwd = np.array([0, -1.0, 0])
        d0 = n0 * (0.25 + 0.65 * top) + down_t * (0.75 * side)
        if fringe:                                       # front curls lift up and forward instead of blanketing the forehead
            d0 = n0 * 0.6 + fwd * 0.3 + up * 0.25
        d0 /= np.linalg.norm(d0)
        r_h, lam, ph = rng.uniform(0.0042, 0.0085), rng.uniform(0.014, 0.022), rng.uniform(0, 6.28)
        n_pts = int(L_c / 0.0016) + 1
        c_pts, d = [p0.copy()], d0.copy()
        for k in range(1, n_pts):
            d = d + np.array([0, 0, -1.0]) * (2.2 + 2.0 * top) * (0.35 if fringe else 1.0) * 0.0016 + rng.normal(0, 0.012, 3)
            d /= np.linalg.norm(d)
            c_pts.append(c_pts[-1] + d * 0.0016)
        c_pts = np.array(c_pts)
        tan = np.gradient(c_pts, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
        ref = np.where(np.abs(tan[:, 2:3]) < 0.9, up, np.array([1.0, 0, 0]))
        u = np.cross(tan, ref)
        u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-12
        v = np.cross(tan, u)
        s = np.arange(n_pts) * 0.0016
        env = np.minimum(1.0, s / 0.007)
        ang = 2 * math.pi * s / lam + ph
        curl = r_h * ((np.cos(ang) - np.cos(ph)) * env)[:, None] * u + r_h * ((np.sin(ang) - np.sin(ph)) * env)[:, None] * v
        r_b, lam_b, ph_b = rng.uniform(0.007, 0.013) * (0.4 + top), rng.uniform(0.05, 0.085), rng.uniform(0, 6.28)
        env_b = np.minimum(1.0, s / 0.02)
        ang_b = 2 * math.pi * s / lam_b + ph_b
        wave = r_b * ((np.cos(ang_b) - np.cos(ph_b)) * env_b)[:, None] * u + r_b * ((np.sin(ang_b) - np.sin(ph_b)) * env_b)[:, None] * v
        guide = c_pts + curl + wave
        cut = n_pts
        for ec in ear_cs:                                  # truncate strands that would fall across an ear
            near = np.flatnonzero(np.linalg.norm(guide - ec, axis=1) < 0.017)
            if len(near):
                cut = min(cut, max(int(near[0]), 3))
        for ci in range(n_children + 1):
            if ci == 0:
                off_v, root_shift = np.zeros(3), np.zeros(3)
            else:
                a, rr = rng.uniform(0, 6.28), rng.uniform(0.0012, 0.0045)
                tu = np.cross(n0, up if abs(n0[2]) < 0.9 else np.array([1.0, 0, 0]))
                tu /= np.linalg.norm(tu)
                tv = np.cross(n0, tu)
                off_v = (np.cos(a) * tu + np.sin(a) * tv) * rr
                loc, nor, idx, dd = bvh.find_nearest(Vector(p0 + off_v))
                root_shift = np.array(loc) - p0
            frac = (s / max(s[-1], 1e-6))[:, None]
            kid = guide + root_shift + off_v * frac * 0.35 * (1 if ci else 0)
            kid = kid + rng.normal(0, 0.00018, kid.shape) * frac
            kid = kid * (1 if ci == 0 else 1)
            keep = min(int(n_pts * (1.0 if ci == 0 else rng.uniform(0.8, 1.0))), cut)
            strands.append(kid[:keep])
            radii.append(np.linspace(0.00030, 0.00011, keep))
    return curves_object("Hair", strands, radii, hair_material("hair_mat", melanin=0.96, rough=0.30)), len(strands)


hair_info = None
if DO_HAIR:
    hair_obj, n_strands = build_hair()
    hair_info = n_strands


# ------------------------------------------------------------------ glasses (round black acetate frames)
def build_glasses():
    import bmesh
    coll = bpy.data.collections.new("Glasses")
    bpy.context.scene.collection.children.link(coll)
    y_front = cl[1] - (R_EYE + 0.0013 + 0.0125)
    Rx, Rz, a_, b_, SE = float(E.get('GL_RX', 0.0265)), float(E.get('GL_RZ', 0.0198)), 0.0031, 0.0026, 2.8   # rounded-square lenses, thick rims

    def se(th, rx, rz):
        c_, s_ = math.cos(th), math.sin(th)
        return rx * math.copysign(abs(c_) ** (2 / SE), c_), rz * math.copysign(abs(s_) ** (2 / SE), s_)
    frame = solid_material("frame_black", (0.012, 0.012, 0.014, 1), rough=0.28, spec=0.6)
    lens = glass_material("lens", ior=1.5)
    objs = []

    def add(name, bm_, mat):
        mesh = bpy.data.meshes.new(name)
        bm_.to_mesh(mesh)
        bm_.free()
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(name, mesh)
        coll.objects.link(ob)
        objs.append(ob)

    def tube(bm_, pts, r, n=10):
        rings = []
        pts = [Vector(p) for p in pts]
        for i, p in enumerate(pts):
            tvec = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            ref = Vector((0, 0, 1)) if abs(tvec.z) < 0.9 else Vector((1, 0, 0))
            uu = tvec.cross(ref).normalized()
            vv = tvec.cross(uu).normalized()
            rings.append([bm_.verts.new(p + uu * (r * math.cos(2 * math.pi * k / n)) + vv * (r * math.sin(2 * math.pi * k / n))) for k in range(n)])
        for i in range(len(rings) - 1):
            for k in range(n):
                bm_.faces.new((rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]))

    for side, c in (("L", cl), ("R", cr)):
        ctr = Vector((c[0], y_front, c[2] - 0.001))
        bm_ = bmesh.new()
        nθ, nφ = 72, 12
        rings = []
        for i in range(nθ):
            th = 2 * math.pi * i / nθ
            ring = []
            for j in range(nφ):
                ph = 2 * math.pi * j / nφ
                sx_, sz_ = se(th, Rx + a_ * math.cos(ph), Rz + a_ * math.cos(ph))
                ring.append(bm_.verts.new(ctr + Vector((sx_, b_ * math.sin(ph), sz_))))
            rings.append(ring)
        for i in range(nθ):
            for j in range(nφ):
                bm_.faces.new((rings[i][j], rings[i][(j + 1) % nφ], rings[(i + 1) % nθ][(j + 1) % nφ], rings[(i + 1) % nθ][j]))
        add(f"Rim_{side}", bm_, frame)
        bm_ = bmesh.new()
        disc = [bm_.verts.new(ctr + Vector((se(2 * math.pi * k / 48, Rx, Rz)[0], 0, se(2 * math.pi * k / 48, Rx, Rz)[1]))) for k in range(48)]
        bm_.faces.new(disc)
        add(f"Lens_{side}", bm_, lens)
        sgn = 1 if side == "L" else -1
        # temple arm: from the outer rim, straight back to the ear, drooping behind it
        x_out = c[0] + sgn * (Rx + a_)
        y_ear = cl[1] + 0.088
        x_ear = sgn * (abs(c[0]) + 0.034)
        arm = [(x_out, y_front, c[2] + 0.004), (x_out + sgn * 0.002, y_front + 0.04, c[2] + 0.003), (x_ear, y_ear, c[2] + 0.001),
               (x_ear, y_ear + 0.03, c[2] - 0.012)]
        bm_ = bmesh.new()
        tube(bm_, arm, 0.0019)
        add(f"Temple_{side}", bm_, frame)
    bm_ = bmesh.new()
    mid = (cl + cr) / 2
    tube(bm_, [(cl[0] - Rx - a_ * 0.5, y_front, cl[2] + 0.010), (mid[0], y_front - 0.0035, cl[2] + 0.013), (cr[0] + Rx + a_ * 0.5, y_front, cr[2] + 0.010)], 0.0022)
    add("Bridge", bm_, frame)
    return coll


glasses_coll = build_glasses() if DO_GLASSES else None

# ------------------------------------------------------------------ studio, cameras, renders
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.denoiser = SAMPLES, True, "OPENIMAGEDENOISE"
try:
    sc.cycles_curves.shape = "THICK"
except Exception:
    pass
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type in ("OPTIX", "CUDA")]
    for d in prefs.devices:
        d.use = d in gpus
    sc.cycles.device = "GPU" if gpus else "CPU"
except Exception:
    sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(1536 * SCALE), int(2048 * SCALE), 100
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = E.get("TRANSPARENT") == "1"
if sc.render.film_transparent:
    sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = float(E.get("EXPOSURE", 0.0))
world = bpy.data.worlds.new("studio"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.52, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.0; cd.lens = f_px / 1536.0 * 36.0
cam = bpy.data.objects.new("PhotoCam", cd); sc.collection.objects.link(cam); sc.camera = cam


def light(name, strength, angle_deg):
    """Sun lamp: strength ~3.14 W/m2 makes a white diffuse card read 1.0, so skin renders at roughly its photo colour."""
    d = bpy.data.lights.new(name, "SUN"); d.energy = strength; d.angle = math.radians(angle_deg)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    return o


key, fill, rim = light("key", 1.9, 10), light("fill", 0.8, 14), light("rim", 1.3, 6)
VIEW_PHOTO = {"front": "20260105_153113.jpg", "left34": "20260105_153200.jpg", "profile": "20260105_152914.jpg",
              "glasses_front": "20251230_170035.jpg", "macro": "20260105_153113.jpg"}
rendered = []
for key_name in VIEWS:
    photo = VIEW_PHOTO.get(key_name, key_name + ".jpg")
    try:
        R, t = pose_of(photo)
    except Exception as exc:
        print("skip view", key_name, exc)
        continue
    if key_name == "macro":
        t = t * 0.42                      # same direction and framing centre, camera moved in to ~16 cm for skin detail
    Rc = B.T @ R.T @ np.diag([1, -1, -1])
    loc = cen - B.T @ R.T @ t
    cam.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix([[*Rc[0], 0], [*Rc[1], 0], [*Rc[2], 0], [0, 0, 0, 1]])
    fwd, right, upv = Vector(Rc @ np.array([0, 0, -1.0])), Vector(Rc @ np.array([1, 0, 0])), Vector(Rc @ np.array([0, 1, 0]))
    tgt = Vector(cen)
    key.location, fill.location, rim.location = Vector(loc) - right * 0.35 + upv * 0.30, Vector(loc) + right * 0.40 + upv * 0.0, tgt + fwd * 0.5 + upv * 0.35
    for lt in (key, fill, rim):
        lt.rotation_euler = (tgt - lt.location).to_track_quat("-Z", "Y").to_euler()
    if glasses_coll is not None:
        glasses_coll.hide_render = key_name != "glasses_front"
    bpy.context.view_layer.update()
    path = os.path.join(OUT_R, f"{PREFIX}_{key_name}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    rendered.append(path)

cam.matrix_world = Matrix.Translation(Vector(cen + np.array([0, -0.55, 0.0]))) @ Matrix.Rotation(math.radians(90), 4, "X")
if glasses_coll is not None:
    glasses_coll.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("RESULT_JSON " + json.dumps(dict(blend=OUT_BLEND, rendered=rendered, hair_strands=hair_info, brows=len(brow_strands),
                                       lashes=len(lash_strands), eye_radius_mm=round(R_EYE * 1000, 2), device=sc.cycles.device)))
