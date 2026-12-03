import importlib
import bl_common as B
importlib.reload(B.P)
importlib.reload(B)
from bl_common import *
P = B.P

N_SEG = 64
# (z, half-width, front y, back y) of the skull, chin to crown. y runs from -back to +front.
TABLE = [
    (1.560, 0.040, 0.040, 0.050), (1.572, 0.030, 0.058, 0.050), (1.580, 0.032, 0.068, 0.056),
    (1.590, 0.036, 0.075, 0.066), (1.600, 0.042, 0.079, 0.076), (1.620, 0.050, 0.081, 0.092),
    (1.640, 0.060, 0.082, 0.100), (1.660, 0.069, 0.083, 0.103), (1.680, 0.074, 0.085, 0.105),
    (1.700, 0.078, 0.084, 0.106), (1.720, 0.078, 0.088, 0.106), (1.740, 0.077, 0.083, 0.104),
    (1.760, 0.072, 0.076, 0.098), (1.775, 0.062, 0.066, 0.086), (1.785, 0.045, 0.050, 0.068),
    (1.790, 0.025, 0.030, 0.042), (1.7925, 0.004, 0.006, 0.008),
]

def z_levels():
    zs = [1.560, 1.572, 1.580, 1.590, 1.600]
    z = 1.605
    while z < 1.770:
        zs.append(round(z, 4)); z += 0.0068
    zs += [1.775, 1.782, 1.788, 1.7925]
    return zs

def feature_dy(x, z):
    """How far the surface is pushed forward (+y) at a point on the front of the face."""
    ax = abs(x)
    d = 0.0
    d += G(x, z, 0, 1.676, 0.009, 0.028) * 0.020            # nose bridge
    d += G(x, z, 0, 1.658, 0.012, 0.011) * 0.016            # nose tip
    d += G(ax, z, 0.019, 1.652, 0.008, 0.008) * 0.009       # nostril wings
    d += G(x, z, 0, 1.722, 0.065, 0.0075) * 0.007           # brow ridge
    d -= G(ax, z, 0.037, 1.698, 0.017, 0.012) * 0.0045      # eye sockets
    d += G(ax, z, 0.050, 1.664, 0.020, 0.018) * 0.005       # cheekbones
    d += G(x, z, 0, 1.632, 0.022, 0.0065) * 0.006           # lips
    d -= G(x, z, 0, 1.612, 0.020, 0.005) * 0.003            # under the lip
    d += G(x, z, 0, 1.588, 0.020, 0.012) * 0.006            # chin
    return d

bm = bmesh.new()

# ---- skull
rings = []
for z in z_levels():
    hw, yf, yb = interp_table(TABLE, z)
    rings.append(ring_points(Vector((0, 0, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), hw, 0, N_SEG, e=0.94, yoff=(yf, yb)))
head_rings = loft(bm, rings, close_start=True, close_end=True)
head_verts = [v for r in head_rings for v in r]
for v in head_verts:
    if v.co.y > 0.0:
        w = smoothstep(0.0, 0.05, v.co.y)                  # fade the features in off the centre line
        v.co.y += feature_dy(v.co.x, v.co.z) * w
head_vert_set = set(head_verts)   # BMVert objects: their indices are not assigned yet

# ---- neck (separate loft, slightly forward-leaning)
nr = []
for z, rx, ry in [(1.640, 0.053, 0.056), (1.600, 0.054, 0.057), (1.560, 0.056, 0.059), (1.520, 0.059, 0.062), (1.480, 0.063, 0.066), (1.455, 0.067, 0.070)]:
    nr.append(ring_points(Vector((0, -0.013 - (1.64 - z) * 0.02, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), rx, ry, 28))
neck_rings = loft(bm, nr, close_start=False, close_end=True)

# ---- ears (flattened ellipsoids, slightly flared)
ear_faces = set()
for side in (1, -1):
    res = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    ev = res['verts']
    rot = Matrix.Rotation(math.radians(-14 * side), 3, 'Z')
    for v in ev:
        p = Vector((v.co.x * 0.0068, v.co.y * 0.014, v.co.z * 0.029))
        p = rot @ p
        v.co = p + Vector((side * 0.0745, -0.012, 1.651))
    for v in ev:
        for f in v.link_faces:
            ear_faces.add(f.index)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()
neck_vert_idx = set(v.index for r in neck_rings for v in r)

# ---- UVs: project the photo on the front of the face, a flat skin texel everywhere else
uv = bm.loops.layers.uv.new("UVMap")
ecx, ecy, erx, ery = 720.0, 305.0, 122.0, 190.0
bm.faces.index_update()
for f in bm.faces:
    c = f.calc_center_median()
    px, py = P.xz_to_px(c.x, c.z)
    dnorm = math.hypot((px - ecx) / erx, (py - ecy) / ery)
    in_head = all(v in head_vert_set for v in f.verts)
    projected = in_head and c.y > 0.0 and dnorm < 1.3
    for l in f.loops:
        if projected:
            p2 = P.xz_to_px(l.vert.co.x, l.vert.co.z)
            l[uv].uv = P.photo_to_uv(*p2)
        else:
            l[uv].uv = P.FLAT_UV

img = bpy.data.images.get("head_albedo.png")
if img:
    bpy.data.images.remove(img)
img = bpy.data.images.load(P.SCRATCH + "/head_albedo.png")
img.colorspace_settings.name = 'sRGB'
mat = make_material("Skin_Face", P.COL["skin"], rough=0.72, image=img)
ob = to_object(bm, "Avatar_Head", [mat], smooth=True)

# ---- weights: skull on Head, neck blending Neck -> Head
for name in ("Head", "Neck"):
    ob.vertex_groups.new(name=name)
for v in ob.data.vertices:
    wh = smoothstep(1.50, 1.585, v.co.z)
    if wh > 0:
        ob.vertex_groups["Head"].add([v.index], wh, 'REPLACE')
    if wh < 1:
        ob.vertex_groups["Neck"].add([v.index], 1 - wh, 'REPLACE')
attach(ob)

arm = arm_obj()
result = {"head_tris": sum(len(p.vertices) - 2 for p in ob.data.polygons), "verts": len(ob.data.vertices),
          "bbox_min": [round(v, 3) for v in (min(v.co[i] for v in ob.data.vertices) for i in range(3))],
          "bbox_max": [round(v, 3) for v in (max(v.co[i] for v in ob.data.vertices) for i in range(3))]}
