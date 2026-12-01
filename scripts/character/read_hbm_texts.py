import os, bpy
bpy.ops.wm.open_mainfile(filepath=os.environ["HBM_BLEND"], load_ui=False)
for t in bpy.data.texts:
    print("HBMTXT ===== %s =====" % t.name)
    print(t.as_string())
