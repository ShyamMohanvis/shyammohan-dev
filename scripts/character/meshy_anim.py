"""Meshy character (headless Blender): FK animation clips for the Meshy rig (hands stay in the pockets in Idle/Walk/Run). The pose solver and clip generators are the ones used for the first character
(hl_anim_v05.py): poses are world-space limb directions solved with plain forward kinematics, so bone roll conventions do not matter.
Clips (30 fps): Idle, Idle_Neutral, Walk, Run, Wave, Interact, Point, Celebrate. env: IN_BLEND (v2_rigged), OUT_BLEND, QC_DIR (optional pose sheets)
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

E = os.environ
IN, OUT, QC_DIR = E["IN_BLEND"], E["OUT_BLEND"], E.get("QC_DIR", "")
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
OBJ = bpy.data.objects
rig = OBJ["Armature"]
bpy.context.view_layer.update()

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
        pass                                   # hands stay in the jacket pockets: arm bones inherit the torso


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
        pass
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
        pass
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



# ---- gestures for the hands-in-pockets pose: free-arm motion tears the fused jacket (tested), so the gestures are body language:
# torso turns, head looks and nods, weight shifts, a hop. The arms inherit the torso.
def wave(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.6)
    torso(spec, yaw=-0.20 + 0.04 * math.sin(ph * 2), pitch=-0.03, roll=-0.06)
    head_rot(spec, yaw=0.12 * math.sin(ph), pitch=0.10 * math.sin(ph * 2), roll=-0.10)
    for side in (1, -1):
        spec["clavicle." + SIDES[side]] = ("rot", rotq(0, 0, side * 0.05 * math.sin(ph * 2)))
    return spec, Vector((0.015 * math.sin(ph), 0, 0.004 * math.sin(ph * 2)))


def interact(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.6)
    torso(spec, yaw=0.05 * math.sin(ph), pitch=0.10 + 0.02 * math.sin(ph * 2))
    head_rot(spec, yaw=-0.08 * math.sin(ph), pitch=0.10 + 0.06 * math.sin(ph * 2))
    return spec, off


def point(t):
    ph = 2 * math.pi * t
    spec, off = idle(t * 0.5, 0.5)
    torso(spec, yaw=-0.38, pitch=0.04)
    head_rot(spec, yaw=-0.55, pitch=0.02 + 0.01 * math.sin(ph))
    return spec, off


def celebrate(t):
    ph = 2 * math.pi * t
    hop = abs(math.sin(ph))
    spec = {}
    for side in (1, -1):
        leg(spec, side, 0.10 * hop, 0.30 + 0.30 * math.sin(ph) ** 2, 0.0, 0.07)
    torso(spec, yaw=0.12 * math.sin(ph), pitch=-0.10, roll=0.08 * math.sin(ph * 2))
    head_rot(spec, yaw=0.10 * math.sin(ph), pitch=-0.14)
    return spec, Vector((0.0, 0.0, 0.10 * hop - 0.02))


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
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("V2ANIM saved", OUT, [a.name for a in bpy.data.actions])

if QC_DIR:
    os.makedirs(QC_DIR, exist_ok=True)
    exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
    exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
    setup_cycles(int(E.get("SAMPLES", 12)))
    sc.render.resolution_x, sc.render.resolution_y = 360, 560
    for o in OBJ:
        if o.type == "CURVES":
            o.hide_render = False
    cam = bpy.data.objects.new("QC", bpy.data.cameras.new("QC"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 70
    ctr = Vector((0, 0, 0.0))
    cam.location = ctr + Vector((0, -6.0, 0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    studio_v2(cam, ctr, floor_z=-0.952, key_scale=0.38)
    SEL = {"Idle": [1, 31], "Walk": [1, 8, 14, 21], "Run": [1, 6, 11, 16], "Wave": [8, 23], "Point": [30], "Celebrate": [10, 30], "Interact": [20]}
    for name, frames_ in SEL.items():
        rig.animation_data.action = bpy.data.actions[name]
        for f in frames_:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(QC_DIR, "%s_%d.png" % (name, f))
            bpy.ops.render.render(write_still=True)
print("V2ANIM done")
