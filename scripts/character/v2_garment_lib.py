"""Shared helpers for the v2 garments (headless Blender; exec() after importing bpy, bmesh, numpy as np, math, Vector, Matrix, BVHTree).

Garments are fitted to the body as tailored shells, not extruded copies: each garment gets a per-vertex ease (how loose it hangs), the shell is relaxed
with Laplacian smoothing while a push-out step keeps it a minimum clearance away from the skin (it bridges concavities like fabric does), the pattern edges
(hem, neck, cuffs, front opening) are cut with smooth functions and the boundary vertices snapped onto the cut curve, then thickness is added.
"""


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def body_arrays(body):
    me = body.data
    V = np.array([v.co[:] for v in me.vertices])
    N = np.array([v.normal[:] for v in me.vertices])
    F = [list(p.vertices) for p in me.polygons]
    return V, N, F


def face_centres(V, F):
    return np.array([V[f].mean(axis=0) for f in F])


def sub_mesh(V, F, face_mask):
    """Faces selected by the mask, re-indexed. Returns (verts, faces, old_vertex_index)."""
    used = sorted({i for k, f in enumerate(F) if face_mask[k] for i in f})
    remap = {o: n for n, o in enumerate(used)}
    faces = [[remap[i] for i in f] for k, f in enumerate(F) if face_mask[k]]
    return V[used].copy(), faces, np.array(used)


def edge_lists(F, n):
    nb = [set() for _ in range(n)]
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            nb[a].add(b)
            nb[b].add(a)
    src = np.array([i for i in range(n) for _ in nb[i]])
    dst = np.array([j for i in range(n) for j in nb[i]])
    deg = np.maximum(np.bincount(src, minlength=n), 1)
    return src, dst, deg


def laplacian(P, src, dst, deg, lam, weight=None):
    avg = np.zeros_like(P)
    np.add.at(avg, src, P[dst])
    avg /= deg[:, None]
    step = lam * (avg - P)
    if weight is not None:
        step = step * weight[:, None]
    return P + step


def push_out(P, bvh, clearance):
    """Keep every shell vertex at least `clearance` from the skin (clearance may be an array)."""
    cl = np.broadcast_to(np.asarray(clearance, float), (len(P),))
    out = P.copy()
    for i, p in enumerate(P):
        loc, nor, idx, dist = bvh.find_nearest(Vector(p))
        if loc is None:
            continue
        d = p - np.array(loc)
        dn = np.linalg.norm(d)
        # sign: inside the body when the vector points against the surface normal
        inside = np.dot(d, np.array(nor)) < 0
        if inside or dn < cl[i]:
            n = np.array(nor)
            out[i] = np.array(loc) + n * cl[i]
    return out


def fit_shell(V0, N0, F, ease, bvh, clearance, iters=14, lam=0.5, hold=None):
    P = V0 + N0 * ease[:, None]
    src, dst, deg = edge_lists(F, len(P))
    for it in range(iters):
        P = laplacian(P, src, dst, deg, lam, hold)
        P = push_out(P, bvh, clearance)
    return P


def numeric_grad(f, P, h=1e-3):
    g = np.zeros_like(P)
    for a in range(3):
        d = np.zeros(3)
        d[a] = h
        g[:, a] = (f(P + d) - f(P - d)) / (2 * h)
    return g


def cut_by(P, F, f, snap_iters=3):
    """Remove faces whose centre has f > 0 and snap the new boundary vertices onto f = 0. Returns (P, F, kept_vertex_index)."""
    cen = np.array([P[fc].mean(axis=0) for fc in F])
    keep = f(cen) <= 0
    P2, F2, old = sub_mesh(P, F, keep)
    # boundary vertices: used by a kept face and also by a removed face
    removed_v = {i for k, fc in enumerate(F) if not keep[k] for i in fc}
    bmask = np.array([o in removed_v for o in old])
    for _ in range(snap_iters):
        if not bmask.any():
            break
        fv = f(P2[bmask])
        g = numeric_grad(f, P2[bmask])
        gn = np.maximum((g * g).sum(1), 1e-9)
        step = (fv / gn)[:, None] * g
        mag = np.linalg.norm(step, axis=1, keepdims=True)
        step = step * np.minimum(1.0, 0.03 / np.maximum(mag, 1e-12))          # never move a boundary vertex more than 3 cm in one iteration
        P2[bmask] -= step
    return P2, F2, old


