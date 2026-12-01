import importlib, random
import bl_common as B
importlib.reload(B.P)
importlib.reload(B)
from bl_common import *
from mathutils import noise
import build_head_table as T
P = B.P

M_HAIR = make_material("Hair", P.COL["hair"], rough=0.5)
M_FRAME = make_material("Glasses", "#0e0e11", rough=0.22)

# ------------------------------------------------------------------ hair
def thickness(z):
    return lerp(0.011, 0.026, smoothstep(1.64, 1.72, z)) + 0.016 * smoothstep(1.72, 1.775, z)

def hairline(x, y):
    """Lowest z the hair reaches over the front of the head."""
    return 1.782 - 0.050 * smoothstep(0.022, 0.082, abs(x)) - (0.012 * smoothstep(0.0, 0.05, x))

def zmin_at(x, y, z):
    zm = 1.628
    if y > 0.012:
        zm = max(zm, lerp(1.628, hairline(x, y), smoothstep(0.012, 0.045, y)))
    d = math.hypot((abs(x) - 0.0745) / 0.034, (y + 0.012) / 0.046)       # keep the ears clear
    if d < 1.0:
        zm = max(zm, lerp(1.628, 1.697, smoothstep(1.0, 0.45, d)))
    return zm + 0.003 * noise.noise(Vector((x, y, 0)) * 90.0)

def base_pt(z, a):
    hw, yf, yb = interp_table(T.TABLE, min(z, 1.7925))
    t = thickness(z)
    c, s = math.cos(a), math.sin(a)
    cx = math.copysign(abs(c) ** 0.94, c)
    sy = math.copysign(abs(s) ** 0.94, s)
    front, back = yf + t * 0.85, yb + t
    mid, half = (front - back) / 2.0, (front + back) / 2.0
    zz = z + t * smoothstep(1.72, 1.7925, z) * 1.1
    return Vector(((hw + t * 0.9) * cx, mid + half * sy, zz))

random.seed(21)
CENTER = Vector((0, -0.006, 1.70))
# bump centres, biased to the top and the front where the hair is fullest
centres = []
for k in range(78):
    a = random.uniform(0, math.tau)
    z = random.choice([1.64, 1.67, 1.70, 1.72, 1.74, 1.75, 1.76, 1.77, 1.78, 1.79, 1.77, 1.75])
    p = base_pt(z, a)
    R = random.uniform(0.022, 0.036)
    H = random.uniform(0.010, 0.021) * (0.6 + 0.6 * smoothstep(1.66, 1.78, z))
    centres.append((p, R, H))

NS = 64
zl = [1.622 + i * 0.0068 for i in range(0, 25)] + [1.7925]
bm = bmesh.new()
rings = []
for z in zl:
    ring = []
    for i in range(NS):
        a = 2 * math.pi * i / NS
        p = base_pt(z, a)
        bump = 0.0
        for (cp, R, H) in centres:
            d = (p - cp).length
            if d < R:
                t = 1.0 - d / R
                bump = max(bump, H * (t * t * (3 - 2 * t)) ** 1.2)
        bump += 0.0022 * noise.noise(p * 140.0)
        n = (p - CENTER).normalized()
        q = p + n * bump
        zm = zmin_at(q.x, q.y, q.z)
        if q.z < zm:
            q.z = zm
        ring.append(bm.verts.new(q))
    rings.append(ring)
for r in range(len(rings) - 1):
    for i in range(NS):
        j = (i + 1) % NS
        try: bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
        except ValueError: pass
try: bm.faces.new(rings[-1])
except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0012)
# drop any faces that collapsed to nothing
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-8], context='FACES')
bm.normal_update()
hair = to_object(bm, "Avatar_Hair", [M_HAIR], smooth=True)
solid = hair.modifiers.new("Solid", 'SOLIDIFY'); solid.thickness = 0.005; solid.offset = -1.0
bpy.context.view_layer.objects.active = hair
bpy.ops.object.modifier_apply(modifier=solid.name)
recalc_normals(hair)
for p in hair.data.polygons: p.use_smooth = True
bind_rigid(hair, "Head")

# ------------------------------------------------------------------ glasses
def squircle_loop(cx, cz, hw, hh, y, n=40, e=0.76):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        pts.append(Vector((cx + hw * math.copysign(abs(c) ** e, c), y, cz + hh * math.copysign(abs(s) ** e, s))))
    return pts

def closed_tube(bm, loop, r, n=6):
    m = len(loop)
    rings = []
    for i, p in enumerate(loop):
        t = (loop[(i + 1) % m] - loop[(i - 1) % m]).normalized()
        u = Vector((0, 1, 0)).cross(t).normalized()
        v = t.cross(u).normalized()
        rings.append([bm.verts.new(p + u * (r * math.cos(2 * math.pi * k / n)) + v * (r * math.sin(2 * math.pi * k / n))) for k in range(n)])
    for i in range(m):
        j = (i + 1) % m
        for k in range(n):
            l = (k + 1) % n
            try: bm.faces.new((rings[i][k], rings[j][k], rings[j][l], rings[i][l]))
            except ValueError: pass

bm = bmesh.new()
FY = 0.093
for side in (1, -1):
    closed_tube(bm, squircle_loop(side * 0.0455, 1.687, 0.0335, 0.0268, FY), 0.0027, n=6)
tube(bm, [(0.0125, FY, 1.697), (0.005, 0.103, 1.701), (-0.005, 0.103, 1.701), (-0.0125, FY, 1.697)], [0.0027] * 4, n=6, up=Vector((0, 1, 0)))
for side in (1, -1):
    tube(bm, [(side * 0.0785, FY - 0.002, 1.698), (side * 0.0800, 0.04, 1.696), (side * 0.0825, -0.02, 1.690), (side * 0.0815, -0.04, 1.676)], [0.0026] * 4, n=6, up=Vector((0, 0, 1)))
glasses = to_object(bm, "Avatar_Glasses", [M_FRAME], smooth=True)
bind_rigid(glasses, "Head")

result = {"hair_tris": sum(len(p.vertices) - 2 for p in hair.data.polygons), "glasses_tris": sum(len(p.vertices) - 2 for p in glasses.data.polygons)}
