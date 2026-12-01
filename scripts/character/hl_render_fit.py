"""Headless Blender: render the fitted MPFB2 head from the estimated camera of each photograph (clay, transparent film).

env: FIT_WORK, TAG (fit tag), VIEWS (comma list of photo ids without .jpg), SCALE (render scale, default 0.5)
Camera from the fit:  X_cv = R * B * (p - CEN) + t   ->   camera object rotation = B^T R^T diag(1,-1,-1),
location = CEN - B^T R^T t.
"""
import json
import os

import addon_utils
import bpy
import numpy as np
from mathutils import Matrix, Vector


def rodrigues(r):
    """Rotation vector -> matrix (Blender's Python has no OpenCV)."""
    th = float(np.linalg.norm(r))
    if th < 1e-12:
        return np.eye(3)
    k = np.asarray(r, float) / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=False, persistent=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

WORK, TAG = os.environ["FIT_WORK"], os.environ.get("TAG", "v02")
SCALE = float(os.environ.get("SCALE", "0.5"))
OUT = os.path.join(WORK, f"render_{TAG}")
os.makedirs(OUT, exist_ok=True)
M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
F = np.load(os.path.join(WORK, f"fit_{TAG}.npz"), allow_pickle=True)
LMAP = np.load(os.path.join(WORK, "landmark_map.npz"))
V = F["V"].astype(np.float64)
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)

md = dict(TargetService.get_default_macro_info_dict(), gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5)
base = HumanService.create_human(macro_detail_dict=md, mask_helpers=True)
me = base.data
base.shape_key_clear()                                   # drop macro shape keys; the fitted vertices already include them
me.vertices.foreach_set("co", V.astype(np.float32).ravel())
me.update()
eyes = {"l": M["g__helper-l-eye"], "r": M["g__helper-r-eye"]}
base.vertex_groups["body"].add([int(i) for i in np.concatenate(list(eyes.values()))], 1.0, "REPLACE")


def eye_mat(name, centre):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    pos = nt.nodes.new("ShaderNodeNewGeometry")
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = centre
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = (0, -1, 0)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.85, 0.83, 0.80, 1)
    ramp.color_ramp.elements.new(0.90).color = (0.12, 0.06, 0.03, 1)
    ramp.color_ramp.elements.new(0.975).color = (0.005, 0.005, 0.005, 1)
    nt.links.new(pos.outputs["Position"], sub.inputs[0]); nt.links.new(sub.outputs[0], nrm.inputs[0])
    nt.links.new(nrm.outputs[0], dot.inputs[0]); nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.15
    return m


clay = bpy.data.materials.new("clay")
clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.30, 0.24, 1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
cl, cr = V[eyes["l"]].mean(axis=0), V[eyes["r"]].mean(axis=0)
for m in (clay, eye_mat("eye_l", tuple(cl)), eye_mat("eye_r", tuple(cr))):
    me.materials.append(m)
el, er = set(int(i) for i in eyes["l"]), set(int(i) for i in eyes["r"])
for p in me.polygons:
    vs = set(p.vertices)
    p.material_index = 1 if vs <= el else 2 if vs <= er else 0
    p.use_smooth = True

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.denoiser = 48, True, "OPENIMAGEDENOISE"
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
sc.render.film_transparent = True
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
Wr, Hr = int(1536 * SCALE), int(2048 * SCALE)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = Wr, Hr, 100
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.8, 0.82, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.0
cd.lens = float(F["f_px"]) / 1536.0 * 36.0
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
sun_d = bpy.data.lights.new("key", "AREA"); sun_d.energy = 60; sun_d.size = 0.6
sun = bpy.data.objects.new("key", sun_d); sc.collection.objects.link(sun)

# the landmark centroid used as the rotation pivot in the fit
tri, bary, ok = LMAP["tri"], LMAP["bary"], LMAP["ok"]
CEN_full = np.einsum("kc,kcx->kx", bary, M["V0"].astype(np.float64)[tri])
want = [s.strip() for s in os.environ.get("VIEWS", "").split(",") if s.strip()]
names = [str(n) for n in F["view_names"]]
meta = {}
for i, nm in enumerate(names):
    pid = nm[:-4]
    if want and pid not in want:
        continue
    R = rodrigues(F["rv"][i])
    Rc = B.T @ R.T @ np.diag([1, -1, -1])
    # CEN is stored implicitly: recompute from the fit script's selection by saving it next to the fit
    cen = np.array(json.load(open(os.path.join(WORK, f"fit_{TAG}_cen.json")))["cen"])
    loc = cen - B.T @ R.T @ F["tv"][i]
    cam.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix([[*Rc[0], 0], [*Rc[1], 0], [*Rc[2], 0], [0, 0, 0, 1]])
    sun.location = Vector(loc) + Vector(Rc @ np.array([0.25, 0.35, 0.0]))
    sun.rotation_euler = (Vector(loc + Rc @ np.array([0, 0, -1.0]) * 0.4) - sun.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, pid + ".png")
    bpy.ops.render.render(write_still=True)
    meta[pid] = dict(loc=list(map(float, loc)))
print("RESULT_JSON " + json.dumps(dict(rendered=len(meta), device=sc.cycles.device, out=OUT)))
