"""Shared helpers for the production-head scripts (headless Blender): node helpers, materials, studio lighting, crop renders.

Import with: exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())  (needs `bpy`, `math`, `Vector` already imported)
"""
import math

import bpy
from mathutils import Vector


def N(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def setin(node, name, value):
    if name in node.inputs:
        node.inputs[name].default_value = value


def fresh_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    return m, nt, next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")


def solid_material(name, color, rough=0.3, metal=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    setin(b, "Specular IOR Level", spec)
    setin(b, "Coat Weight", coat)
    return m


def glass_material(name, ior=1.376, tint=(1, 1, 1, 1), rough=0.0):
    m, nt, out = fresh_material(name)
    g = N(nt, "ShaderNodeBsdfGlass")
    g.inputs["IOR"].default_value = ior
    g.inputs["Roughness"].default_value = rough
    g.inputs["Color"].default_value = tint
    nt.links.new(g.outputs["BSDF"], out.inputs["Surface"])
    return m


def hair_material(name, melanin=0.95, rough=0.30, tint=(1.0, 1.0, 1.0, 1.0), coat=0.15):
    m, nt, out = fresh_material(name)
    h = N(nt, "ShaderNodeBsdfHairPrincipled", parametrization="MELANIN")
    setin(h, "Melanin", melanin)
    setin(h, "Melanin Redness", 0.6)
    setin(h, "Roughness", rough)
    setin(h, "Radial Roughness", 0.45)
    setin(h, "Coat", coat)
    setin(h, "IOR", 1.55)
    setin(h, "Random Color", 0.08)
    setin(h, "Random Roughness", 0.15)
    setin(h, "Tint", tint)
    nt.links.new(h.outputs["BSDF"], out.inputs["Surface"])
    return m


def eye_material(name):
    """Brown iris with radial fibres, limbal ring, collarette and pupil; the sclera is slightly warm with a faint blood-vessel tint.
    The globe's gaze axis is object -Y."""
    m, nt, out = fresh_material(name)
    bsdf = N(nt, "ShaderNodeBsdfPrincipled")
    tc = N(nt, "ShaderNodeTexCoord")
    nrm = N(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    dot = N(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    dot.inputs[1].default_value = (0, -1, 0)
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    sep = N(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(nrm.outputs[0], sep.inputs[0])
    ang = N(nt, "ShaderNodeMath", operation="ARCTAN2")
    nt.links.new(sep.outputs["X"], ang.inputs[0])
    nt.links.new(sep.outputs["Z"], ang.inputs[1])
    fib = N(nt, "ShaderNodeTexNoise", noise_dimensions="2D")
    fib.inputs["Scale"].default_value = 22
    fib.inputs["Detail"].default_value = 3
    comb = N(nt, "ShaderNodeCombineXYZ")
    nt.links.new(ang.outputs[0], comb.inputs["X"])
    nt.links.new(dot.outputs["Value"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], fib.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.62, 0.55, 0.50, 1)            # sclera
    for pos, col in ((0.862, (0.010, 0.006, 0.004, 1)),                 # limbal ring
                     (0.876, (0.030, 0.015, 0.008, 1)),                 # iris, dark brown
                     (0.950, (0.065, 0.032, 0.014, 1)),                 # collarette
                     (0.978, (0.002, 0.002, 0.002, 1))):                # pupil
        e = ramp.color_ramp.elements.new(pos)
        e.color = col
    nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    mixc = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mixc.inputs["Factor"].default_value = 0.65
    nt.links.new(ramp.outputs["Color"], mixc.inputs["A"])
    fibc = N(nt, "ShaderNodeMapRange")
    fibc.inputs["To Min"].default_value = 0.6
    fibc.inputs["To Max"].default_value = 1.3
    nt.links.new(fib.outputs["Fac"], fibc.inputs["Value"])
    fcol = N(nt, "ShaderNodeCombineXYZ")
    for ch in ("X", "Y", "Z"):
        nt.links.new(fibc.outputs["Result"], fcol.inputs[ch])
    nt.links.new(fcol.outputs[0], mixc.inputs["B"])
    nt.links.new(mixc.outputs["Result"], bsdf.inputs["Base Color"])
    setin(bsdf, "Roughness", 0.16)
    setin(bsdf, "Subsurface Weight", 0.1)
    setin(bsdf, "Specular IOR Level", 0.6)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def skin_material(name, tex_image, m_per_unit, sss=0.55, tint=None, flat_color=None):
    """Photo albedo with subsurface scattering, region-varying roughness, pore (Voronoi) and fine-grain bump, a faint coat.
    Procedural scales are given per metre and divided by m_per_unit so they are physical regardless of the mesh unit."""
    m, nt, out = fresh_material(name)
    b = N(nt, "ShaderNodeBsdfPrincipled")
    if flat_color is not None:                       # body skin: one measured colour with mottling instead of a photo albedo
        b.inputs["Base Color"].default_value = flat_color
    else:
        tex_image.colorspace_settings.name = "sRGB"
        tx = N(nt, "ShaderNodeTexImage", image=tex_image, interpolation="Cubic")
        if tint is None:
            nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
        else:
            mx = N(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
            mx.inputs["Factor"].default_value = 1.0
            mx.inputs["B"].default_value = tint
            nt.links.new(tx.outputs["Color"], mx.inputs["A"])
            nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    tc = N(nt, "ShaderNodeTexCoord")
    # scales are "features per metre"; object coordinates are in mesh units, so feature scale per unit = per_metre * m_per_unit
    rough_n = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    rough_n.inputs["Scale"].default_value = 55 * m_per_unit
    rough_n.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], rough_n.inputs["Vector"])
    rmap = N(nt, "ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.38
    rmap.inputs["To Max"].default_value = 0.64
    nt.links.new(rough_n.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    vor = N(nt, "ShaderNodeTexVoronoi", voronoi_dimensions="3D", feature="F1")
    vor.inputs["Scale"].default_value = 1750 * m_per_unit
    warp = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    warp.inputs["Scale"].default_value = 160 * m_per_unit
    warp.inputs["Detail"].default_value = 2
    wadd = N(nt, "ShaderNodeVectorMath", operation="ADD")
    wmul = N(nt, "ShaderNodeVectorMath", operation="SCALE")
    wmul.inputs["Scale"].default_value = 0.0016 / m_per_unit
    nt.links.new(tc.outputs["Object"], warp.inputs["Vector"])
    nt.links.new(warp.outputs["Color"], wmul.inputs[0])
    nt.links.new(tc.outputs["Object"], wadd.inputs[0])
    nt.links.new(wmul.outputs[0], wadd.inputs[1])
    nt.links.new(wadd.outputs[0], vor.inputs["Vector"])
    pore = N(nt, "ShaderNodeMapRange")
    pore.inputs["From Min"].default_value = 0.0
    pore.inputs["From Max"].default_value = 0.35
    nt.links.new(vor.outputs["Distance"], pore.inputs["Value"])
    grain = N(nt, "ShaderNodeTexNoise", noise_dimensions="3D")
    grain.inputs["Scale"].default_value = 3200 * m_per_unit
    grain.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
    mulp = N(nt, "ShaderNodeMath", operation="MULTIPLY")
    mulp.inputs[1].default_value = 0.40
    mulg = N(nt, "ShaderNodeMath", operation="MULTIPLY")
    mulg.inputs[1].default_value = 0.35
    add = N(nt, "ShaderNodeMath", operation="ADD")
    nt.links.new(pore.outputs["Result"], mulp.inputs[0])
    nt.links.new(grain.outputs["Fac"], mulg.inputs[0])
    nt.links.new(mulp.outputs[0], add.inputs[0])
    nt.links.new(mulg.outputs[0], add.inputs[1])
    bump = N(nt, "ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.0003 / m_per_unit
    nt.links.new(add.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    setin(b, "Subsurface Weight", sss)
    setin(b, "Subsurface Radius", (1.0, 0.38, 0.24))
    setin(b, "Subsurface Scale", 0.0037 / m_per_unit)
    setin(b, "Specular IOR Level", 0.5)
    setin(b, "Coat Weight", 0.04)
    setin(b, "Coat Roughness", 0.3)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


def setup_cycles(samples=128):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.denoiser = samples, True, "OPENIMAGEDENOISE"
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
    sc.render.film_transparent = False
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGB"
    sc.view_settings.view_transform, sc.view_settings.exposure = "Standard", -0.3


def studio(cam, centre, backdrop=(0.5, 0.5, 0.52)):
    """Same three-sun studio as the earlier comparison renders, placed relative to the camera."""
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    world = bpy.data.worlds.new("studio")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*backdrop, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5

    def sun(name, strength, angle):
        d = bpy.data.lights.new(name, "SUN")
        d.energy = strength
        d.angle = math.radians(angle)
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        return o

    key, fill, rim = sun("key", 1.9, 10), sun("fill", 0.8, 14), sun("rim", 1.3, 6)
    mw = cam.matrix_world
    fwd, right, upv = (mw.to_3x3() @ Vector(v) for v in ((0, 0, -1), (1, 0, 0), (0, 1, 0)))
    cpos = mw.translation
    key.location, fill.location, rim.location = cpos - right * 0.35 * 1.0 + upv * 0.30, cpos + right * 0.40, centre + fwd * 0.5 + upv * 0.35
    for lt in (key, fill, rim):
        lt.rotation_euler = (centre - lt.location).to_track_quat("-Z", "Y").to_euler()


def render_crop(path, W, H, box_px, scale=2.0):
    """Render only box_px=(x0,y0,x1,y1) of the WxH photo frame (y from the top), at `scale` times the photo resolution."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(W * scale), int(H * scale), 100
    x0, y0, x1, y1 = box_px
    sc.render.use_border = True
    sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = x0 / W, x1 / W
    sc.render.border_min_y, sc.render.border_max_y = 1 - y1 / H, 1 - y0 / H
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.render.use_border = False
