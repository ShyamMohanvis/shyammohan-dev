"""v2 stage 8 (headless Blender): web-ready GLB of the v2 character (skinned, 8 clips).

What changes for the web: procedural materials -> plain Principled (colour / roughness / the head albedo texture); Cycles hair strands -> flat ribbon strands skinned
to the head bone; the procedural eye -> a painted iris texture on the globes (cornea domes dropped, glossy coat instead); lashes dropped; bones the portfolio code
looks up are renamed (UpperArm.R, ...). env: IN_BLEND (v2_animated), OUT_GLB, WORK_DIR, ALBEDO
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
rig = OBJ["Armature"]
bpy.context.view_layer.update()
rng = np.random.default_rng(5)


def principled(name, color=(0.5, 0.5, 0.5, 1), rough=0.6, metal=0.0, image=None, coat=0.0, double_sided=False, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Coat Weight", coat), ("Sheen Weight", 0.0)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if image is not None:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = image
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = color
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        for attr, val in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
    m.use_backface_culling = not double_sided
    return m


def web_from(mat, image=None):
    """Plain Principled copy of a (possibly procedural) material: base colour, roughness, metallic."""
    src = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if src is None:
        return principled(mat.name + "_web")
    col = tuple(src.inputs["Base Color"].default_value)
    return principled(mat.name + "_web", col, rough=float(src.inputs["Roughness"].default_value), metal=float(src.inputs["Metallic"].default_value), image=image,
                      coat=float(src.inputs["Coat Weight"].default_value) if "Coat Weight" in src.inputs else 0.0)


def skin_to_bone(ob, bone):
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    ob.parent, ob.parent_type, ob.parent_bone = rig, "OBJECT", ""
    ob.matrix_parent_inverse = Matrix.Identity(4)
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    ob.modifiers.new("Armature", "ARMATURE").object = rig


# ------------------------------------------------------------------ body skin: head albedo texture + one flat body tone
albedo = bpy.data.images.load(E["ALBEDO"])
albedo.colorspace_settings.name = "sRGB"
body = OBJ["Body"]
head_src, body_src = body.data.materials[0], body.data.materials[1]
bsdf = next(n for n in body_src.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
body.data.materials[0] = principled("skin_head_web", rough=0.58, image=albedo)
body.data.materials[1] = principled("skin_body_web", tuple(bsdf.inputs["Base Color"].default_value), rough=0.62)

# ------------------------------------------------------------------ eyes: painted iris on the globes, drop the cornea domes
SZ = 512
yy, xx = np.mgrid[0:SZ, 0:SZ]
X, Zc = (xx + 0.5) / SZ * 2 - 1, 1 - (yy + 0.5) / SZ * 2
Rr = np.sqrt(X ** 2 + Zc ** 2)
theta = np.degrees(np.arcsin(np.clip(Rr, 0, 1)))
ang = np.arctan2(Zc, X)
fib = 0.78 + 0.22 * (np.sin(ang * 46 + 3 * np.sin(ang * 7)) * 0.5 + 0.5) * (np.sin(ang * 23) * 0.5 + 0.5)
col = np.zeros((SZ, SZ, 3), np.float32)
col[:] = np.array([0.80, 0.76, 0.72])
iris = theta < 30.5
col[iris] = np.array([0.20, 0.10, 0.05]) * fib[iris, None]
col[(theta >= 20) & (theta < 30.5)] *= 0.55
col[(theta > 28) & (theta < 31.5)] = np.array([0.05, 0.03, 0.02])
col[theta < 12.0] = np.array([0.01, 0.01, 0.012])
im = bpy.data.images.new("eye_iris", SZ, SZ)
rgba = np.dstack([np.clip(col, 0, 1), np.ones((SZ, SZ))]).astype(np.float32)
im.pixels.foreach_set(rgba[::-1].ravel())
im.filepath_raw, im.file_format = os.path.join(WORK, "eye_iris_512.png"), "PNG"
im.save()
eyes = OBJ["Eyes"]
mat_names = [m.name for m in eyes.data.materials]
bm = bmesh.new()
bm.from_mesh(eyes.data)
cornea_idx = {i for i, n in enumerate(mat_names) if n.startswith("cornea")}
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in cornea_idx], context="FACES")
globe_idx = [i for i, n in enumerate(mat_names) if n.startswith("eye_mat")]
uv = bm.loops.layers.uv.verify()
for gi in globe_idx:
    faces = [f for f in bm.faces if f.material_index == gi]
    verts = {v for f in faces for v in f.verts}
    C = sum((v.co for v in verts), Vector()) / len(verts)
    for f in faces:
        for l in f.loops:
            d = (l.vert.co - C).normalized()
            l[uv].uv = (0.5 + 0.5 * d.x, 0.5 + 0.5 * d.z)
bm.to_mesh(eyes.data)
bm.free()
eye_web, car_web = principled("eye_web", rough=0.08, image=im, coat=1.0), principled("caruncle_web", (0.42, 0.13, 0.12, 1), rough=0.4)
for i, n in enumerate(mat_names):
    eyes.data.materials[i] = eye_web if n.startswith("eye_mat") else (car_web if n.startswith("caruncle") else eyes.data.materials[i])
eyes.data.update()
print("V2EX eyes: %d verts, materials %s" % (len(eyes.data.vertices), mat_names))

# ------------------------------------------------------------------ hair: flat ribbon strands
hair = OBJ["Hair"]
hc = hair.data
n_pts = len(hc.points)
pos = np.empty(n_pts * 3, np.float32)
hc.points.foreach_get("position", pos)
M = np.array(hair.matrix_world)
P_all = pos.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
starts = np.array([c.first_point_index for c in hc.curves])
counts = np.array([c.points_length for c in hc.curves])
head_c = np.array(rig.data.bones["head"].head_local) + np.array(rig.matrix_world.translation)
verts, faces = [], []
NP = 8
chosen = [i for i in range(len(starts)) if i % int(E.get("HAIR_STEP", 6)) == 0]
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
    half = np.linspace(0.00200, 0.00065, NP)[:, None]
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
hair_ob = bpy.data.objects.new("HairMesh", me)
sc.collection.objects.link(hair_ob)
me.materials.append(principled("hair_web", (0.011, 0.010, 0.011, 1), rough=0.46, double_sided=True))
for p in me.polygons:
    p.use_smooth = True
skin_to_bone(hair_ob, "head")
print("V2EX hair ribbons: strands %d, tris %d" % (len(chosen), len(faces) * 2))
bpy.data.objects.remove(hair, do_unlink=True)
if "Lashes" in OBJ:
    bpy.data.objects.remove(OBJ["Lashes"], do_unlink=True)

# ------------------------------------------------------------------ plain materials for everything else
for name in ("Blazer", "Shirt", "Trousers", "Shoes", "Watch", "Glasses"):
    ob = OBJ[name]
    bpy.context.view_layer.objects.active = ob
    for mod in list(ob.modifiers):
        if mod.type != "ARMATURE":
            bpy.ops.object.modifier_apply(modifier=mod.name)
    for i, m in enumerate(ob.data.materials):
        if m is None:
            continue
        if m.name.startswith("lens"):
            ob.data.materials[i] = principled("lens_web", (0.8, 0.85, 0.9, 1), rough=0.05, alpha=0.12)
        else:
            ob.data.materials[i] = web_from(m)
for name in ("Blazer", "Shirt", "Trousers"):
    for m in OBJ[name].data.materials:
        m.use_backface_culling = False                       # cloth shells have open edges, keep both sides visible
bpy.ops.object.select_all(action="DESELECT")

# ------------------------------------------------------------------ web LOD: hidden body skin removed, shells decimated
def tri_count(o):
    return sum(max(len(p.vertices) - 2, 1) for p in o.data.polygons)


bm = bmesh.new()
bm.from_mesh(body.data)
drop = []
for f in bm.faces:
    c = f.calc_center_median()
    keep = c.z > 1.47 or (c.z > 1.34 and abs(c.x) < 0.13) or (abs(c.x) > 0.32 and c.z < 0.95)       # head, neck + chest V, hands
    if not keep:
        drop.append(f)
before = tri_count(body)
bmesh.ops.delete(bm, geom=drop, context="FACES")
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context="VERTS")
bm.to_mesh(body.data)
bm.free()
print("V2EX body: %d -> %d triangles (skin under clothes removed)" % (before, tri_count(body)))
RATIOS = {"Blazer": 0.42, "Shirt": 0.30, "Trousers": 0.5, "Shoes": 0.22}
for name, ratio in RATIOS.items():
    ob = OBJ[name]
    before = tri_count(ob)
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new("dec", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print("V2EX %s: %d -> %d triangles" % (name, before, tri_count(ob)))
print("V2EX total triangles:", sum(tri_count(o) for o in OBJ if o.type == "MESH" and not o.name.startswith("studio_")))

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
            if 'pose.bones["%s"]' % old in fc.data_path:
                fc.data_path = fc.data_path.replace('pose.bones["%s"]' % old, 'pose.bones["%s"]' % new)
                fixed += 1
    for ob in OBJ:
        if ob.type == "MESH" and old in ob.vertex_groups:
            ob.vertex_groups[old].name = new
print("V2EX fcurves remapped:", fixed)
for ob in OBJ:
    if ob.type == "MESH":
        ob.hide_render = False
print("V2EX final meshes:", [(o.name, len(o.data.vertices), len(o.data.polygons)) for o in OBJ if o.type == "MESH"])

# ------------------------------------------------------------------ export
for o in list(OBJ):
    if o.type in ("CAMERA", "LIGHT") or o.name.startswith("studio_"):
        OBJ.remove(o, do_unlink=True)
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
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace(".glb", "_exported.blend"))
