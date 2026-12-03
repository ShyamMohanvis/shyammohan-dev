import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

for b_name in ['LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']:
    b = arm.data.bones[b_name]
    print(f"Data bone {b.name}: head={tuple(round(c, 3) for c in b.head_local)}, tail={tuple(round(c, 3) for c in b.tail_local)}")

