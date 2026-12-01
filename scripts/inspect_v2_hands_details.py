import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath="assets/character/blender_source/v2/v2_rigged.blend")
body = bpy.data.objects["Body"]
watch = bpy.data.objects.get("Watch")

print("v2 Body materials:", [m.name for m in body.data.materials if m])
if watch:
    print("v2 Watch materials:", [m.name for m in watch.data.materials if m])
    Vw = np.array([v.co[:] for v in watch.data.vertices])
    print(f"Watch loc: x {Vw[:,0].mean():.3f}, y {Vw[:,1].mean():.3f}, z {Vw[:,2].mean():.3f}")

# Check hand vertex coordinates relative to wrist bone
arm = bpy.data.objects["Armature"]
for b in arm.data.bones:
    if "wrist" in b.name.lower() or "arm" in b.name.lower():
        print(f"Bone {b.name}: head {b.head[:]}, tail {b.tail[:]}")

