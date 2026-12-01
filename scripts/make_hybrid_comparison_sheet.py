import os
import shutil
from PIL import Image, ImageDraw, ImageFont

print("=== BUILDING 3-WAY STUDIO COMPARISON SHEET ===")

audit_dir = "docs/visual-qa/hybrid_audit"
fb_dir = "docs/visual-qa/facebuilder_audit"
out_sheet = "docs/visual-qa/hybrid_comparison_sheet.png"

# We have 7 rows:
# Row 0: Full-Body Front
# Row 1: Three-Quarter Upper Body
# Row 2: Frontal Upper Body
# Row 3: Close-Up Facial Detail
# Row 4: Left Profile
# Row 5: Rear / Neck & Collar Seam
# Row 6: Dynamic Walk Pose (Frame 12)
# Row 7: Penthouse Finale Pose (Frame 30)

rows_config = [
    {
        "title": "1. FULL-BODY PRESENTATION",
        "desc": "Scale, proportions, suit integration, natural hand position outside pockets",
        "grab3d": os.path.join(audit_dir, "grab3d_full_body.png"),
        "shyam_fb": os.path.join(fb_dir, "cand_shyam_next_glb_front.png"),
        "hybrid": os.path.join(audit_dir, "hybrid_full_body.png"),
    },
    {
        "title": "2. THREE-QUARTER VIEW",
        "desc": "Head angle, glasses fit, curly hairstyle silhouette, jawline",
        "grab3d": os.path.join(audit_dir, "grab3d_three_quarter.png"),
        "shyam_fb": os.path.join(fb_dir, "cand_shyam_next_glb_three_quarter.png"),
        "hybrid": os.path.join(audit_dir, "hybrid_three_quarter.png"),
    },
    {
        "title": "3. FRONTAL PORTRAIT",
        "desc": "Facial likeness, skin tone, eye alignment, natural collar entry",
        "grab3d": os.path.join(audit_dir, "grab3d_front.png"),
        "shyam_fb": os.path.join(fb_dir, "cand_shyam_next_glb_front.png"),
        "hybrid": os.path.join(audit_dir, "hybrid_front.png"),
    },
    {
        "title": "4. CLOSE-UP FACIAL DETAIL",
        "desc": "High-res skin shader, eyes & corneas, glasses frame geometry, beard texture",
        "grab3d": os.path.join(audit_dir, "grab3d_close_face.png"),
        "shyam_fb": os.path.join(fb_dir, "cand_shyam_next_glb_front.png"),
        "hybrid": os.path.join(audit_dir, "hybrid_close_face.png"),
    },
    {
        "title": "5. LEFT PROFILE",
        "desc": "Nose bridge, ear placement, temple arms of glasses, cranial depth",
        "grab3d": os.path.join(audit_dir, "grab3d_left_profile.png"),
        "shyam_fb": os.path.join(fb_dir, "cand_shyam_next_glb_profile.png"),
        "hybrid": os.path.join(audit_dir, "hybrid_left_profile.png"),
    },
    {
        "title": "6. REAR VIEW (COLLAR & NECK SEAM)",
        "desc": "Neck base completely concealed inside shirt collar, hair back volume",
        "grab3d": os.path.join(audit_dir, "grab3d_rear.png"),
        "shyam_fb": os.path.join(audit_dir, "hybrid_rear.png"), # reference
        "hybrid": os.path.join(audit_dir, "hybrid_rear.png"),
    },
    {
        "title": "7. DYNAMIC WALK POSE (FRAME 12)",
        "desc": "Opposite arm/leg swing, natural neck twist & deformation, head stability",
        "grab3d": os.path.join(audit_dir, "grab3d_pose_walk_3q.png"),
        "shyam_fb": os.path.join(audit_dir, "hybrid_pose_walk_side.png"), # walk side view
        "hybrid": os.path.join(audit_dir, "hybrid_pose_walk_3q.png"),
    },
    {
        "title": "8. PENTHOUSE FINALE POSE (FRAME 30)",
        "desc": "Confident professional finish, hands relaxed, grounded stance",
        "grab3d": os.path.join(audit_dir, "grab3d_pose_penthouse.png"),
        "shyam_fb": os.path.join(audit_dir, "hybrid_pose_idle.png"), # idle comparison
        "hybrid": os.path.join(audit_dir, "hybrid_pose_penthouse.png"),
    },
]

col_w = 460
cell_h = 460
margin_x = 40
margin_top = 130
row_gap = 60
col_gap = 25

total_w = margin_x * 2 + col_w * 3 + col_gap * 2
total_h = margin_top + len(rows_config) * (cell_h + row_gap) + 40

sheet = Image.new("RGB", (total_w, total_h), (18, 20, 24))
draw = ImageDraw.Draw(sheet)

