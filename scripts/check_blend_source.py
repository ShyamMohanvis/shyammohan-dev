import bpy
import mathutils

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/shyam_human_v02b_hair_glasses.blend")
print("Objects in shyam_human_v02b_hair_glasses.blend:")
for obj in bpy.data.objects:
    print(f"  {obj.name} (type: {obj.type}, parent: {obj.parent.name if obj.parent else None}, matrix: {obj.matrix_world.translation})")
