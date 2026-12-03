"""Web GLB of the rigged Meshy character (headless Blender).

The mesh is the welded + decimated LOD (UVs and the three original textures kept; metallicRoughness and normal maps are shrunk to 1024). The rig is lifted so the soles sit at y=0
in the glTF. Bone names the portfolio's Character.jsx looks up are renamed (Head, Neck); the ARM bones are deliberately given names Character.jsx does not search for
(ArmUpper/ArmLower/ArmHand): the hands are fused into the jacket pockets of the source mesh, so the procedural arm aiming for pointing/celebrating would tear the jacket.
env: IN_BLEND (meshy_animated.blend), OUT_GLB, TEX_SMALL (default 1024), LIFT_ONLY (skip image resizing)
"""
import json
import os

import bpy
import numpy as np

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
OBJ = bpy.data.objects
rig, body = OBJ["Armature"], OBJ["MeshyBody"]
for o in list(OBJ):
    if o.type in ("CAMERA", "LIGHT") or o.name.startswith(("studio_", "QC", "cam")):
        OBJ.remove(o, do_unlink=True)
zmin = min((body.matrix_world @ v.co).z for v in body.data.vertices)
rig.location.z += -zmin
bpy.context.view_layer.update()
print("MX lifted by %.3f m; mesh vertices %d, triangles %d" % (-zmin, len(body.data.vertices), sum(max(len(p.vertices) - 2, 1) for p in body.data.polygons)))

SMALL = int(E.get("TEX_SMALL", 1024))
mat = body.data.materials[0]
if E.get("BASECOLOR"):                                   # optional retinted copy of the base colour map (the original Meshy texture stays untouched)
    node = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name == "Image_0")
    new_img = bpy.data.images.load(E["BASECOLOR"])
    new_img.colorspace_settings.name = "sRGB"
    node.image = new_img
    print("MX base colour map replaced by", E["BASECOLOR"])
for n in mat.node_tree.nodes:
    if n.type == "TEX_IMAGE" and n.image:
        print("MX texture", n.image.name, tuple(n.image.size), n.image.colorspace_settings.name)
        if n.image.name in ("Image_1", "Image_2") and not E.get("LIFT_ONLY"):
            n.image.scale(SMALL, SMALL)
RENAME = {"neck01": "Neck", "head": "Head", "upperarm01.L": "ArmUpper.L", "upperarm01.R": "ArmUpper.R", "lowerarm01.L": "ArmLower.L", "lowerarm01.R": "ArmLower.R",
          "wrist.L": "ArmHand.L", "wrist.R": "ArmHand.R"}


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
    if old in body.vertex_groups:
        body.vertex_groups[old].name = new
print("MX fcurves remapped:", fixed, "actions:", [a.name for a in bpy.data.actions])
bpy.ops.object.select_all(action="DESELECT")
body.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=E["OUT_GLB"], export_format="GLB", use_selection=True, export_apply=False, export_materials="EXPORT",
                          export_image_format="JPEG", export_jpeg_quality=88, export_animations=True, export_animation_mode="ACTIONS",
                          export_force_sampling=True, export_frame_step=1, export_skins=True, export_morph=False, export_yup=True,
                          export_cameras=False, export_lights=False, export_extras=False)
print("RESULT_JSON " + json.dumps(dict(glb=E["OUT_GLB"], size=os.path.getsize(E["OUT_GLB"]))))
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_GLB"].replace(".glb", "_exported.blend"))
