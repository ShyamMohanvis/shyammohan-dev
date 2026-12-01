import importlib, os, math
import bl_common as B
importlib.reload(B)
from bl_common import *

arm = arm_obj()
set_pose(None, 1)
arm.data.pose_position = 'POSE'

# ---- merge parts that share a material, so the web build draws and skins fewer meshes
GROUPS = {
    "Avatar_Blazer": ["Avatar_Sleeve_R", "Avatar_Sleeve_L"],
    "Avatar_Shirt": ["Avatar_Cuff_R", "Avatar_Cuff_L"],
    "Avatar_Hand_R": ["Avatar_Hand_L"],
    "Avatar_Shoe_R": ["Avatar_Shoe_L"],
    "Avatar_Sole_R": ["Avatar_Sole_L"],
}
merged = {}
for main, others in GROUPS.items():
    objs = [bpy.data.objects.get(main)] + [bpy.data.objects.get(n) for n in others]
    objs = [o for o in objs if o is not None and o.type == 'MESH']
    if len(objs) < 2:
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    merged[main] = len(objs)
for old, new in (("Avatar_Hand_R", "Avatar_Hands"), ("Avatar_Shoe_R", "Avatar_Shoes"), ("Avatar_Sole_R", "Avatar_Soles")):
    o = bpy.data.objects.get(old)
    if o:
        o.name = new
        o.data.name = new

# ---- a slightly lighter charcoal so the blazer still reads in the dark sets
m = bpy.data.materials.get("Blazer")
if m:
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = hex_lin("#464d55")
    m.diffuse_color = hex_lin("#464d55")

# ---- export
root = bpy.data.objects['RootNode']
sel = [root, arm] + [o for o in bpy.data.objects if o.name.startswith("Avatar_") and o.type == 'MESH']
for o in bpy.data.objects:
    o.select_set(False)
for o in sel:
    o.hide_viewport = False; o.hide_set(False); o.select_set(True)
bpy.context.view_layer.objects.active = arm
out = B.P.REPO + "/assets-src/chars/shyam_avatar_raw.glb"
bpy.ops.export_scene.gltf(
    filepath=out, export_format='GLB', use_selection=True,
    export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
    export_skins=True, export_apply=False, export_yup=True,
    export_image_format='JPEG', export_jpeg_quality=88,
    export_materials='EXPORT', export_cameras=False, export_lights=False,
)
result = {"merged": merged, "meshes": sorted(o.name for o in bpy.data.objects if o.name.startswith("Avatar_") and o.type == 'MESH'), "bytes": os.path.getsize(out)}
