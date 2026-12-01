import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Left cuff:
c_l = Vector((0.254, 0.036, 0.008))
axis_l = Vector((0.254 - 0.28, 0.036 - 0.125, 0.008 - 0.235)).normalized()
# Select faces strictly in the cuff sleeve cylinder:
faces_l = [f for f in bm.faces if (f.calc_center_median() - c_l).length < 0.05]

# Bisect plane: cut perpendicular to forearm, clear the bottom (towards pocket)
res = bmesh.ops.bisect_plane(
    bm,
    geom=faces_l,
    plane_co=c_l,
    plane_no=axis_l, # points down towards pocket
    clear_outer=True,
    clear_inner=False
)

# Cap the open cuff rim:
cut_edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
print("Cut edges created on left cuff:", len(cut_edges))

bm.to_mesh(me)
bm.free()
me.update()

# Render closeup of left cuff
sc = bpy.context.scene
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())
cam = bpy.data.objects.new('CuffCam', bpy.data.cameras.new('CuffCam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 85
target = c_l
cam.location = target + Vector((0.0, -0.6, 0.1))
cam.rotation_euler = (math.radians(80), 0, 0)
studio_v2(cam, target, floor_z=-0.952, key_scale=0.3)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 800
sc.render.resolution_y = 800
out = os.path.abspath('docs/visual-qa/test_bisect_left_cuff.png')
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("Rendered bisected cuff to", out)
