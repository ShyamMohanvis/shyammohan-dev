import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")

char1 = bpy.data.objects.get("char1")
print(f"char1 material slots: {len(char1.material_slots)}")
for slot in char1.material_slots:
    print(f"Material: {slot.name}")
    if slot.material and slot.material.use_nodes:
        for node in slot.material.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                print(f"  Texture: {node.image.name}, size: {node.image.size[0]}x{node.image.size[1]}")

# Check UV map name
print(f"UV layers: {[l.name for l in char1.data.uv_layers]}")
