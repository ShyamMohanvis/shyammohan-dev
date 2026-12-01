"""Read-only inventory of the Blender Studio Human Base Meshes bundle (run with --factory-startup --disable-autoexec).
env: HBM_BLEND. Prints one line per object plus datablock counts, embedded texts/drivers and asset metadata."""
import os
import bpy
bpy.ops.wm.open_mainfile(filepath=os.environ["HBM_BLEND"], load_ui=False)
print("HBM blender", bpy.app.version_string, "file version", bpy.data.version)
print("HBM counts", {k: len(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials", "images", "armatures", "actions", "texts", "node_groups", "collections", "shape_keys")})
print("HBM TEXTS (embedded scripts):", [t.name for t in bpy.data.texts])
print("HBM actions:", [a.name for a in bpy.data.actions][:10])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type == "MESH":
        me = o.data
        v, f = len(me.vertices), len(me.polygons)
        tri = sum(len(p.vertices) - 2 for p in me.polygons)
        quads = sum(1 for p in me.polygons if len(p.vertices) == 4)
        mods = ["%s%s" % (m.type, ("(lvl %d/%d)" % (m.levels, m.total_levels)) if m.type == "MULTIRES" else "") for m in o.modifiers]
        ad = o.asset_data
        print("HBM OBJ %-34s v=%-7d f=%-7d quads=%-7d tris=%-7d dims=%s mods=%s uv=%s vg=%d sk=%d mats=%d parent=%s drivers=%s asset=%s" % (
            o.name, v, f, quads, tri, tuple(round(x, 3) for x in o.dimensions), mods, [u.name for u in me.uv_layers][:3], len(o.vertex_groups),
            len(me.shape_keys.key_blocks) if me.shape_keys else 0, len(me.materials), o.parent.name if o.parent else None,
            bool(me.animation_data and me.animation_data.drivers) or bool(o.animation_data and o.animation_data.drivers),
            (ad.author, ad.description[:60], list(ad.tags.keys())[:4]) if ad else None))
    else:
        print("HBM OBJ %-34s type=%s" % (o.name, o.type))
for c in bpy.data.collections:
    print("HBM COLL %-30s objs=%d asset=%s" % (c.name, len(c.objects), bool(c.asset_data)))