def to_object(name, P, F, collection, material=None, smooth=True, uv=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P], [], [list(map(int, f)) for f in F])
    me.update()
    bm_c = bmesh.new()
    bm_c.from_mesh(me)
    bmesh.ops.remove_doubles(bm_c, verts=bm_c.verts[:], dist=0.0005)
    bmesh.ops.dissolve_degenerate(bm_c, edges=bm_c.edges[:], dist=0.0003)
    bm_c.to_mesh(me)
    bm_c.free()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if material is not None:
        me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def solidify(ob, thickness, offset=-1.0, rim=True):
    mod = ob.modifiers.new("solid", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = offset
    mod.use_even_offset = False
    mod.use_rim = rim
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.select_set(False)


def fabric_material(name, srgb, rough=0.62, sheen=0.35, bump=0.12, scale=900.0, normal_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    lin = np.where(np.asarray(srgb) <= 0.04045, np.asarray(srgb) / 12.92, ((np.asarray(srgb) + 0.055) / 1.055) ** 2.4)
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough
    for k, v in (("Sheen Weight", sheen), ("Sheen Roughness", 0.5), ("Specular IOR Level", 0.3)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")                       # twill-like diagonal weave
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = scale * 0.5
    wave.inputs["Distortion"].default_value = 1.5
    wave.inputs["Detail"].default_value = 2.0
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale * 2.2
    noise.inputs["Detail"].default_value = 3.0
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "ADD"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.5
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = bump
    bm.inputs["Distance"].default_value = 0.0006
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[0])
    nt.links.new(noise.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def build_bvh(P, F):
    return BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(map(int, f)) for f in F], epsilon=0.0)


def mesh_bvh(ob):
    ob.data.update()
    bpy.context.view_layer.update()
    return BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


def merge_objects(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = name
    return res


def button(coll, name, centre, normal, radius, height, material, hole_material=None):
    """Four-hole dished button: cylinder, dished top, raised rim and 4 thread holes; z axis of the mesh is along `normal`."""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, cap_tris=False, segments=32, radius1=radius, radius2=radius, depth=height)
    top = max(b.faces, key=lambda f: f.calc_center_median().z)
    r = bmesh.ops.inset_individual(b, faces=[top], thickness=radius * 0.22, depth=0.0)
    for f in r["faces"] if "faces" in r else []:
        for v in f.verts:
            v.co.z -= height * 0.22
    bmesh.ops.bevel(b, geom=[e for e in b.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-9 and e.verts[0].co.z > 0], offset=height * 0.18, segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    ob.location = centre
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(normal))
    coll.objects.link(ob)
    return ob


def drop_long_faces(P, F, max_edge):
    keep = []
    for f in F:
        ok = True
        for a, b in zip(f, f[1:] + f[:1]):
            if np.linalg.norm(P[a] - P[b]) > max_edge:
                ok = False
                break
        keep.append(ok)
    keep = np.array(keep)
    P2, F2, old = sub_mesh(P, F, keep)
    return P2, F2, old, int((~keep).sum())


def smooth_boundary(P, F, iters=6, lam=0.5):
    """Laplacian smoothing along the open boundary only (removes the sawtooth left by cutting whole faces)."""
    cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    nb = {}
    for (a, b), c in cnt.items():
        if c == 1:
            nb.setdefault(a, []).append(b)
            nb.setdefault(b, []).append(a)
    idx = [i for i, v in nb.items() if len(v) == 2]
    P = P.copy()
    for _ in range(iters):
        new = P.copy()
        for i in idx:
            new[i] = P[i] * (1 - lam) + lam * (P[nb[i][0]] + P[nb[i][1]]) / 2
        P = new
    return P
