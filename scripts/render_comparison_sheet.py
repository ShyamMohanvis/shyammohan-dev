import bpy
import math
import os
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

# -------------------------------------------------------------
# 1. RENDER MESHY CANDIDATE IN IDENTICAL STUDIO
# -------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('public/models/shyam_final_candidate.glb')
print("Importing Meshy:", glb_path)
bpy.ops.import_scene.gltf(filepath=glb_path)

# Remove helper Icosphere if present
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

# Find root armature / mesh and scale to exact 1.80m height matching businessman
meshy_mesh = next((o for o in bpy.data.objects if o.type == 'MESH'), None)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
root = arm if arm else meshy_mesh

if meshy_mesh:
    V = np.array([(meshy_mesh.matrix_world @ v.co)[:] for v in meshy_mesh.data.vertices])
    cur_height = V[:, 2].max() - V[:, 2].min()
    s = 1.800 / cur_height
    if root:
        root.scale = (s, s, s)
        bpy.context.view_layer.update()

# Studio lighting
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())

cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900
sc.render.resolution_y = 1200

center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

meshy_dir = os.path.abspath('docs/visual-qa/meshy_inspect')
os.makedirs(meshy_dir, exist_ok=True)

dist = 3.2

# Front
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(meshy_dir, 'meshy_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_front")

# Three-Quarter (45 deg)
angle = math.radians(45)
cam_obj.location = Vector((dist * math.sin(angle), -dist * math.cos(angle), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, angle)
sc.render.filepath = os.path.join(meshy_dir, 'meshy_three_q.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_three_q")

# Side (90 deg)
cam_obj.location = Vector((dist, 0.0, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(90))
sc.render.filepath = os.path.join(meshy_dir, 'meshy_side.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_side")

# Rear (180 deg)
cam_obj.location = Vector((0.0, dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.render.filepath = os.path.join(meshy_dir, 'meshy_rear.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_rear")

print("All Meshy renders complete! Building comparison grid...")

# -------------------------------------------------------------
# 2. COMPOSE SIDE-BY-SIDE COMPARISON GRID
# -------------------------------------------------------------
grab_dir = os.path.abspath('docs/visual-qa/grab3d_inspect')
out_sheet = os.path.abspath('docs/visual-qa/character_comparison_sheet.png')

views = ['front', 'three_q', 'side', 'rear']
view_titles = ['Front View (0°)', 'Three-Quarter (45°)', 'Profile View (90°)', 'Rear View (180°)']

panel_w = 450
panel_h = 600
cols = 4
rows = 2
header_h = 70
label_h = 40
margin = 20

total_w = margin * (cols + 1) + panel_w * cols
total_h = header_h + margin * 3 + (panel_h + label_h) * rows

img = Image.new('RGB', (total_w, total_h), color=(24, 25, 28))
draw = ImageDraw.Draw(img)

try:
    font_title = ImageFont.truetype('arial.ttf', 26)
    font_sub = ImageFont.truetype('arial.ttf', 16)
    font_bold = ImageFont.truetype('arialbd.ttf', 20)
    font_label = ImageFont.truetype('arial.ttf', 18)
except Exception:
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()
    font_bold = ImageFont.load_default()
    font_label = ImageFont.load_default()

# Title banner
draw.text((margin, 15), "CHARACTER COMPARISON — VISUAL QUALITY AUDIT", fill=(255, 255, 255), font=font_title)
draw.text((margin, 45), "Side-by-side comparison under identical 3-point studio lighting, camera framing (50mm, 3.2m), and 1.80m height scale.", fill=(180, 185, 195), font=font_sub)

# Row 1: Meshy Character
row1_y = header_h + margin
draw.text((margin, row1_y), "ROW 1: EXISTING MESHY AI CHARACTER (Single-mesh scan, hand-in-pocket geometry defect)", fill=(240, 100, 100), font=font_bold)
row1_img_y = row1_y + 30

for c, v in enumerate(views):
    p_x = margin + c * (panel_w + margin)
    path = os.path.join(meshy_dir, f'meshy_{v}.png')
    if os.path.exists(path):
        src = Image.open(path).resize((panel_w, panel_h), Image.Resampling.LANCZOS)
        img.paste(src, (p_x, row1_img_y))
    draw.rectangle([p_x, row1_img_y, p_x + panel_w, row1_img_y + panel_h], outline=(80, 80, 90), width=2)
    draw.text((p_x + 10, row1_img_y + panel_h + 8), f"{view_titles[c]} — Meshy", fill=(200, 205, 215), font=font_label)

# Row 2: Grab3D Businessman
row2_y = row1_img_y + panel_h + label_h + margin
draw.text((margin, row2_y), "ROW 2: NEW CANDIDATE — GRAB3D BUSINESSMAN (Rigged, hands 100% free, tailored suit & shoes)", fill=(100, 220, 140), font=font_bold)
row2_img_y = row2_y + 30

for c, v in enumerate(views):
    p_x = margin + c * (panel_w + margin)
    path = os.path.join(grab_dir, f'grab3d_{v}.png')
    if os.path.exists(path):
        src = Image.open(path).resize((panel_w, panel_h), Image.Resampling.LANCZOS)
        img.paste(src, (p_x, row2_img_y))
    draw.rectangle([p_x, row2_img_y, p_x + panel_w, row2_img_y + panel_h], outline=(80, 80, 90), width=2)
    draw.text((p_x + 10, row2_img_y + panel_h + 8), f"{view_titles[c]} — Grab3D Rigged", fill=(200, 205, 215), font=font_label)

img.save(out_sheet, quality=95)
print(f"Saved comparison sheet to {out_sheet}")

