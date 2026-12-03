import importlib
import bl_common as B
importlib.reload(B.P)
importlib.reload(B)
from bl_common import *
P = B.P

M_BLAZER = make_material("Blazer", P.COL["blazer"], rough=0.86)
M_SHIRT = make_material("Shirt", P.COL["shirt"], rough=0.78)
M_BTN_W = make_material("Button_White", "#e8e8ee", rough=0.4)
M_BTN_D = make_material("Button_Dark", "#101214", rough=0.35)

# ------------------------------------------------------------------ blazer body
# (z, half-width, front y, back y)
BODY = [
    (0.840, 0.162, 0.142, 0.114), (0.900, 0.154, 0.137, 0.109), (1.000, 0.143, 0.132, 0.104),
    (1.100, 0.138, 0.128, 0.100), (1.200, 0.143, 0.132, 0.100), (1.300, 0.153, 0.138, 0.104),
    (1.380, 0.172, 0.138, 0.104), (1.430, 0.192, 0.126, 0.098), (1.462, 0.186, 0.108, 0.088),
    (1.486, 0.140, 0.082, 0.074), (1.508, 0.078, 0.066, 0.066),
]

def zs(a, b, step):
    out, z = [], a
    while z < b - 1e-6:
        out.append(round(z, 4)); z += step
    out.append(b)
    return out

def opening(z):
    """Half-width of the V opening at the front of the blazer."""
    if z < 1.06:
        return 0.0
    t = (z - 1.06) / (1.508 - 1.06)
    return 0.012 + 0.092 * (t ** 0.9) if z > 1.06 else 0.0

M = 56    # points per ring
def blazer_ring(z, e=0.9):
    hw, yf, yb = interp_table(BODY, z)
    o = opening(z)
    a1 = math.acos(max(-1.0, min(1.0, o / hw)))        # front-right edge angle, 90 deg when closed
    a_start, a_end = math.pi - a1, 2 * math.pi + a1     # sweep round the back
    mid, half = (yf - yb) / 2.0, (yf + yb) / 2.0
    pts = []
    for i in range(M):
        a = a_start + (a_end - a_start) * i / (M - 1)
        c, s = math.cos(a), math.sin(a)
        x = hw * math.copysign(abs(c) ** e, c)
        y = mid + half * math.copysign(abs(s) ** e, s)
        pts.append(Vector((x, y, z)))
    return pts

bm = bmesh.new()
BZ = zs(0.84, 1.508, 0.037)
rings = [[bm.verts.new(p) for p in blazer_ring(z)] for z in BZ]
for r in range(len(rings) - 1):
    for i in range(M - 1):
        try: bm.faces.new((rings[r][i], rings[r][i + 1], rings[r + 1][i + 1], rings[r + 1][i]))
        except ValueError: pass
# close the front seam below the button
for r in range(len(rings) - 1):
    if opening(BZ[r]) == 0.0 and opening(BZ[r + 1]) == 0.0:
        try: bm.faces.new((rings[r][M - 1], rings[r][0], rings[r + 1][0], rings[r + 1][M - 1]))
        except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)

# lapels: a raised strip along each front edge, widening to a notch near the collar
def lapel(side):
    pts_in, pts_out = [], []
    for z in zs(1.065, 1.43, 0.018):
        hw, yf, yb = interp_table(BODY, z)
        o = opening(z)
        a = math.acos(max(-1.0, min(1.0, o / hw)))
        y_edge = (yf - yb) / 2.0 + (yf + yb) / 2.0 * math.sin(a) ** 0.9
        t = (z - 1.065) / (1.43 - 1.065)
        lw = 0.060 * math.sin(min(1.0, t * 1.12) * math.pi * 0.5) ** 1.2
        if z > 1.36:
            lw *= 1.0 - 0.38 * smoothstep(1.36, 1.40, z)     # the notch
        x_edge = side * o
        pts_in.append(Vector((x_edge, y_edge + 0.004, z)))
        pts_out.append(Vector((x_edge + side * lw, y_edge + 0.010 + 0.006 * t, z)))
    vi = [bm.verts.new(p) for p in pts_in]
    vo = [bm.verts.new(p) for p in pts_out]
    for i in range(len(vi) - 1):
        try: bm.faces.new((vi[i], vo[i], vo[i + 1], vi[i + 1]) if side > 0 else (vi[i], vi[i + 1], vo[i + 1], vo[i]))
        except ValueError: pass
lapel(1); lapel(-1)

# blazer collar: a low band round the back of the neck that flares into the lapels
def partial_ring(cz_, cy_, rx, ry, a_gap, n=36):
    pts = []
    a0, a1 = math.pi / 2 + a_gap, math.pi / 2 + 2 * math.pi - a_gap
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        pts.append(Vector((rx * math.cos(a), cy_ + ry * math.sin(a), cz_)))
    return pts
