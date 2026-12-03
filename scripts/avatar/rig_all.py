import importlib
import bl_common as B
importlib.reload(B)
from bl_common import *

arm = arm_obj()
arm.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ------------------------------------------------------------------ weight source: the original meshes, joined
for n in ("_wsrc",):
    remove_if_exists(n)
srcs = []
for n in ("Adventurer_Body", "Adventurer_Legs", "Adventurer_Feet", "Adventurer_Head"):
    o = bpy.data.objects[n]
    c = o.copy(); c.data = o.data.copy(); c.name = "_tmp_" + n
    bpy.context.scene.collection.objects.link(c)
    c.hide_viewport = False; c.hide_render = True
    mw = o.matrix_world.copy()
    c.parent = None
    c.matrix_world = mw
    for m in list(c.modifiers):
        c.modifiers.remove(m)
    srcs.append(c)
bpy.ops.object.select_all(action='DESELECT')
for c in srcs:
    c.select_set(True)
bpy.context.view_layer.objects.active = srcs[0]
bpy.ops.object.join()
wsrc = bpy.context.view_layer.objects.active
wsrc.name = "_wsrc"
bpy.context.view_layer.update()
group_names = [g.name for g in wsrc.vertex_groups]

# ------------------------------------------------------------------ targets
TRANSFER = ["Avatar_Blazer", "Avatar_Shirt", "Avatar_Sleeve_R", "Avatar_Sleeve_L", "Avatar_Cuff_R", "Avatar_Cuff_L",
            "Avatar_Hand_R", "Avatar_Hand_L", "Avatar_Trousers", "Avatar_ShirtButtons", "Avatar_BlazerButtons",
            "Avatar_Shoe_R", "Avatar_Shoe_L", "Avatar_Sole_R", "Avatar_Sole_L"]

def ensure_groups(ob):
    for g in group_names:
        if g not in ob.vertex_groups:
            ob.vertex_groups.new(name=g)

def finish_weights(ob, limit=4):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=limit)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    # drop groups that ended up with nothing
    used = set()
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight > 1e-4:
                used.add(g.group)
    unused = [vg.name for vg in ob.vertex_groups if vg.index not in used]   # names first: indices shift on removal
    for name in unused:
        ob.vertex_groups.remove(ob.vertex_groups[name])

report = {}
for name in TRANSFER:
    ob = bpy.data.objects[name]
    for m in list(ob.modifiers):
        if m.type in ('ARMATURE', 'DATA_TRANSFER'):
            ob.modifiers.remove(m)
    ob.vertex_groups.clear()
    ensure_groups(ob)
    mod = ob.modifiers.new("WT", 'DATA_TRANSFER')
    mod.object = wsrc
    mod.use_vert_data = True
    mod.data_types_verts = {'VGROUP_WEIGHTS'}
    mod.vert_mapping = 'POLYINTERP_NEAREST'
    mod.layers_vgroup_select_src = 'ALL'
    mod.layers_vgroup_select_dst = 'NAME'
    mod.mix_mode = 'REPLACE'
    mod.mix_factor = 1.0
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    finish_weights(ob)
    attach(ob)
    report[name] = len(ob.vertex_groups)

# ------------------------------------------------------------------ the blazer hem should only partly follow the legs
bz = bpy.data.objects["Avatar_Blazer"]
vg = bz.vertex_groups
if "Hips" not in vg:
    vg.new(name="Hips")
leg_idx = {vg[n].index for n in ("UpperLeg.L", "UpperLeg.R", "LowerLeg.L", "LowerLeg.R") if n in vg}
hips = vg["Hips"]
for v in bz.data.vertices:
    moved = 0.0
    for g in v.groups:
        if g.group in leg_idx:
            cut = g.weight * 0.55
            vg[g.group].add([v.index], g.weight - cut, 'REPLACE')
            moved += cut
    if moved > 0:
        cur = next((g.weight for g in v.groups if g.group == hips.index), 0.0)
        hips.add([v.index], cur + moved, 'REPLACE')

# ------------------------------------------------------------------ rigid parts
for n, bone in (("Avatar_Watch", "Wrist.R"), ("Avatar_WatchDial", "Wrist.R"), ("Avatar_Thread", "Wrist.L")):
    ob = bpy.data.objects[n]
    ob.vertex_groups.clear()
    for m in list(ob.modifiers):
        if m.type == 'ARMATURE':
            ob.modifiers.remove(m)
    bind_rigid(ob, bone)
# head, hair, glasses are already rigid/blended in their build scripts

remove_if_exists("_wsrc")
result = {"groups_per_target": report}
