"""Headless Blender: MPFB2 male body + default rig (163 bones incl. face) carrying the FaceBuilder head, eyes, hair and glasses.

The head assets (built in model units by hl_eyes_v02 / hl_hair_glasses_v02) are scaled by metres-per-unit x HEAD_SCALE and moved so their
globe centres coincide with the rig's eye bones. Head skin weights are copied from the nearest MPFB vertices (neck, jaw, lids, eyes
bones); the MPFB head is deleted above the neck. Eyes follow their eye bones, hair/lashes/glasses follow the head bone.
env: IN_BLEND (v02b), OUT_BLEND, RENDER_DIR (optional preview), HEAD_SCALE (default 0.96)
"""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())

E = os.environ
IN, OUT, RENDER_DIR = E["IN_BLEND"], E["OUT_BLEND"], E.get("RENDER_DIR", "")
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
meta = json.load(open(IN.replace("v02b_hair_glasses", "v02a_eyes").replace(".blend", ".json")))
S = meta["m_per_unit"]
HEAD_SCALE = float(E.get("HEAD_SCALE", 0.96))
s = S * HEAD_SCALE
OBJ = bpy.data.objects
head = OBJ["FBHead"]
glasses = [o for o in bpy.data.collections["Glasses"].objects]
eyes = {k: [OBJ["Eye_" + k], OBJ["Eye_%s_cornea" % k], OBJ["Caruncle_" + k]] for k in ("L", "R")}
hairs = [OBJ["Hair"], OBJ["Lashes"]]
for o in list(OBJ):                                  # drop the scene's default stand-ins and photo-camera rig
    if o.type in ("LIGHT", "CAMERA") or (o.type == "MESH" and o.name == "Cube"):
        bpy.data.objects.remove(o, do_unlink=True)

# ------------------------------------------------------------------ body + rig
macro = TargetService.get_default_macro_info_dict()
macro["gender"] = 1.0
base = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
rig = HumanService.add_builtin_rig(base, "default", import_weights=True)
base.name, rig.name = "Body", "Armature"
# MPFB keeps its macro targets (male, proportions...) as shape keys: the stored vertices are the unshaped base, the rig and every later
# measurement belong to the shaped body. Bake the mix into the mesh first.
bpy.ops.object.select_all(action="DESELECT")
base.select_set(True)
bpy.context.view_layer.objects.active = base
if base.data.shape_keys:
    n_keys = len(base.data.shape_keys.key_blocks)
    bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    print("baked %d shape keys into the body mesh" % n_keys)
print("rig matrix identity:", rig.matrix_world == Matrix.Identity(4), "bones", len(rig.data.bones))
eye_L, eye_R = rig.data.bones["eye.L"].head_local.copy(), rig.data.bones["eye.R"].head_local.copy()
eye_mid = (eye_L + eye_R) / 2
print("rig eye mid", tuple(round(c, 4) for c in eye_mid), "separation mm", round((eye_L - eye_R).length * 1000, 1))

# ------------------------------------------------------------------ move the head assets onto the rig
C_mid = (Vector(meta["globe_C"]["R"]) + Vector(meta["globe_C"]["L"])) / 2
T = Matrix.Translation(eye_mid) @ Matrix.Scale(s, 4) @ Matrix.Translation(-C_mid)
for ob in [head] + glasses:
    ob.data.transform(T)
    ob.data.update()
for pair in eyes.values():
    for ob in pair:
        ob.matrix_world = T @ ob.matrix_world
for ob in hairs:
    hc = ob.data
    n = len(hc.points)
    pos = np.empty(n * 3, np.float32)
    hc.points.foreach_get("position", pos)
    P = pos.reshape(-1, 3)
    P = P @ np.array(T.to_3x3()).T + np.array(T.translation)
    hc.points.foreach_set("position", P.ravel().astype(np.float32))
    rad = np.empty(n, np.float32)
    hc.points.foreach_get("radius", rad)
    hc.points.foreach_set("radius", rad * s)
    hc.update_tag()
bpy.context.view_layer.update()

# ------------------------------------------------------------------ copy skin weights onto the FaceBuilder head
src = base.copy()
src.data = base.data.copy()
sc.collection.objects.link(src)
from mathutils.kdtree import KDTree
bone_names = {b.name for b in rig.data.bones}
src_names = {vg.index: vg.name for vg in src.vertex_groups}
kd = KDTree(len(src.data.vertices))
for i, v in enumerate(src.data.vertices):
    kd.insert(src.matrix_world @ v.co, i)