cring = [partial_ring(1.488, -0.016, 0.098, 0.094, 0.30), partial_ring(1.514, -0.016, 0.088, 0.085, 0.42), partial_ring(1.540, -0.016, 0.091, 0.088, 0.50)]
vr = [[bm.verts.new(p) for p in ring] for ring in cring]
for r in range(len(vr) - 1):
    for i in range(len(vr[r]) - 1):
        try: bm.faces.new((vr[r][i], vr[r][i + 1], vr[r + 1][i + 1], vr[r + 1][i]))
        except ValueError: pass
bm.normal_update()
blazer = to_object(bm, "Avatar_Blazer", [M_BLAZER], smooth=True)
# thickness so the open edges are not paper thin
mod = blazer.modifiers.new("Solid", 'SOLIDIFY'); mod.thickness = 0.008; mod.offset = -1.0
bpy.context.view_layer.objects.active = blazer
bpy.ops.object.modifier_apply(modifier=mod.name)
recalc_normals(blazer)
for p in blazer.data.polygons: p.use_smooth = True

# ------------------------------------------------------------------ sleeves (T-pose, along +-X)
def sleeve(side):
    bm = bmesh.new()
    xs = [0.100, 0.150, 0.200, 0.250, 0.334, 0.450, 0.545, 0.566]
    rad = [(0.058, 0.060), (0.062, 0.064), (0.060, 0.062), (0.056, 0.058), (0.050, 0.052), (0.045, 0.047), (0.041, 0.043), (0.040, 0.042)]
    pts = [(side * x, 0.012 + 0.020 * smoothstep(0.28, 0.57, x), 1.432) for x in xs]
    tube(bm, pts, rad, n=18, up=Vector((0, 0, 1)))
    # shirt cuff
    bm2 = bmesh.new()
    tube(bm2, [(side * 0.545, 0.031, 1.432), (side * 0.590, 0.034, 1.432)], [(0.037, 0.038), (0.036, 0.037)], n=18, up=Vector((0, 0, 1)))
    return bm, bm2

for side, nm in ((1, "R"), (-1, "L")):
    bm, bm2 = sleeve(side)
    o = to_object(bm, f"Avatar_Sleeve_{nm}", [M_BLAZER], smooth=True)
    recalc_normals(o)
    c = to_object(bm2, f"Avatar_Cuff_{nm}", [M_SHIRT], smooth=True)
    recalc_normals(c)

# ------------------------------------------------------------------ shirt
bm = bmesh.new()
SH = [(1.020, 0.130, 0.118, 0.092), (1.100, 0.134, 0.122, 0.094), (1.200, 0.140, 0.128, 0.096),
      (1.300, 0.150, 0.134, 0.099), (1.380, 0.168, 0.136, 0.100), (1.430, 0.188, 0.122, 0.094),
      (1.470, 0.150, 0.098, 0.082), (1.495, 0.095, 0.075, 0.068), (1.510, 0.070, 0.066, 0.066)]
loft(bm, [ring_points(Vector((0, 0, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), hw, 0, 40, e=0.9, yoff=(yf, yb)) for (z, hw, yf, yb) in SH], close_start=True, close_end=False)
# collar band standing up round the neck, open slightly at the front
collar = [(1.498, 0.084, 0.082, 0.30), (1.526, 0.082, 0.080, 0.40), (1.556, 0.088, 0.086, 0.50)]
vr = [[bm.verts.new(p) for p in partial_ring(z, -0.016, rx, ry, gap)] for (z, rx, ry, gap) in collar]
for r in range(len(vr) - 1):
    for i in range(len(vr[r]) - 1):
        try: bm.faces.new((vr[r][i], vr[r][i + 1], vr[r + 1][i + 1], vr[r + 1][i]))
        except ValueError: pass
shirt = to_object(bm, "Avatar_Shirt", [M_SHIRT], smooth=True)
mod = shirt.modifiers.new("Solid", 'SOLIDIFY'); mod.thickness = 0.005; mod.offset = -1.0
bpy.context.view_layer.objects.active = shirt
bpy.ops.object.modifier_apply(modifier=mod.name)
recalc_normals(shirt)

# shirt buttons down the placket
bm = bmesh.new()
for z in (1.36, 1.28, 1.20, 1.12):
    hw, yf, yb = interp_table(SH, z)
    sphere_at(bm, (0, yf + 0.001, z), (0.0075, 0.0035, 0.0075), segs=10, rings=6)
to_object(bm, "Avatar_ShirtButtons", [M_BTN_W], smooth=True)
# blazer button and a little lapel pin
bm = bmesh.new()
sphere_at(bm, (0, 0.152, 1.055), (0.0125, 0.0055, 0.0125), segs=12, rings=8)
sphere_at(bm, (-0.095, 0.143, 1.395), (0.007, 0.004, 0.007), segs=10, rings=6)
to_object(bm, "Avatar_BlazerButtons", [M_BTN_D], smooth=True)

result = {"blazer_tris": sum(len(p.vertices) - 2 for p in blazer.data.polygons)}
