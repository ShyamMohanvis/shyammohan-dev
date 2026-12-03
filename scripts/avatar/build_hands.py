import importlib
import bl_common as B
importlib.reload(B.P)
importlib.reload(B)
from bl_common import *
P = B.P

M_HAND = make_material("Skin_Hands", P.COL["hand"], rough=0.62)
M_METAL = make_material("Watch_Metal", "#c9ccd2", rough=0.24, metal=1.0)
M_DIAL = make_material("Watch_Dial", "#dcd4c2", rough=0.35)
M_THREAD = make_material("Thread", P.COL["thread"], rough=0.9)

# finger joints for the RIGHT hand (+x), taken from the skeleton's finger bones
FINGERS = {
    "index":  ([(.690, .066, 1.434), (.717, .068, 1.433), (.749, .071, 1.439), (.778, .073, 1.442), (.806, .075, 1.443)], [.0106, .0100, .0094, .0087, .0070]),
    "middle": ([(.690, .042, 1.434), (.719, .041, 1.433), (.760, .041, 1.437), (.800, .041, 1.439), (.832, .041, 1.440)], [.0108, .0102, .0096, .0088, .0070]),
    "ring":   ([(.690, .016, 1.434), (.716, .014, 1.438), (.749, .008, 1.441), (.782, .004, 1.445), (.810, .001, 1.447)], [.0100, .0095, .0090, .0083, .0066]),
    "pinky":  ([(.688, -.006, 1.434), (.705, -.009, 1.438), (.731, -.016, 1.441), (.757, -.024, 1.444), (.780, -.030, 1.446)], [.0086, .0082, .0077, .0071, .0058]),
    "thumb":  ([(.598, .046, 1.431), (.626, .075, 1.419), (.652, .100, 1.410), (.674, .120, 1.404), (.690, .134, 1.400)], [.0138, .0128, .0116, .0105, .0086]),
}

def mx(p, side):
    return (p[0] * side, p[1], p[2])

for side, nm in ((1, "R"), (-1, "L")):
    bm = bmesh.new()
    # palm
    palm = []
    for x, yc, hy, hz in [(0.574, 0.036, 0.033, 0.0175), (0.600, 0.036, 0.039, 0.0178), (0.640, 0.036, 0.045, 0.0172), (0.676, 0.035, 0.049, 0.0158), (0.696, 0.035, 0.048, 0.0140)]:
        palm.append(ring_points(Vector((side * x, yc, 1.433)), Vector((0, 1, 0)), Vector((0, 0, 1)), hy, hz, 14, e=0.9))
    loft(bm, palm, close_start=True, close_end=True)
    # thenar pad at the base of the thumb
    sphere_at(bm, (side * 0.625, 0.064, 1.427), (0.033, 0.028, 0.015), segs=10, rings=6)
    # fingers
    for key, (pts, rad) in FINGERS.items():
        pts = [mx(p, side) for p in pts]
        tube(bm, pts, rad, n=8, up=Vector((0, 0, 1)))
        # fingertip: round it off with a small sphere
        t = Vector(pts[-1])
        sphere_at(bm, t, (rad[-1] * 1.0, rad[-1] * 1.0, rad[-1] * 1.0), segs=8, rings=4)
    hand = to_object(bm, f"Avatar_Hand_{nm}", [M_HAND], smooth=True)
    recalc_normals(hand)

# ---- watch on the right wrist (the left of the photo), thread on the left wrist
bm = bmesh.new()
tube(bm, [(0.601, 0.034, 1.433), (0.634, 0.034, 1.433)], [(0.0352, 0.0352)] * 2, n=24, up=Vector((0, 0, 1)))
sphere_at(bm, (0.617, 0.034, 1.4725), (0.0215, 0.0215, 0.0065), segs=24, rings=8)
watch = to_object(bm, "Avatar_Watch", [M_METAL], smooth=True)
bm = bmesh.new()
sphere_at(bm, (0.617, 0.034, 1.4772), (0.0165, 0.0165, 0.0030), segs=24, rings=6)
dial = to_object(bm, "Avatar_WatchDial", [M_DIAL], smooth=True)
bm = bmesh.new()
for x in (-0.603, -0.614, -0.625):
    tube(bm, [(x, 0.034, 1.433), (x - 0.004, 0.034, 1.433)], [(0.0335, 0.0335)] * 2, n=20, up=Vector((0, 0, 1)))
thread = to_object(bm, "Avatar_Thread", [M_THREAD], smooth=True)

result = {"hand_tris": sum(len(p.vertices) - 2 for p in bpy.data.objects["Avatar_Hand_R"].data.polygons)}
