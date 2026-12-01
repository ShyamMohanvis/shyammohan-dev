"""Headless Blender: build the fitted head, SAVE the .blend source, and render a studio preview set.

env: FIT_WORK, TAG (fit tag), OUT_BLEND, OUT_RENDERS.
The skin here is a plain colour with light subsurface: geometry preview only, NOT photo-derived texture.
"""
import json
import math
import os

import addon_utils
import bpy
import numpy as np
from mathutils import Vector

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=False, persistent=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

WORK, TAG = os.environ["FIT_WORK"], os.environ.get("TAG", "v03")
OUT_BLEND, OUT_R = os.environ["OUT_BLEND"], os.environ["OUT_RENDERS"]
os.makedirs(OUT_R, exist_ok=True)
M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
F = np.load(os.path.join(WORK, f"fit_{TAG}.npz"), allow_pickle=True)
V = F["V"].astype(np.float64)

md = dict(TargetService.get_default_macro_info_dict(), gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5)
base = HumanService.create_human(macro_detail_dict=md, mask_helpers=True)
base.name = f"Shyam_head_fit_{TAG}"
me = base.data
base.shape_key_clear()
me.vertices.foreach_set("co", V.astype(np.float32).ravel())
me.update()
eyes = {"l": M["g__helper-l-eye"], "r": M["g__helper-r-eye"]}
base.vertex_groups["body"].add([int(i) for i in np.concatenate(list(eyes.values()))], 1.0, "REPLACE")
base["fit_tag"] = TAG
base["note"] = "Landmark-fitted MPFB2 parametric head (geometry preview). Not a scan. No photo texture, no hair."
for name, w in zip(F["names"], F["w"]):
    base[f"mod:{name}"] = float(w)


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
    ramp.color_ramp.elements.new(0.90).color = (0.10, 0.05, 0.025, 1)
    ramp.color_ramp.elements.new(0.975).color = (0.004, 0.004, 0.004, 1)
    nt.links.new(pos.outputs["Position"], sub.inputs[0]); nt.links.new(sub.outputs[0], nrm.inputs[0])
    nt.links.new(nrm.outputs[0], dot.inputs[0]); nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    return m


skin = bpy.data.materials.new("skin_preview")
skin.use_nodes = True
sb = skin.node_tree.nodes["Principled BSDF"]
sb.inputs["Base Color"].default_value = (0.20, 0.105, 0.065, 1)
sb.inputs["Roughness"].default_value = 0.5
for key, val in (("Subsurface Weight", 0.25), ("Subsurface Radius", (1.0, 0.35, 0.2))):
    if key in sb.inputs:
        sb.inputs[key].default_value = val
cl, cr = V[eyes["l"]].mean(axis=0), V[eyes["r"]].mean(axis=0)
for m in (skin, eye_mat("eye_l", tuple(cl)), eye_mat("eye_r", tuple(cr))):
    me.materials.append(m)
el, er = set(int(i) for i in eyes["l"]), set(int(i) for i in eyes["r"])
for p in me.polygons:
    vs = set(p.vertices)
    p.material_index = 1 if vs <= el else 2 if vs <= er else 0
    p.use_smooth = True
sub = base.modifiers.new("Subdivision", "SUBSURF")
sub.levels, sub.render_levels = 1, 2

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.denoiser = 160, True, "OPENIMAGEDENOISE"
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
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1024, 1280, 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Filmic" if "Filmic" in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items.keys() else "AgX"
sc.view_settings.exposure = -1.2
world = bpy.data.worlds.new("studio"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.32, 0.33, 0.35, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
cd = bpy.data.cameras.new("cam"); cd.lens = 85.0
cam = bpy.data.objects.new("PreviewCam", cd); sc.collection.objects.link(cam); sc.camera = cam


def light(name, kind, energy, size):
    d = bpy.data.lights.new(name, kind); d.energy = energy
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    return o


key, fill, rim = light("key", "AREA", 55, 0.7), light("fill", "AREA", 18, 0.9), light("rim", "AREA", 40, 0.5)
eye_mid = (cl + cr) / 2
target = Vector((float(eye_mid[0]), float(eye_mid[1]), float(eye_mid[2]) - 0.035))
DIST = 1.05
VIEWS = {"front": 0, "left34": 35, "left_profile": 90, "right34": -35, "right_profile": -90}
for name, yaw in VIEWS.items():
    r = math.radians(yaw)
    cpos = target + Vector((DIST * math.sin(r), -DIST * math.cos(r), 0.02))
    cam.location = cpos
    cam.rotation_euler = (target - cpos).to_track_quat("-Z", "Y").to_euler()
    fwd = (target - cpos).normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    key.location = cpos + right * -0.6 + Vector((0, 0, 0.55)); fill.location = cpos + right * 0.7 + Vector((0, 0, 0.1))
    rim.location = target - fwd * 0.7 + Vector((0.0, 0.0, 0.5))
    for lt in (key, fill, rim):
        lt.rotation_euler = (target - lt.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT_R, f"head_fit_{TAG}_{name}.png")
    bpy.ops.render.render(write_still=True)

cam.location = target + Vector((0, -DIST, 0.02))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("RESULT_JSON " + json.dumps(dict(blend=OUT_BLEND, renders=list(VIEWS), device=sc.cycles.device,
                                       view_transform=sc.view_settings.view_transform)))
