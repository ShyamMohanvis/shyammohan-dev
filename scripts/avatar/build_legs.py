import importlib
import bl_common as B
importlib.reload(B.P)
importlib.reload(B)
from bl_common import *
P = B.P

M_TROUSERS = make_material("Trousers", P.COL["trousers"], rough=0.82)
M_SHOE = make_material("Shoes", P.COL["shoe"], rough=0.32)
M_SOLE = make_material("Soles", "#1b1613", rough=0.6)

# ------------------------------------------------------------------ trousers
LEG = [  # z, half-width x, half-depth y, x offset of the centre line
    (0.930, 0.068, 0.088, 0.092), (0.850, 0.073, 0.091, 0.096), (0.700, 0.072, 0.086, 0.103),
    (0.600, 0.066, 0.077, 0.107), (0.534, 0.061, 0.070, 0.110), (0.450, 0.057, 0.066, 0.113),
    (0.300, 0.054, 0.062, 0.116), (0.180, 0.052, 0.058, 0.118), (0.115, 0.056, 0.061, 0.119),
    (0.090, 0.058, 0.063, 0.119),
]
bm = bmesh.new()
# pelvis block (mostly hidden under the blazer)
PELVIS = [(0.84, 0.148, 0.120, 0.106), (0.92, 0.148, 0.122, 0.106), (1.00, 0.140, 0.120, 0.104), (1.06, 0.132, 0.114, 0.098)]
loft(bm, [ring_points(Vector((0, 0, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), hw, 0, 40, e=0.9, yoff=(yf, yb)) for (z, hw, yf, yb) in PELVIS], close_start=False, close_end=True)
for side in (1, -1):
    rings = []
    for z, hx, hy, cx in LEG:
        rings.append(ring_points(Vector((side * cx, 0.002, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), hx, hy, 24))
    loft(bm, rings, close_start=True, close_end=True)
trousers = to_object(bm, "Avatar_Trousers", [M_TROUSERS], smooth=True)
recalc_normals(trousers)

# ------------------------------------------------------------------ shoes (formal black leather), loft along +Y
SHOE = [  # y, half-width, z top, z bottom
    (-0.084, 0.032, 0.066, 0.006), (-0.066, 0.039, 0.081, 0.004), (-0.030, 0.045, 0.092, 0.004),
    (0.012, 0.048, 0.090, 0.004), (0.058, 0.049, 0.070, 0.004), (0.108, 0.051, 0.049, 0.004),
    (0.158, 0.050, 0.040, 0.004), (0.204, 0.043, 0.034, 0.005), (0.238, 0.030, 0.026, 0.007), (0.252, 0.012, 0.019, 0.010),
]
for side, nm in ((1, "R"), (-1, "L")):
    bm = bmesh.new()
    rings = []
    for y, w, zt, zb in SHOE:
        zc, rz = (zt + zb) / 2, (zt - zb) / 2
        rings.append(ring_points(Vector((side * 0.119, y, zc)), Vector((1, 0, 0)), Vector((0, 0, 1)), w, rz, 22, e=0.72))
    loft(bm, rings, close_start=True, close_end=True)
    # a thin sole plate
    sole = []
    for y, w, zt, zb in SHOE:
        sole.append(ring_points(Vector((side * 0.119, y, 0.004)), Vector((1, 0, 0)), Vector((0, 0, 1)), w + 0.002, 0.0042, 22, e=0.9))
    shoe = to_object(bm, f"Avatar_Shoe_{nm}", [M_SHOE], smooth=True)
    recalc_normals(shoe)
    bm2 = bmesh.new()
    loft(bm2, sole, close_start=True, close_end=True)
    s = to_object(bm2, f"Avatar_Sole_{nm}", [M_SOLE], smooth=True)
    recalc_normals(s)

result = {"trouser_tris": sum(len(p.vertices) - 2 for p in trousers.data.polygons)}
