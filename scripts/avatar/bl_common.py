import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

import os
SCR = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, "/")
if SCR not in sys.path:
    sys.path.insert(0, SCR)
import avatar_params as P

# ---------------------------------------------------------------- maths
def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else 1.0
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + (b - a) * t

def G(x, z, cx, cz, sx, sz):
    return math.exp(-(((x - cx) / sx) ** 2 + ((z - cz) / sz) ** 2) * 0.5)

def interp_table(rows, z):
    """rows: list of tuples whose first item is z (ascending). Linear interpolation of the rest."""
    if z <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(lerp(p, q, t) for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def hex_lin(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), a)

# ---------------------------------------------------------------- scene
def arm_obj():
    return bpy.data.objects['CharacterArmature']

def new_collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

def link(obj, coll_name="Avatar"):
    c = new_collection(coll_name)
    for oc in list(obj.users_collection):
        oc.objects.unlink(obj)
    c.objects.link(obj)

def remove_if_exists(name):
    o = bpy.data.objects.get(name)
    if o:
        m = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if m and m.users == 0 and isinstance(m, bpy.types.Mesh):
            bpy.data.meshes.remove(m)

# ---------------------------------------------------------------- materials
def make_material(name, hex_color, rough=0.7, metal=0.0, image=None, alpha=None):
    mat = bpy.data.materials.get(name)
    if mat:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = hex_lin(hex_color)        # so the solid-mode preview shows the colour
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = hex_lin(hex_color)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if image is not None:
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if alpha is not None:
        bsdf.inputs['Alpha'].default_value = alpha
        mat.surface_render_method = 'BLENDED'
    return mat

# ---------------------------------------------------------------- loft
def ring_points(center, ax, ay, rx, ry, n, e=1.0, yoff=(0.0, 0.0)):
    """A superellipse ring. ax, ay are the two in-plane unit axes. yoff = (front, back) extents along ay
    when you want an asymmetric ring: ry is then ignored and ay spans [-back, +front]."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        cx_ = math.copysign(abs(c) ** e, c)
        sy_ = math.copysign(abs(s) ** e, s)
        if yoff != (0.0, 0.0):
            front, back = yoff
            mid = (front - back) / 2.0
            half = (front + back) / 2.0
            v = center + ax * (rx * cx_) + ay * (mid + half * sy_)
        else:
            v = center + ax * (rx * cx_) + ay * (ry * sy_)
        pts.append(v)
    return pts

def loft(bm, rings, close_start=True, close_end=True):
    """rings: list of lists of Vector, equal length each. Returns list of bm verts rings."""
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vr[0])
    for r in range(len(vr) - 1):
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((vr[r][i], vr[r][j], vr[r + 1][j], vr[r + 1][i]))
            except ValueError:
                pass
    if close_start:
        try: bm.faces.new(vr[0][::-1])
        except ValueError: pass
    if close_end:
        try: bm.faces.new(vr[-1])
        except ValueError: pass
    return vr

def to_object(bm, name, mats=(), smooth=True, coll="Avatar"):
    remove_if_exists(name)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    link(ob, coll)
    return ob

def subsurf_apply(ob, levels=1):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    m = ob.modifiers.new("Subsurf", 'SUBSURF')
    m.levels = levels
    m.render_levels = levels
    bpy.ops.object.modifier_apply(modifier=m.name)

def recalc_normals(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()

def tube(bm, pts, radii, n=14, up=Vector((0, 0, 1)), e=1.0, cap_start=True, cap_end=True):
    """A tube through the points `pts`. radii[i] is a number or an (a, b) pair of half-extents along the
    two cross-section axes (u = up x tangent, v = tangent x u)."""
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        a = pts[min(i + 1, len(pts) - 1)]
        b = pts[max(i - 1, 0)]
        t = (a - b).normalized()
        upv = up if abs(t.dot(up)) < 0.95 else Vector((0, 1, 0))
        u = upv.cross(t).normalized()
        v = t.cross(u).normalized()
        r = radii[i]
        ra, rb = (r, r) if not isinstance(r, (tuple, list)) else r
        rings.append(ring_points(p, u, v, ra, rb, n, e=e))
    return loft(bm, rings, close_start=cap_start, close_end=cap_end)

def sphere_at(bm, center, radii, segs=12, rings=8, rot=None):
    res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in res['verts']:
        p = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
        if rot is not None:
            p = rot @ p
        v.co = p + Vector(center)
    return res['verts']

def mirror_x(bm_verts_fn):
    pass

# ---------------------------------------------------------------- rig
def bind_rigid(ob, bone, arm=None):
    arm = arm or arm_obj()
    vg = ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    attach(ob, arm)

def attach(ob, arm=None):
    arm = arm or arm_obj()
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    if not any(m.type == 'ARMATURE' for m in ob.modifiers):
        mod = ob.modifiers.new("Armature", 'ARMATURE')
        mod.object = arm

def set_pose(action_name, frame):
    """Evaluate one of the character's animation clips from a clean pose (Blender 5 needs the action slot)."""
    arm = arm_obj()
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    arm.data.pose_position = 'POSE'
    arm.animation_data.action = None
    if action_name:
        act = bpy.data.actions["CharacterArmature|" + action_name]
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
        bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()

# ---------------------------------------------------------------- render a check image
def render_view(path, loc, target, ortho=None, fov=30, res=(900, 900), engine='BLENDER_WORKBENCH', objs=None, texture=True):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("_cam")
    if not cam:
        cd = bpy.data.cameras.new("_cam")
        cam = bpy.data.objects.new("_cam", cd)
        sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.angle = math.radians(fov)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_start = 0.01
    cam.data.clip_end = 50
    sc.camera = cam
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    if engine == 'BLENDER_WORKBENCH':
        sh = sc.display.shading
        sh.light = 'STUDIO'
        sh.color_type = 'TEXTURE' if texture else 'MATERIAL'
        sh.show_cavity = False
        sh.show_object_outline = False
        sc.display.shading.studio_light = 'studio.sl' if 'studio.sl' in [l.name for l in bpy.context.preferences.studio_lights] else sc.display.shading.studio_light
    w = bpy.data.worlds.get("_w") or bpy.data.worlds.new("_w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.35, 0.36, 0.38, 1)
    # hide anything not listed
    if objs is not None:
        for o in bpy.data.objects:
            if o.name == "_cam":
                continue
            o.hide_render = o.name not in objs
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
