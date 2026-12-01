"""Headless Blender: face shape keys and FK animation clips for the MPFB default rig (163 bones).

Poses are authored as world-space limb directions and solved with plain forward kinematics (no depsgraph updates), so MPFB's bone roll
conventions do not matter: for a bone with an 'aim' target the minimal rotation that points its inherited +Y at the target direction is used.
World axes: +Z up, character faces -Y, +X is the character's left (MPFB '.L').
Clips (frames at 30 fps): Idle, Idle_Neutral, Walk, Run, Wave, Interact (present), Point, Celebrate.
Face shape keys on FBHead (ARKit-style names): eyeBlinkLeft/Right, mouthSmileLeft/Right, browInnerUp.
env: IN_BLEND (v04a), OUT_BLEND, QC_DIR (optional contact sheets)
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

E = os.environ
IN, OUT, QC_DIR = E["IN_BLEND"], E["OUT_BLEND"], E.get("QC_DIR", "")
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
OBJ = bpy.data.objects
rig, head = OBJ["Armature"], OBJ["FBHead"]
bpy.context.view_layer.update()

# ------------------------------------------------------------------ face shape keys
def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def make_face_shapes():
    cL, cR = OBJ["Eye_L"].matrix_world.translation.copy(), OBJ["Eye_R"].matrix_world.translation.copy()
    ipd = (cL - cR).length
    R = 0.0124 * (ipd / 0.0588)                                          # globe radius scaled with the measured eye separation
    me = head.data
    V = np.array([v.co[:] for v in me.vertices])
    bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    head.shape_key_add(name="Basis", from_mix=False)
    ez = (cL.z + cR.z) / 2

    def new_key(name, new_V):
        k = head.shape_key_add(name=name, from_mix=False)
        k.data.foreach_set("co", new_V.astype(np.float32).ravel())
        k.slider_min, k.slider_max = 0.0, 1.0
        k.value = 0.0                                   # Blender adds new keys at 1.0 once other keys exist

    def blink(C, delta=math.radians(40)):
        out = V.copy()
        for i, p in enumerate(V):
            d = p - C
            dist = d.length if False else float(np.linalg.norm(p - np.array(C)))
            if dist > 0.026 or p[1] > C.y + 0.004:                        # only the front hemisphere around the globe
                continue
            u, w = -(p[1] - C.y), p[2] - C.z                             # forward (-y) and up
            psi = math.atan2(w, u)
            wgt = 1.0 - smooth((dist - 0.0135) / 0.012)
            ang = -delta * wgt if psi > math.radians(-6) else math.radians(8) * wgt
            u2, w2 = u * math.cos(ang) - w * math.sin(ang), u * math.sin(ang) + w * math.cos(ang)
            out[i] = (p[0], C.y - u2, C.z + w2)
        return out

    new_key("eyeBlinkLeft", blink(cL))
    new_key("eyeBlinkRight", blink(cR))
    # mouth corners: under the pupils, 66 mm below the eye line, on the front surface
    for side, name in ((1, "mouthSmileLeft"), (-1, "mouthSmileRight")):
        x, z = side * 0.4 * ipd, ez - 0.066
        hit = bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        corner = hit[0] if hit[0] is not None else Vector((x, cL.y - 0.02, z))
        out = V.copy()
        for i, p in enumerate(V):
            d = float(np.linalg.norm(p - np.array(corner)))
            if d < 0.020:
                w = math.exp(-(d / 0.011) ** 2)
                out[i] = (p[0] + side * 0.0030 * w, p[1] + 0.0015 * w, p[2] + 0.0042 * w)
        new_key(name, out)
    out = V.copy()                                                         # inner brows up
    for side in (1, -1):
        hit = bvh.ray_cast(Vector((side * 0.012, -1.0, ez + 0.030)), Vector((0, 1, 0)))
        centre = hit[0] if hit[0] is not None else Vector((side * 0.012, cL.y - 0.02, ez + 0.03))
        for i, p in enumerate(V):
            d = float(np.linalg.norm(p - np.array(centre)))
            if d < 0.030:
                w = math.exp(-(d / 0.016) ** 2)
                out[i] = (out[i][0], out[i][1] - 0.0008 * w, out[i][2] + 0.0055 * w)
    new_key("browInnerUp", out)
    print("shape keys:", [k.name for k in head.data.shape_keys.key_blocks])


make_face_shapes()

# ------------------------------------------------------------------ forward-kinematics pose solver
bones = rig.data.bones
order = []


def _add(b):
    order.append(b)
    for c in b.children:
        _add(c)


for b in bones:
    if b.parent is None:
        _add(b)
R = {b.name: b.matrix_local.copy() for b in bones}
for n in ("upperarm01.L", "lowerarm01.L", "wrist.L", "upperleg01.L", "lowerleg01.L", "foot.L", "head", "spine03"):
    print("rest", n, "Y axis", tuple(round(c, 2) for c in (R[n].to_3x3() @ Vector((0, 1, 0)))))


def solve(spec, root_offset=Vector((0, 0, 0))):
    """spec: bone -> ('aim', direction) | ('rot', Quaternion in world axes). Returns bone -> (quaternion, location)."""
    P, out = {}, {}
    for b in order:
        n = b.name
        chain = R[n].copy() if b.parent is None else P[b.parent.name] @ (R[b.parent.name].inverted() @ R[n])
        inh = chain.to_3x3()
        s = spec.get(n)
        if s is None:
            Q = inh
        elif s[0] == "aim":
            y = (inh @ Vector((0, 1, 0))).normalized()
            Q = y.rotation_difference(Vector(s[1]).normalized()).to_matrix() @ inh
        else:
            Q = s[1].to_matrix() @ inh
        qb = (inh.inverted() @ Q).to_quaternion()
        loc = inh.inverted() @ root_offset if b.parent is None else Vector((0, 0, 0))
        P[n] = chain @ (Matrix.Translation(loc) @ qb.to_matrix().to_4x4())
        out[n] = (qb, loc)
    return out


def rotq(yaw=0.0, pitch=0.0, roll=0.0):
    """World-axis rotation: yaw about Z, pitch about X (positive = lean forward), roll about Y."""
    return Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), -pitch) @ Quaternion((0, 1, 0), roll)


def limb(side, fwd, out, down=1.0):
    """Hanging limb direction: fwd/out in radians (angles from straight down), side +1 = left (+x)."""
    return ("aim", Vector((side * math.sin(out), -math.sin(fwd) * math.cos(out), -math.cos(fwd) * math.cos(out) * down)))


def vec(x, y, z):
    return ("aim", Vector((x, y, z)))


SIDES = {1: "L", -1: "R"}
SPINE = ["spine05", "spine04", "spine03", "spine02", "spine01"]


def torso(spec, yaw=0.0, pitch=0.0, roll=0.0):
    for n in SPINE:
        spec[n] = ("rot", rotq(yaw / len(SPINE), pitch / len(SPINE), roll / len(SPINE)))


def head_rot(spec, yaw=0.0, pitch=0.0, roll=0.0):
    for n in ("neck01", "neck02", "neck03"):
        spec[n] = ("rot", rotq(yaw * 0.2, pitch * 0.2, roll * 0.2))
    spec["head"] = ("rot", rotq(yaw * 0.4, pitch * 0.4, roll * 0.4))


def leg(spec, side, thigh, knee, foot_pitch=0.0, spread=0.03):
    s = SIDES[side]
    spec["upperleg01." + s] = ("aim", Vector((side * spread, -math.sin(thigh), -math.cos(thigh))))
    shank = thigh - knee
    spec["lowerleg01." + s] = ("aim", Vector((side * spread * 0.6, -math.sin(shank), -math.cos(shank))))
    spec["foot." + s] = ("aim", Vector((side * 0.02, -math.cos(foot_pitch), -math.sin(foot_pitch) - 0.05)))


def arm(spec, side, upper, lower, wrist=None):
    s = SIDES[side]
    spec["upperarm01." + s] = upper
    spec["lowerarm01." + s] = lower
    spec["wrist." + s] = wrist or lower


def idle_arms(spec, breath=0.0, sway=0.0):
    for side in (1, -1):
        arm(spec, side, limb(side, 0.04 + 0.02 * breath, 0.12 + 0.01 * sway), limb(side, 0.26, 0.10), limb(side, 0.30, 0.09))


def idle(t, amp=1.0):
    ph = 2 * math.pi * t
    br = math.sin(ph)
    spec = {}
    idle_arms(spec, br, math.sin(ph * 0.5))
    torso(spec, yaw=0.015 * amp * math.sin(ph * 0.5), pitch=-0.012 * amp * br, roll=0.012 * amp * math.sin(ph * 0.5))
    head_rot(spec, yaw=0.05 * amp * math.sin(ph * 0.5 + 1.0), pitch=0.02 * amp * br, roll=0.015 * amp * math.sin(ph * 0.5))
    for side in (1, -1):
        leg(spec, side, 0.0, 0.0, 0.0, 0.03)
        spec["clavicle." + SIDES[side]] = ("rot", rotq(0, 0, side * 0.025 * amp * br))
    return spec, Vector((0.004 * amp * math.sin(ph * 0.5), 0, 0.0015 * amp * br))


def walk(t):
    ph = 2 * math.pi * t
    A = 0.46
    spec = {}
    for side in (1, -1):
        p = ph + (0.0 if side == 1 else math.pi)
        thigh = A * math.sin(p)
        knee = 0.10 + 0.95 * max(0.0, math.sin(p + 1.1)) ** 2
        foot = -0.15 + 0.45 * max(0.0, math.sin(p + 0.2)) - 0.25 * max(0.0, -math.sin(p + 0.2)) * 0.4
        leg(spec, side, thigh, knee, foot, 0.035)
        swing = -0.8 * A * math.sin(p)
        arm(spec, side, limb(side, 0.04 + swing, 0.10), limb(side, 0.30 + swing * 0.9 + 0.25 * (0.5 + 0.5 * math.sin(p + 1.5)), 0.08))
    torso(spec, yaw=-0.13 * math.sin(ph), pitch=0.04, roll=0.04 * math.sin(ph))
    head_rot(spec, yaw=0.06 * math.sin(ph), pitch=-0.03)
    return spec, Vector((0.012 * math.sin(ph), 0, 0.016 * math.cos(2 * ph) - 0.014))


def run(t):
    ph = 2 * math.pi * t
    A = 0.85
    spec = {}
    for side in (1, -1):
        p = ph + (0.0 if side == 1 else math.pi)
        thigh = A * math.sin(p) + 0.12
        knee = 0.25 + 1.45 * max(0.0, math.sin(p + 1.0)) ** 1.5
        foot = 0.25 * math.sin(p + 0.6)
        leg(spec, side, thigh, knee, foot, 0.04)
        swing = -0.9 * math.sin(p)
        arm(spec, side, limb(side, 0.05 + swing * 0.85, 0.12), limb(side, 1.35 + 0.2 * math.sin(p), 0.04))
    torso(spec, yaw=-0.22 * math.sin(ph), pitch=0.20, roll=0.05 * math.sin(ph))
    head_rot(spec, yaw=0.08 * math.sin(ph), pitch=-0.12)
    return spec, Vector((0.01 * math.sin(ph), -0.0, 0.05 * abs(math.sin(ph)) - 0.04))


def wave(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.6)
    s = math.sin(ph * 2)
    arm(spec, -1, vec(-0.62, -0.12, 0.78), vec(-0.18 - 0.42 * s, -0.20, 0.96), vec(-0.10 - 0.55 * s, -0.20, 0.96))      # right arm raised, forearm swinging
    torso(spec, yaw=-0.05, pitch=-0.02, roll=-0.04)
    head_rot(spec, yaw=0.10 * math.sin(ph * 0.5), pitch=0.03, roll=-0.05)
    return spec, off


def interact(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.6)
    k = 0.5 + 0.5 * math.sin(ph)
    for side in (1, -1):
        arm(spec, side, vec(side * (0.34 + 0.06 * k), -0.52, -0.78), vec(side * (0.28 + 0.12 * k), -0.92, -0.26 + 0.1 * k), vec(side * (0.30 + 0.12 * k), -0.93, -0.22))
    torso(spec, yaw=0.04 * math.sin(ph), pitch=0.04)
    head_rot(spec, yaw=-0.06 * math.sin(ph), pitch=0.04 + 0.04 * math.sin(ph * 2))
    return spec, off


def point(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.5)
    arm(spec, -1, vec(-0.20, -0.92, 0.26), vec(-0.14, -0.98, 0.14 + 0.02 * math.sin(ph)), vec(-0.12, -0.99, 0.12))
    torso(spec, yaw=-0.12, pitch=0.03)
    head_rot(spec, yaw=-0.18, pitch=0.0)
    return spec, off


def celebrate(t):
    ph = 2 * math.pi * t
    spec = {}
    pump = math.sin(ph * 2)
    for side in (1, -1):
        arm(spec, side, vec(side * 0.58, -0.05, 0.81), vec(side * (0.38 + 0.12 * pump), -0.12 - 0.1 * pump, 0.90), vec(side * 0.34, -0.12, 0.92))
        leg(spec, side, 0.12 * abs(math.sin(ph)), 0.35 + 0.25 * math.sin(ph) ** 2, 0.0, 0.07)
    torso(spec, yaw=0.10 * math.sin(ph), pitch=-0.07, roll=0.08 * math.sin(ph * 2))
    head_rot(spec, yaw=0.08 * math.sin(ph), pitch=-0.10)
    return spec, Vector((0.0, 0.0, 0.07 * abs(math.sin(ph)) - 0.02))


CLIPS = {"Idle": (idle, 120), "Idle_Neutral": (lambda t: idle(t, 0.45), 120), "Walk": (walk, 26), "Run": (run, 20),
         "Wave": (wave, 60), "Interact": (interact, 90), "Point": (point, 60), "Celebrate": (celebrate, 40)}

# ------------------------------------------------------------------ write the actions
rig.animation_data_create()
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"
rest_pose = {}
for name, (fn, frames) in CLIPS.items():
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data.action = act
    for f in range(frames + 1):
        spec, off = fn((f % frames) / frames)
        sol = solve(spec, off)
        for pb in rig.pose.bones:
            q, loc = sol[pb.name]
            pb.rotation_quaternion = q
            pb.location = loc
        for n in set(spec) | {"root"}:
            pb = rig.pose.bones[n]
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
            if n == "root":
                pb.keyframe_insert("location", frame=f + 1)
    act.frame_range = (1, frames + 1)
    print("clip", name, frames + 1, "frames")
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0)
    pb.location = (0, 0, 0)
rig.animation_data.action = bpy.data.actions["Idle"]

# blink and a faint smile on the shape keys, keyed into an action of the same name as the clips that use them
keys = head.data.shape_keys
keys.animation_data_create()
blink_act = bpy.data.actions.new("Idle")
blink_act.name = "Idle_face"
keys.animation_data.action = blink_act
for fr, v in ((1, 0), (14, 0), (17, 1), (20, 0), (84, 0), (87, 1), (90, 0), (121, 0)):
    for n in ("eyeBlinkLeft", "eyeBlinkRight"):
        keys.key_blocks[n].value = v
        keys.key_blocks[n].keyframe_insert("value", frame=fr)
for n in ("eyeBlinkLeft", "eyeBlinkRight"):
    keys.key_blocks[n].value = 0
blink_act.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)

# ------------------------------------------------------------------ contact sheets (workbench, flat studio) for visual QC
if QC_DIR:
    pass
os.makedirs(QC_DIR or ".", exist_ok=True) if QC_DIR else None
if QC_DIR:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    for o in OBJ:
        if o.type == "CURVES":
            o.hide_render = True
    cam = bpy.data.objects.new("QC", bpy.data.cameras.new("QC"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 35
    sc.render.resolution_x, sc.render.resolution_y = 480, 720
    cam.location, cam.rotation_euler = (0.0, -6.4, 1.0), (math.radians(90), 0, 0)
    for name, (fn, frames) in CLIPS.items():
        if name == "Idle_Neutral":
            continue
        rig.animation_data.action = bpy.data.actions[name]
        for k in range(8):
            f = 1 + int(k * frames / 8)
            sc.frame_set(f)
            sc.render.filepath = os.path.join(QC_DIR, "%s_%d.png" % (name, k))
            bpy.ops.render.render(write_still=True)
print("RESULT_JSON " + json.dumps(dict(out=OUT, clips=list(CLIPS))))
