"""v2 stage 7a (headless Blender): join the outfit parts, build the skeleton (MPFB-style bone names so the clip generators and Character.jsx keep working),
skin the body (heat-map weights) and transfer the weights to every garment mesh; rigid accessories are bound to one bone.
env: IN_BLEND (v2_outfit2), OUT_BLEND
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
OBJ = bpy.data.objects


def select_only(objs, active=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]


# ---- unparent everything from the review turntable
for o in list(OBJ):
    if o.parent is not None and o.parent.type == "EMPTY":
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
for n in ("FBHead", "fbCamera", "turntable"):
    if n in OBJ:
        OBJ.remove(OBJ[n], do_unlink=True)


def join(names, new_name):
    objs = [OBJ[n] for n in names if n in OBJ]
    if len(objs) < 1:
        return None
    for o in objs:
        for m in list(o.modifiers):
            if m.type != "ARMATURE":
                pass
    select_only(objs)
    bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = new_name
    res.data.name = new_name
    return res


def names_with(*prefixes, exclude=()):
    return [o.name for o in OBJ if o.type == "MESH" and o.name.startswith(prefixes) and o.name not in exclude]


blazer = join(names_with("Blazer", "Lapel_", "Collar", "Pocket_", "Button_"), "Blazer")
shirt = join(names_with("Shirt"), "Shirt")
trousers = join(names_with("Trousers", "Waistband", "Belt", "Buckle"), "Trousers")
shoes = join(names_with("Shoe_", "Lace_"), "Shoes")
watch = join(names_with("Watch_"), "Watch")
glasses = join(names_with("Rim_", "Lens_", "Temple_", "Bridge"), "Glasses")
eyes = join(names_with("Eye_", "Caruncle_"), "Eyes")
for o in OBJ:
    print("V2RIG object", o.name, o.type, len(o.data.vertices) if o.type == "MESH" else "")

# ---- skeleton
JOINTS = {
    "root": ((0, 0, 0), (0, 0, 0.12)),
    "pelvis": ((0, 0.0, 0.93), (0, 0.0, 1.00)),
    "spine05": ((0, -0.005, 1.00), (0, -0.005, 1.07)),
    "spine04": ((0, -0.008, 1.07), (0, -0.008, 1.15)),
    "spine03": ((0, -0.010, 1.15), (0, -0.010, 1.23)),
    "spine02": ((0, -0.012, 1.23), (0, -0.012, 1.31)),
    "spine01": ((0, -0.012, 1.31), (0, -0.012, 1.39)),
    "neck01": ((0, -0.012, 1.39), (0, -0.012, 1.44)),
    "neck02": ((0, -0.012, 1.44), (0, -0.012, 1.48)),
    "neck03": ((0, -0.012, 1.48), (0, -0.012, 1.52)),
    "head": ((0, -0.012, 1.52), (0, -0.012, 1.72)),
}
PARENT = {"pelvis": "root", "spine05": "pelvis", "spine04": "spine05", "spine03": "spine04", "spine02": "spine03", "spine01": "spine02",
          "neck01": "spine01", "neck02": "neck01", "neck03": "neck02", "head": "neck03"}
for s, side in ((1, "L"), (-1, "R")):
    JOINTS["clavicle." + side] = ((s * 0.02, -0.02, 1.39), (s * 0.17, -0.005, 1.385))
    JOINTS["upperarm01." + side] = ((s * 0.19, 0.0, 1.36), (s * 0.287, -0.017, 1.06))
    JOINTS["lowerarm01." + side] = ((s * 0.287, -0.017, 1.06), (s * 0.344, -0.071, 0.909))
    JOINTS["wrist." + side] = ((s * 0.344, -0.071, 0.909), (s * 0.375, -0.090, 0.800))
    JOINTS["upperleg01." + side] = ((s * 0.085, -0.010, 0.92), (s * 0.130, 0.020, 0.48))
    JOINTS["lowerleg01." + side] = ((s * 0.130, 0.020, 0.48), (s * 0.166, 0.050, 0.09))
    JOINTS["foot." + side] = ((s * 0.166, 0.048, 0.085), (s * 0.186, -0.090, 0.022))
    PARENT.update({"clavicle." + side: "spine01", "upperarm01." + side: "clavicle." + side, "lowerarm01." + side: "upperarm01." + side,
                   "wrist." + side: "lowerarm01." + side, "upperleg01." + side: "pelvis", "lowerleg01." + side: "upperleg01." + side, "foot." + side: "lowerleg01." + side})
arm_data = bpy.data.armatures.new("Armature")
rig = bpy.data.objects.new("Armature", arm_data)
sc.collection.objects.link(rig)
select_only([rig])
bpy.ops.object.mode_set(mode="EDIT")
for name, (h, t) in JOINTS.items():
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = Vector(h), Vector(t)
    b.roll = 0.0
for name, par in PARENT.items():
    arm_data.edit_bones[name].parent = arm_data.edit_bones[par]
    # connected chains keep the joint positions exactly
bpy.ops.object.mode_set(mode="OBJECT")
print("V2RIG bones:", len(arm_data.bones))

# ---- body skin: heat-map weights
body = OBJ["Body"]
select_only([body, rig], active=rig)
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
vg = {g.index: g.name for g in body.vertex_groups}
cnt = {n: 0 for n in JOINTS}
for v in body.data.vertices:
    for g in v.groups:
        if g.weight > 0.05:
            cnt[vg[g.group]] += 1
empty = [n for n, c in cnt.items() if c == 0 and n != "root"]
print("V2RIG body weights: groups", len(body.vertex_groups), "empty bones:", empty)

# ---- garments: transfer from the body by nearest surface point, then limit and normalise
def skin_from_body(ob):
    for n in JOINTS:
        if n not in ob.vertex_groups:
            ob.vertex_groups.new(name=n)
    mod = ob.modifiers.new("xfer", "DATA_TRANSFER")
    mod.object = body
    mod.use_vert_data = True
    mod.data_types_verts = {"VGROUP_WEIGHTS"}
    mod.vert_mapping = "POLYINTERP_NEAREST"
    mod.layers_vgroup_select_src = "ALL"
    mod.layers_vgroup_select_dst = "NAME"
    mod.mix_mode = "REPLACE"
    select_only([ob])
    bpy.ops.object.modifier_apply(modifier=mod.name)
    select_only([ob, rig], active=rig)
    bpy.ops.object.parent_set(type="ARMATURE_NAME")


for ob in (blazer, shirt, trousers, shoes):
    skin_from_body(ob)
    select_only([ob])
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    print("V2RIG skinned", ob.name, len(ob.data.vertices))

# ---- rigid accessories
def bind_rigid(ob, bone):
    """Meshes: weight 1 to one bone through an armature modifier (survives glTF export). Hair curves: bone parent (origin is the bone TAIL in Blender)."""
    if ob.type == "MESH":
        g = ob.vertex_groups.new(name=bone)
        g.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        ob.parent = rig
        ob.matrix_parent_inverse = rig.matrix_world.inverted()
    else:
        ob.parent = rig
        ob.parent_type = "BONE"
        ob.parent_bone = bone
        pb = rig.pose.bones[bone]
        ob.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))).inverted()


for ob in (eyes, glasses, OBJ.get("Lashes"), OBJ.get("Hair")):
    if ob is not None:
        bind_rigid(ob, "head")
bind_rigid(watch, "wrist.L")
for o in bpy.data.objects:
    if o.type == "MESH" and o.parent is None and o is not body:
        print("V2RIG unparented:", o.name)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2RIG saved", E["OUT_BLEND"])