kd.balance()
src_w = [{src_names[g.group]: g.weight for g in v.groups if src_names[g.group] in bone_names} for v in src.data.vertices]
for name in bone_names:
    head.vertex_groups.new(name=name)
for hv in head.data.vertices:
    acc = {}
    for _co, idx, dist in kd.find_n(head.matrix_world @ hv.co, 4):
        w = 1.0 / (dist + 1e-5)
        for name, wt in src_w[idx].items():
            acc[name] = acc.get(name, 0.0) + wt * w
    top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]
    tot = sum(w for _n, w in top) or 1.0
    for name, w in top:
        head.vertex_groups[name].add([hv.index], w / tot, "REPLACE")
bpy.data.objects.remove(src, do_unlink=True)
print("head vertex groups:", len(head.vertex_groups))

# ------------------------------------------------------------------ clean the MPFB body: body vertices only, head removed above the neck
bm = bmesh.new()
bm.from_mesh(base.data)
dl = bm.verts.layers.deform.verify()
gi = base.vertex_groups["body"].index
drop = [v for v in bm.verts if gi not in v[dl] or v.co.z > 1.495]
bmesh.ops.delete(bm, geom=drop, context="VERTS")
bm.to_mesh(base.data)
bm.free()
base.data.update()
for vg in list(base.vertex_groups):
    if vg.name not in bone_names:
        base.vertex_groups.remove(vg)
print("body verts after clean:", len(base.data.vertices), "groups", len(base.vertex_groups))

# ------------------------------------------------------------------ skin materials
tex = bpy.data.images.load(E.get("TEXTURE", r"D:/shyammohan-dev/assets/character/textures/facebuilder/facebuilder_shyam_albedo_4096_v03.png"))
tex.pack()
S_samples = json.load(open(r"D:/shyammohan-dev/assets/character/blender_source/_work/tex_samples_v02.json"))
skin_head = skin_material("skin_head", tex, 1.0)
head.data.materials.clear()
head.data.materials.append(skin_head)
# body skin colour: median of the cheek/forehead texture samples (sRGB texture -> linear base colour)
px = np.empty(4096 * 4096 * 4, np.float32)
tex.pixels.foreach_get(px)
px = px.reshape(4096, 4096, 4)
pts = [px[int(round((1 - sm["uv"][1]) * 4095)), int(round(sm["uv"][0] * 4095))][:3] for sm in S_samples if sm["name"] in ("cheek_L", "cheek_R", "forehead")]
col = np.median(np.array(pts), axis=0)
col = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)      # pixels read back as sRGB values -> linear base colour
print("body skin base colour (linear):", col.round(3))
base.data.materials.clear()
base.data.materials.append(skin_material("skin_body", None, 1.0, flat_color=(float(col[0]), float(col[1]), float(col[2]), 1.0)))
del px

# ------------------------------------------------------------------ parenting and skinning
for ob in (head, base):
    ob.parent = rig
    ob.parent_type = "OBJECT"
    ob.matrix_parent_inverse = rig.matrix_world.inverted()
    for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
        ob.modifiers.remove(m)
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig


def parent_to_bone(ob, bone):
    """Keep the object where it is: parent with an identity inverse, read what Blender's bone parent matrix does, then cancel it."""
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_parent_inverse = Matrix.Identity(4)
    bpy.context.view_layer.update()
    ob.matrix_parent_inverse = (ob.matrix_world @ ob.matrix_basis.inverted()).inverted()


bpy.context.view_layer.update()
for k, pair in eyes.items():
    for ob in pair:
        parent_to_bone(ob, "eye." + k)
for ob in hairs + glasses:
    parent_to_bone(ob, "head")
base.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)

# ------------------------------------------------------------------ preview
if RENDER_DIR:
    os.makedirs(RENDER_DIR, exist_ok=True)
    setup_cycles(int(E.get("SAMPLES", 64)))
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
    cam.data.lens = 50
    sc.camera = cam
    for name, (loc, rot, res) in {"front": ((0, -5.2, 0.92), (90, 0, 0), (1000, 1700)), "left45": ((3.7, -3.7, 0.92), (90, 0, 45), (1000, 1700))}.items():
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], 100
        studio(cam, Vector((0, 0, 0.9)))
        sc.render.filepath = os.path.join(RENDER_DIR, "body_preview_%s.png" % name)
        bpy.ops.render.render(write_still=True)
print("RESULT_JSON " + json.dumps(dict(out=OUT, head_scale=HEAD_SCALE)))
