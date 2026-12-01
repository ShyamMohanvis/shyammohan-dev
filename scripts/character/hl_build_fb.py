"""Headless Blender: render a FaceBuilder head from each of FaceBuilder's own photo cameras, with the SAME studio lighting, exposure,
skin shader and resolution as the v05 bare renders, so the two heads can be compared like for like.

Works from whatever is in the saved .blend: the head = the mesh with most faces (or HEAD_OBJ), cameras = every camera that has a background
photo; the photo id is read from the last 6 digits in the photo file name (the staged names end in them).
env: FB_BLEND, OUT_DIR, PREFIX (default fb), SCALE (default 1), SAMPLES (default 128), HEAD_OBJ (optional)
"""
import json
import math
import os
import re

import bpy
import numpy as np
from mathutils import Vector

E = os.environ
OUT, PREFIX = E["OUT_DIR"], E.get("PREFIX", "fb")
SCALE, SAMPLES = float(E.get("SCALE", 1.0)), int(E.get("SAMPLES", 128))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=E["FB_BLEND"])
sc = bpy.context.scene

meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.data.uv_layers]
head = bpy.data.objects.get(E.get("HEAD_OBJ", "")) or max(meshes, key=lambda o: len(o.data.polygons))
for o in bpy.data.objects:     # the default Cube of a fresh scene would otherwise sit between camera and head
    if o.type == "MESH" and o is not head:
        o.hide_render = True
        o.hide_viewport = True
dims = max(head.dimensions)
m_per_unit = 0.25 / dims if dims > 0 else 1.0           # assume the head is about 25 cm in its longest dimension
print("head object:", head.name, "faces", len(head.data.polygons), "longest dimension (units):", round(dims, 4))

# photo texture: first image found in the head's materials
tex_img = None
for m in head.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
                tex_img = n.image
                break
    if tex_img:
        break


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def setin(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


def skin_material():
    m = bpy.data.materials.new("skin_compare")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = N(nt, "ShaderNodeBsdfPrincipled")
    if tex_img:
        tex_img.colorspace_settings.name = "sRGB"
        tx = N(nt, "ShaderNodeTexImage", image=tex_img, interpolation="Cubic")
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    else:
        setin(b, "Base Color", (0.3, 0.17, 0.12, 1))
    tc = N(nt, "ShaderNodeTexCoord")
    nr = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D"); nr.inputs["Scale"].default_value = 55 * m_per_unit; nr.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], nr.inputs["Vector"])
    rm = N(nt, "ShaderNodeMapRange"); rm.inputs["To Min"].default_value = 0.36; rm.inputs["To Max"].default_value = 0.62
    nt.links.new(nr.outputs["Fac"], rm.inputs["Value"]); nt.links.new(rm.outputs["Result"], b.inputs["Roughness"])
    vor = N(nt, "ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1"); vor.inputs["Scale"].default_value = 1750 * m_per_unit
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    pore = N(nt, "ShaderNodeMapRange"); pore.inputs["From Min"].default_value = 0.0; pore.inputs["From Max"].default_value = 0.35
    nt.links.new(vor.outputs["Distance"], pore.inputs["Value"])
    bump = N(nt, "ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.30; bump.inputs["Distance"].default_value = 0.0003 / max(m_per_unit, 1e-6)
    nt.links.new(pore.outputs["Result"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    setin(b, "Subsurface Weight", 0.55); setin(b, "Subsurface Radius", (1.0, 0.38, 0.24)); setin(b, "Subsurface Scale", 0.0037 / max(m_per_unit, 1e-6))
    setin(b, "Specular IOR Level", 0.5); setin(b, "Coat Weight", 0.04)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


skin = skin_material()
head.data.materials.clear()
head.data.materials.append(skin)

# keep only mesh objects visible; hide helpers, cameras are only used as viewpoints
for o in bpy.data.objects:
    if o.type in ("LIGHT",):
        bpy.data.objects.remove(o, do_unlink=True)

sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.denoiser = SAMPLES, True, "OPENIMAGEDENOISE"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    gp = [d for d in prefs.devices if d.type in ("OPTIX", "CUDA")]
    for d in prefs.devices:
        d.use = d in gp
    sc.cycles.device = "GPU" if gp else "CPU"
except Exception:
    sc.cycles.device = "CPU"
sc.render.film_transparent = True
sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGBA"
sc.view_settings.view_transform, sc.view_settings.exposure = "Standard", -0.3
world = bpy.data.worlds.new("studio"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.52, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5


def sun(name, strength, angle):
    d = bpy.data.lights.new(name, "SUN"); d.energy = strength; d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    return o


key, fill, rim = sun("key", 1.9, 10), sun("fill", 0.8, 14), sun("rim", 1.3, 6)
bbox = [head.matrix_world @ Vector(c) for c in head.bound_box]
centre = sum(bbox, Vector()) / 8
manifest = {}
for cam in [o for o in bpy.data.objects if o.type == "CAMERA"]:
    imgs = [bg.image for bg in cam.data.background_images if bg.image]
    if not imgs:
        continue
    m = re.search(r"(\d{6})\.[A-Za-z]+$", imgs[0].filepath or imgs[0].name)
    if not m:
        continue
    pid = m.group(1)
    w, h = imgs[0].size
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w * SCALE), int(h * SCALE), 100
    sc.camera = cam
    cam.data.show_background_images = False
    bpy.context.view_layer.update()
    mw = cam.matrix_world
    fwd, right, upv = (mw.to_3x3() @ Vector((0, 0, -1))), (mw.to_3x3() @ Vector((1, 0, 0))), (mw.to_3x3() @ Vector((0, 1, 0)))
    cpos = mw.translation
    key.location, fill.location, rim.location = cpos - right * 0.35 + upv * 0.30, cpos + right * 0.40, centre + fwd * 0.5 + upv * 0.35
    for lt in (key, fill, rim):
        lt.rotation_euler = (centre - lt.location).to_track_quat("-Z", "Y").to_euler()
    path = os.path.join(OUT, f"{PREFIX}_{pid}.png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    manifest[pid] = os.path.basename(path)
json.dump(manifest, open(os.path.join(OUT, f"{PREFIX}_manifest.json"), "w"), indent=1)
print("RESULT_JSON " + json.dumps({"head": head.name, "rendered": len(manifest), "texture": tex_img.name if tex_img else None, "device": sc.cycles.device}))
