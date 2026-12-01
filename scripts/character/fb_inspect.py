"""Headless Blender: describe a saved FaceBuilder (or any) .blend WITHOUT needing the KeenTools add-on.

env: FB_BLEND (input), REPORT (output json, optional).  Run:  blender --background --python fb_inspect.py
Confirms the project can be reopened, and lists what is in it: head mesh, UVs, textures, shape keys, cameras with their photos.
"""
import json
import os
import sys

import bpy

path = os.environ["FB_BLEND"]
bpy.ops.wm.open_mainfile(filepath=path)
rep = {"file": path, "blender": bpy.app.version_string, "scene_res": [bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y],
       "unit_scale": bpy.context.scene.unit_settings.scale_length, "objects": [], "cameras": [], "images": []}
for ob in bpy.data.objects:
    d = {"name": ob.name, "type": ob.type, "parent": ob.parent.name if ob.parent else None, "hide_render": ob.hide_render,
         "location": [round(v, 4) for v in ob.location], "scale": [round(v, 4) for v in ob.scale],
         "custom_props": [k for k in ob.keys() if any(s in k.lower() for s in ("keentools", "fb", "face"))][:8]}
    if ob.type == "MESH":
        me = ob.data
        d.update(verts=len(me.vertices), faces=len(me.polygons), uv_layers=[u.name for u in me.uv_layers],
                 materials=[m.name for m in me.materials if m], shape_keys=len(me.shape_keys.key_blocks) if me.shape_keys else 0,
                 dimensions=[round(v, 4) for v in ob.dimensions], vertex_groups=len(ob.vertex_groups))
    rep["objects"].append(d)
    if ob.type == "CAMERA":
        cd = ob.data
        bgs = []
        for bg in cd.background_images:
            if bg.image:
                bgs.append({"image": bg.image.name, "path": bpy.path.abspath(bg.image.filepath), "size": list(bg.image.size)})
        rep["cameras"].append({"name": ob.name, "lens_mm": round(cd.lens, 3), "sensor_width": cd.sensor_width, "sensor_fit": cd.sensor_fit,
                               "shift": [round(cd.shift_x, 4), round(cd.shift_y, 4)], "backgrounds": bgs,
                               "location": [round(v, 4) for v in ob.location]})
for im in bpy.data.images:
    rep["images"].append({"name": im.name, "size": list(im.size), "packed": im.packed_file is not None, "path": bpy.path.abspath(im.filepath),
                          "exists": os.path.exists(bpy.path.abspath(im.filepath)) if im.filepath else None})
meshes = [o for o in rep["objects"] if o["type"] == "MESH"]
rep["head_candidate"] = max(meshes, key=lambda o: o.get("faces", 0))["name"] if meshes else None
rep["summary"] = {"meshes": len(meshes), "cameras": len(rep["cameras"]), "cameras_with_photo": sum(1 for c in rep["cameras"] if c["backgrounds"]),
                  "images": len(rep["images"])}
out = os.environ.get("REPORT")
if out:
    json.dump(rep, open(out, "w"), indent=1)
print("RESULT_JSON " + json.dumps({"head_candidate": rep["head_candidate"], **rep["summary"],
                                    "head": next((o for o in rep["objects"] if o["name"] == rep["head_candidate"]), None)}))
