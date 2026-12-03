import os
from PIL import Image, ImageDraw, ImageFont

grab_dir = os.path.abspath('docs/visual-qa/grab3d_inspect')
meshy_dir = os.path.abspath('docs/visual-qa/meshy_inspect')
out_sheet = os.path.abspath('docs/visual-qa/character_comparison_sheet.png')

views = ['front', 'three_q', 'side', 'rear']
view_titles = ['Front View (0°)', 'Three-Quarter (45°)', 'Profile View (90°)', 'Rear View (180°)']

panel_w = 450
panel_h = 600
cols = 4
rows = 2
header_h = 75
label_h = 45
margin = 20

total_w = margin * (cols + 1) + panel_w * cols
total_h = header_h + margin * 3 + (panel_h + label_h) * rows

img = Image.new('RGB', (total_w, total_h), color=(24, 25, 28))
draw = ImageDraw.Draw(img)

try:
    font_title = ImageFont.truetype('arial.ttf', 24)
    font_sub = ImageFont.truetype('arial.ttf', 15)
    font_bold = ImageFont.truetype('arialbd.ttf', 18)
    font_label = ImageFont.truetype('arial.ttf', 16)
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
draw.text((margin, row1_y), "ROW 1: EXISTING MESHY AI CHARACTER (Single-mesh scan, hand-in-pocket geometry defect)", fill=(255, 110, 110), font=font_bold)
row1_img_y = row1_y + 26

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
draw.text((margin, row2_y), "ROW 2: NEW CANDIDATE — GRAB3D BUSINESSMAN (Rigged, hands 100% free, tailored suit & shoes)", fill=(110, 230, 150), font=font_bold)
row2_img_y = row2_y + 26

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

