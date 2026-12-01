"""Bright neutral three-point studio for the v2 character (headless Blender). exec() after hl_common.py (needs bpy, math, np, Vector).

studio_v2(cam, centre): light-grey seamless world + floor, large soft key (camera-left, above), softer fill (camera-right), two rim/back lights and a top bounce,
all placed relative to the camera so every view (full body, three-quarter, side, back, face, clothing) is lit the same way.
"""


def _area(name, energy, size, loc, target, colour=(1.0, 1.0, 1.0)):
    sc = bpy.context.scene
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size, size * 0.8
    d.energy = energy
    d.color = colour
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    return o


def studio_v2(cam, centre, floor_z=0.0, ambient=0.6, key_scale=1.0):
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" or o.name.startswith("studio_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    world = bpy.data.worlds.new("studio_v2")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.80, 0.81, 0.83, 1)
    bg.inputs["Strength"].default_value = ambient
    # seamless sweep: floor, quarter-circle cove, wall (the character is turned, the camera and lights stay)
    import bmesh
    prof = [(-9.0, 0.0), (2.0, 0.0)] + [(2.0 + 1.6 * math.sin(a), 1.6 - 1.6 * math.cos(a)) for a in np.linspace(0.12, math.pi / 2, 10)] + [(3.6, 7.0)]
    bm = bmesh.new()
    cols = [[bm.verts.new((x, y, z + floor_z)) for (y, z) in prof] for x in (-14.0, 0.0, 14.0)]
    for i in range(2):
        for j in range(len(prof) - 1):
            bm.faces.new((cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sw = bpy.data.meshes.new("studio_sweep")
    bm.to_mesh(sw)
    bm.free()
    for p in sw.polygons:
        p.use_smooth = True
    fl = bpy.data.objects.new("studio_sweep", sw)
    sc.collection.objects.link(fl)
    fm = bpy.data.materials.new("studio_sweep")
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (0.74, 0.75, 0.77, 1)
    fb.inputs["Roughness"].default_value = 0.9
    sw.materials.append(fm)
    centre = Vector(centre)
    cpos = cam.matrix_world.translation
    to = centre - cpos
    d = to.length
    fwd = to.normalized()
    right = fwd.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(fwd)
    k = key_scale * d * d
    _area("studio_key", 55 * k, 0.9 * d, centre - fwd * d * 0.9 - right * d * 0.75 + up * d * 0.65, centre)
    _area("studio_fill", 22 * k, 1.1 * d, centre - fwd * d * 0.9 + right * d * 0.85 + up * d * 0.15, centre, (0.96, 0.98, 1.0))
    _area("studio_rim_l", 40 * k, 0.6 * d, centre + fwd * d * 0.9 - right * d * 0.8 + up * d * 0.55, centre)
    _area("studio_rim_r", 40 * k, 0.6 * d, centre + fwd * d * 0.9 + right * d * 0.8 + up * d * 0.55, centre)
    _area("studio_top", 18 * k, 1.2 * d, centre + up * d * 1.1, centre)
