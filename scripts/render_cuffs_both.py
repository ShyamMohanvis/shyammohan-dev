import bpy, math, os, numpy as np
from mathutils import Vector

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
sc = bpy.context.scene

exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())

cam = bpy.data.objects.new('CuffCam', bpy.data.cameras.new('CuffCam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 45

# Target waist/cuffs region: (0.0, 0.0, 0.05)
target = Vector((0.0, 0.0, 0.05))
cam.location = target + Vector((0.0, -1.2, 0.05))
cam.rotation_euler = (math.radians(90), 0, 0)
studio_v2(cam, target, floor_z=-0.952, key_scale=0.5)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 800
sc.render.resolution_y = 800
out = r'D:\shyammohan-dev\docs\visual-qa\cuffs_both_front.png'
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('Rendered both cuffs to', out)