# Try loading font or use default
try:
    font_large = ImageFont.truetype("arial.ttf", 26)
    font_col = ImageFont.truetype("arialbd.ttf", 20)
    font_row = ImageFont.truetype("arialbd.ttf", 17)
    font_desc = ImageFont.truetype("arial.ttf", 13)
    font_status = ImageFont.truetype("arialbd.ttf", 14)
except Exception:
    font_large = ImageFont.load_default()
    font_col = ImageFont.load_default()
    font_row = ImageFont.load_default()
    font_desc = ImageFont.load_default()
    font_status = ImageFont.load_default()

# Header banner
draw.rectangle([(0, 0), (total_w, 100)], fill=(28, 32, 40))
draw.text((margin_x, 20), "SHYAM HYBRID CHARACTER INTEGRATION AUDIT", fill=(255, 255, 255), font=font_large)
draw.text((margin_x, 58), "Phase 2 Non-Destructive Grafting: Grab3D Businessman Rig + Custom FaceBuilder Shyam Head", fill=(160, 180, 210), font=font_desc)

# Column headers
col_names = [
    ("ORIGINAL GRAB3D", "(Default Mannequin Head & Suit)"),
    ("SHYAM FACEBUILDER HEAD", "(Source Head Candidate)"),
    ("INTEGRATED HYBRID", "(Grafted Head + Rigged Body)"),
]

for col_idx, (cname, csub) in enumerate(col_names):
    cx = margin_x + col_idx * (col_w + col_gap)
    # Header box
    col_color = (40, 48, 60) if col_idx < 2 else (30, 70, 50)
    border_color = (70, 85, 110) if col_idx < 2 else (60, 160, 100)
    draw.rectangle([(cx, 105), (cx + col_w, 150)], fill=col_color, outline=border_color, width=2)
    draw.text((cx + 15, 112), cname, fill=(255, 255, 255), font=font_col)
    draw.text((cx + 15, 133), csub, fill=(180, 200, 220), font=font_desc)

# Render rows
y_cursor = 165
for row_idx, rcfg in enumerate(rows_config):
    # Row header
    draw.text((margin_x, y_cursor), rcfg["title"], fill=(240, 200, 120), font=font_row)
    draw.text((margin_x + 360, y_cursor + 2), f"— {rcfg['desc']}", fill=(150, 165, 180), font=font_desc)
    
    img_y = y_cursor + 24
    
    # Col 1: Grab3D
    # Col 2: Shyam FB
    # Col 3: Hybrid
    col_files = [rcfg["grab3d"], rcfg["shyam_fb"], rcfg["hybrid"]]
    
    for c_idx, fpath in enumerate(col_files):
        cx = margin_x + c_idx * (col_w + col_gap)
        # Background box
        draw.rectangle([(cx, img_y), (cx + col_w, img_y + cell_h)], fill=(12, 14, 17), outline=(45, 50, 60), width=1)
        
        if os.path.exists(fpath):
            try:
                img = Image.open(fpath).convert("RGBA")
                # Fit aspect ratio
                img.thumbnail((col_w - 4, cell_h - 4), Image.Resampling.LANCZOS)
                # paste center
                px = cx + (col_w - img.width) // 2
                py = img_y + (cell_h - img.height) // 2
                sheet.paste(img, (px, py), img)
            except Exception as e:
                draw.text((cx + 20, img_y + 100), f"Error: {e}", fill=(255, 100, 100), font=font_desc)
        else:
            draw.text((cx + 20, img_y + 100), f"File not found:\n{os.path.basename(fpath)}", fill=(200, 100, 100), font=font_desc)
            
        # Add badge on Hybrid column
        if c_idx == 2:
            draw.rectangle([(cx + col_w - 90, img_y + 8), (cx + col_w - 8, img_y + 30)], fill=(20, 100, 50))
            draw.text((cx + col_w - 82, img_y + 12), "HYBRID", fill=(255, 255, 255), font=font_status)
            
    y_cursor += cell_h + row_gap

sheet.save(out_sheet, "PNG", quality=95)
print(f"Comparison sheet saved: {out_sheet} ({os.path.getsize(out_sheet)} bytes)")

# Copy to artifacts directory
artifact_dir = r"C:\Users\SHYAM MOHAN\.gemini\antigravity\brain\1105c5ee-242c-4483-be60-342f49956fc1"
artifact_sheet = os.path.join(artifact_dir, "hybrid_comparison_sheet.png")
shutil.copy2(out_sheet, artifact_sheet)
print(f"Copied to artifact directory: {artifact_sheet}")

# Copy key individual renders to artifact dir as well
for fname in ["hybrid_close_face.png", "hybrid_three_quarter.png", "hybrid_front.png", "hybrid_full_body.png", "hybrid_pose_walk_3q.png", "hybrid_pose_penthouse.png", "hybrid_rear.png"]:
    src = os.path.join(audit_dir, fname)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(artifact_dir, fname))
print("Individual audit images copied to artifact directory.")
