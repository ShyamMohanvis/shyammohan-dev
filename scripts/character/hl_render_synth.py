"""Headless Blender: render the baseline MPFB2 head from several angles (for landmark correspondence).

env: FIT_WORK.  Writes synth/view_NN.png and synth_cams.json (camera matrices + intrinsics).
"""
import json
import math
import os

import addon_utils
import bpy
import numpy as np
from mathutils import Matrix, Vector

MOD = "bl_ext.user_default.mpfb"
addon_utils.enable(MOD, default_set=False, persistent=False)
from bl_ext.user_default.mpfb.services.humanservice import HumanService  # noqa: E402
from bl_ext.user_default.mpfb.services.targetservice import TargetService  # noqa: E402

WORK = os.environ["FIT_WORK"]
OUT = os.path.join(WORK, "synth")
os.makedirs(OUT, exist_ok=True)
M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
V0 = M["V0"]

md = dict(TargetService.get_default_macro_info_dict(), gender=1.0, age=0.5, muscle=0.5, weight=0.5, proportions=0.5, height=0.5)
base = HumanService.create_human(macro_detail_dict=md, mask_helpers=True)
me = base.data
eyes = {"l": M["g__helper-l-eye"], "r": M["g__helper-r-eye"]}
# unhide the eyeball helpers by adding them to the MASK group
base.vertex_groups["body"].add([int(i) for i in np.concatenate(list(eyes.values()))], 1.0, "REPLACE")

# materials: skin + a procedural eye per side (iris/pupil by angle from the eye's forward axis)
def skin_mat():
    m = bpy.data.materials.new("skin_synth")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.36, 0.22, 0.15, 1)
    b.inputs["Roughness"].default_value = 0.55
    return m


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
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.85, 0.83, 0.80, 1)
    e1 = ramp.color_ramp.elements.new(0.90); e1.color = (0.12, 0.06, 0.03, 1)
    e2 = ramp.color_ramp.elements.new(0.975); e2.color = (0.005, 0.005, 0.005, 1)
    nt.links.new(pos.outputs["Position"], sub.inputs[0]); nt.links.new(sub.outputs[0], nrm.inputs[0])
    nt.links.new(nrm.outputs[0], dot.inputs[0]); nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.15
    return m


cl = V0[eyes["l"]].mean(axis=0); cr = V0[eyes["r"]].mean(axis=0)
me.materials.append(skin_mat()); me.materials.append(eye_mat("eye_l", tuple(cl))); me.materials.append(eye_mat("eye_r", tuple(cr)))
el, er = set(int(i) for i in eyes["l"]), set(int(i) for i in eyes["r"])
for p in me.polygons:
    vs = set(p.vertices)
    p.material_index = 1 if vs <= el else 2 if vs <= er else 0
    p.use_smooth = True
base.data.update()

# head framing: eye-level centre, slightly lower to include the mouth
eye_mid = (cl + cr) / 2
target = Vector((float(eye_mid[0]), float(eye_mid[1]), float(eye_mid[2]) - 0.045))

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 40
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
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
W = H = 1024
F_PX = 2500.0
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.image_settings.file_format = "PNG"
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.57, 0.6, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
cam_data = bpy.data.cameras.new("cam"); cam_data.sensor_fit = "HORIZONTAL"; cam_data.sensor_width = 36.0
cam_data.lens = F_PX / W * 36.0
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam); sc.camera = cam
sun_d = bpy.data.lights.new("key", "SUN"); sun_d.energy = 2.2
sun = bpy.data.objects.new("key", sun_d); sc.collection.objects.link(sun)

DIST = 1.2
views = [(0, 0), (12, 0), (-12, 0), (24, 0), (-24, 0), (0, 10), (0, -10), (36, 5), (-36, 5), (18, 12), (-18, -12)]
cams = []
for i, (yaw, pitch) in enumerate(views):
    rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-pitch), 4, "X")
    cam.location = target + (rot @ Vector((0, -DIST, 0)))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    sun.location = cam.location + Vector((0.3, 0.0, 0.8))
    sun.rotation_euler = (target - sun.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    path = os.path.join(OUT, f"view_{i:02d}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    cams.append(dict(file=os.path.basename(path), yaw=yaw, pitch=pitch, matrix_world=[list(r) for r in cam.matrix_world]))
json.dump(dict(width=W, height=H, f_px=F_PX, views=cams, target=list(target), eye_l=cl.tolist(), eye_r=cr.tolist()),
          open(os.path.join(WORK, "synth_cams.json"), "w"), indent=1)
print("RESULT_JSON " + json.dumps(dict(views=len(cams), device=sc.cycles.device, eye_l=cl.tolist(), eye_r=cr.tolist())))
