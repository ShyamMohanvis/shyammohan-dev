"""Headless Blender: turn the rigged production character into a web-ready GLB (skinned, 8 clips, face morph targets).

What changes for the web: Cycles hair strands -> 4.7k flat ribbon strands (skinned to the head bone); procedural eye shader -> painted iris
texture on the globes (UV = orthographic projection along the gaze axis, glossy coat instead of the cornea dome); head albedo and the neck blend
baked to one 2048 texture; clothing and accessories joined into one mesh each; bones the portfolio code looks up are renamed (UpperArm.R, ...).
env: IN_BLEND (v05a), OUT_GLB, WORK_DIR (textures)
"""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

E = os.environ
IN, OUT, WORK = E["IN_BLEND"], E["OUT_GLB"], E["WORK_DIR"]
os.makedirs(WORK, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
OBJ = bpy.data.objects
rig, head, body = OBJ["Armature"], OBJ["FBHead"], OBJ["Body"]
rng = np.random.default_rng(5)
bpy.context.view_layer.update()


def principled(name, color, rough=0.6, metal=0.0, image=None, coat=0.0, double_sided=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if image is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = image
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = color
    m.use_backface_culling = not double_sided
    return m


def skin_to_bone(ob, bone):
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    ob.parent, ob.parent_type, ob.parent_bone = rig, "OBJECT", ""
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.data.transform(rig.matrix_world.inverted())                  # vertices were baked in world space; glTF skinned meshes live in armature-local space
    ob.data.update()
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    ob.modifiers.new("Armature", "ARMATURE").object = rig


# ------------------------------------------------------------------ head albedo: bake the final look (photo albedo + neck blend) to 2048
img = bpy.data.images.new("head_albedo_web", 2048, 2048, alpha=False)
mat = head.data.materials[0]
tx = mat.node_tree.nodes.new("ShaderNodeTexImage")
tx.image = img
for n in mat.node_tree.nodes:
    n.select = False
tx.select = True
mat.node_tree.nodes.active = tx
sc.render.engine = "CYCLES"
sc.cycles.samples = 4
sc.cycles.device = "GPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type in ("OPTIX", "CUDA")
except Exception:
    sc.cycles.device = "CPU"
sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = False
sc.render.bake.use_pass_color = True
sc.render.bake.margin = 6
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.bake(type="DIFFUSE")
img.filepath_raw = os.path.join(WORK, "head_albedo_2048.jpg")
img.file_format = "JPEG"
img.save()
print("baked head albedo ->", img.filepath_raw)
head.data.materials.clear()
head.data.materials.append(principled("skin_head_web", None, rough=0.55, image=img))
body.data.materials[0] = principled("skin_body_web", tuple(next(n for n in body.data.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value), rough=0.6)

# ------------------------------------------------------------------ eyes: painted iris texture on the globes
SZ = 512
yy, xx = np.mgrid[0:SZ, 0:SZ]
X, Z = (xx + 0.5) / SZ * 2 - 1, 1 - (yy + 0.5) / SZ * 2
Rr = np.sqrt(X ** 2 + Z ** 2)
theta = np.degrees(np.arcsin(np.clip(Rr, 0, 1)))                    # angle from the gaze axis
ang = np.arctan2(Z, X)
fib = 0.78 + 0.22 * (np.sin(ang * 46 + 3 * np.sin(ang * 7)) * 0.5 + 0.5) * (np.sin(ang * 23) * 0.5 + 0.5)
col = np.zeros((SZ, SZ, 3), np.float32)
sclera = np.array([0.80, 0.76, 0.72])
col[:] = sclera
iris_mask = theta < 30.5
col[iris_mask] = (np.array([0.20, 0.10, 0.05]) * fib[iris_mask, None])                          # brown iris with fibres
col[(theta >= 20) & (theta < 30.5)] *= 0.55                                                     # darker outer iris and limbal ring
col[(theta > 28) & (theta < 31.5)] = np.array([0.05, 0.03, 0.02])                               # limbal ring
col[theta < 12.0] = np.array([0.01, 0.01, 0.012])                                               # pupil
ipath = os.path.join(WORK, "eye_iris_512.png")
im = bpy.data.images.new("eye_iris", SZ, SZ)
rgba = np.dstack([np.clip(col, 0, 1), np.ones((SZ, SZ))]).astype(np.float32)
im.pixels.foreach_set(rgba[::-1].ravel())
im.filepath_raw, im.file_format = ipath, "PNG"
im.save()
eye_mat = principled("eye_web", None, rough=0.08, image=im, coat=1.0)
for k in ("L", "R"):
    g = OBJ["Eye_" + k]
    me = g.data
    mw = g.matrix_world.copy()
    uvl = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    q = g.matrix_world.to_quaternion().inverted()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co.normalized()      # object space: gaze axis is -Y
            uvl.data[li].uv = (0.5 + 0.5 * v.x, 0.5 + 0.5 * v.z)
    me.materials.clear()
    me.materials.append(eye_mat)
    bpy.data.objects.remove(OBJ["Eye_%s_cornea" % k], do_unlink=True)
    car = OBJ["Caruncle_" + k]
    car.data.materials.clear()
    car.data.materials.append(principled("caruncle_web", (0.42, 0.13, 0.12, 1), rough=0.4))
    for ob in (g, car):                                                      # bake the object transform into the mesh, then skin to the eye bone
        bpy.context.view_layer.update()
        ob.parent = None
        ob.data.transform(ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
        ob.data.update()
        skin_to_bone(ob, "eye." + k)
    # eye UVs were made in object space before baking the transform, so they stay valid

# ------------------------------------------------------------------ hair: flat ribbon strands
hair = OBJ["Hair"]
hc = hair.data
n_pts = len(hc.points)
pos = np.empty(n_pts * 3, np.float32)
hc.points.foreach_get("position", pos)
P_all = pos.reshape(-1, 3)
M = np.array(hair.matrix_world)
P_all = P_all @ M[:3, :3].T + M[:3, 3]
starts = np.array([c.first_point_index for c in hc.curves])
counts = np.array([c.points_length for c in hc.curves])
head_c = np.array(rig.data.bones["head"].head_local) + np.array(rig.matrix_world.translation)
verts, faces = [], []
NP, keep_every = 10, 3
chosen = [i for i in range(len(starts)) if (i % 9) in (0, 4)]
for si in chosen:
    pts = P_all[starts[si]:starts[si] + counts[si]]
    if len(pts) < 4:
        continue
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    tt = np.linspace(0, seg[-1], NP)
    rs = np.stack([np.interp(tt, seg, pts[:, c]) for c in range(3)], axis=1)
    tan = np.gradient(rs, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    out = rs - head_c
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12
    wdir = np.cross(tan, out)
    wdir /= np.linalg.norm(wdir, axis=1, keepdims=True) + 1e-12
    half = np.linspace(0.00110, 0.00040, NP)[:, None]
    base = len(verts)
    for i in range(NP):
        verts.append(rs[i] - wdir[i] * half[i])
        verts.append(rs[i] + wdir[i] * half[i])
    for i in range(NP - 1):
        a = base + 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
me = bpy.data.meshes.new("HairMesh")
me.from_pydata([tuple(v) for v in verts], [], faces)
me.update()
hair_ob = bpy.data.objects.new("Hair", me)
sc.collection.objects.link(hair_ob)
hair_ob.name = "HairMesh"
me.materials.append(principled("hair_web", (0.004, 0.004, 0.005, 1), rough=0.5, double_sided=True))
for p in me.polygons:
    p.use_smooth = True
skin_to_bone(hair_ob, "head")
print("hair ribbons: strands %d, tris %d" % (len(chosen), len(faces) * 2))
bpy.data.objects.remove(hair, do_unlink=True)
if "Lashes" in OBJ:
    bpy.data.objects.remove(OBJ["Lashes"], do_unlink=True)

# ------------------------------------------------------------------ glasses and outfit: join, skin
glass_names = [o.name for o in OBJ if o.type == "MESH" and o.name.split("_")[0] in ("Rim", "Lens", "Temple", "Bridge")]
for n in glass_names:
    ob = OBJ[n]
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.parent = None
    ob.matrix_world = Matrix.Identity(4)
    for mod in list(ob.modifiers):
        if mod.type == "BEVEL":
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
    if "lens" in ob.data.materials[0].name:
        ob.data.materials[0] = principled("lens_web", (0.8, 0.85, 0.9, 1), rough=0.05)
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            try:
                setattr(ob.data.materials[0], attr, val)
            except (AttributeError, TypeError):
                pass
        bsdf = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Alpha"].default_value = 0.12
    skin_to_bone(ob, "head")
outfit_names = [o.name for o in OBJ if o.type == "MESH" and o.parent is rig and o.name not in ("Body", "FBHead", "HairMesh") and o.name not in glass_names
                and not o.name.startswith(("Eye_", "Caruncle_"))]
print("outfit parts:", outfit_names)


def join(names, new_name):
    bpy.ops.object.select_all(action="DESELECT")
    objs = [OBJ[n] for n in names if n in OBJ]
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = new_name
    objs[0].data.name = new_name
    return objs[0]


outfit = join(outfit_names, "Outfit")
glasses = join(glass_names, "Glasses")
eyes = join(["Eye_L", "Eye_R", "Caruncle_L", "Caruncle_R"], "Eyes")
for ob in (outfit, glasses, eyes):
    ob.parent = rig
    if not [m for m in ob.modifiers if m.type == "ARMATURE"]:
        ob.modifiers.new("Armature", "ARMATURE").object = rig
for ob in (outfit,):
    for vg in list(ob.vertex_groups):
        pass

# ------------------------------------------------------------------ bone names the portfolio's Character.jsx looks up
RENAME = {"upperarm01.L": "UpperArm.L", "upperarm01.R": "UpperArm.R", "lowerarm01.L": "LowerArm.L", "lowerarm01.R": "LowerArm.R",
          "wrist.L": "Wrist.L", "wrist.R": "Wrist.R", "head": "Head", "neck01": "Neck"}


def iter_fcurves(act):
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                yield from cb.fcurves


fixed = 0
for old, new in RENAME.items():
    rig.data.bones[old].name = new
    for act in bpy.data.actions:
        for fc in iter_fcurves(act):
            if 'pose.bones["%s"]' % old in fc.data_path:           # renaming a bone does not rewrite the curves that animate it
                fc.data_path = fc.data_path.replace('pose.bones["%s"]' % old, 'pose.bones["%s"]' % new)
                fixed += 1
    for ob in OBJ:
        if ob.type == "MESH" and old in ob.vertex_groups:
            ob.vertex_groups[old].name = new
print("fcurves remapped to the renamed bones:", fixed)
for ob in OBJ:
    if ob.type == "MESH":
        ob.hide_render = False
print("final meshes:", [(o.name, len(o.data.vertices), len(o.data.polygons)) for o in OBJ if o.type == "MESH"])

# ------------------------------------------------------------------ export
bpy.ops.object.select_all(action="DESELECT")
for o in OBJ:
    if o.type in ("MESH", "ARMATURE"):
        o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=False, export_materials="EXPORT",
                          export_image_format="JPEG", export_jpeg_quality=90, export_animations=True, export_animation_mode="ACTIONS",
                          export_force_sampling=True, export_frame_step=1, export_skins=True, export_morph=True, export_morph_normal=False,
                          export_yup=True, export_cameras=False, export_lights=False, export_extras=False)
print("RESULT_JSON " + json.dumps(dict(glb=OUT, size=os.path.getsize(OUT))))
