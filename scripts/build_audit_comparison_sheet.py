import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ARTIFACT_DIR = r"C:\Users\SHYAM MOHAN\.gemini\antigravity\brain\1105c5ee-242c-4483-be60-342f49956fc1"
AUDIT_DIR = "docs/visual-qa/facebuilder_audit"

# Copy all rendered images to artifact directory
for f in os.listdir(AUDIT_DIR):
    if f.endswith(".png"):
        shutil.copy2(os.path.join(AUDIT_DIR, f), os.path.join(ARTIFACT_DIR, f))
print("Copied preview images to artifact directory.")

# Build comparison contact sheet
# Rows:
# 0. Real Photos of Shyam (Front, 3/4, Glasses front)
# 1. Grab3D Businessman (Target Body & Rig)
# 2. Raw FaceBuilder Head (FBHead OBJ)
# 3. FaceBuilder + Eyes + Glasses (shyam_human_v02b)
# 4. Shyam Character Next (shyam_character_next.glb)

candidates = [
    {
        "title": "A. Real Photo References (Shyam Mohan)",
        "front": "assets/character/facebuilder/photos/T1_01_front_153113.jpg",
        "three_q": "assets/character/facebuilder/photos/T1_02_left34_153200.jpg",
        "profile": "assets/character/references/original_photos/20251230_170035.jpg",
        "is_photo": True
    },
    {
        "title": "B. Current Grab3D Businessman (Target Body/Rig)",
        "front": f"{AUDIT_DIR}/cand_grab3d_businessman_front.png",
        "three_q": f"{AUDIT_DIR}/cand_grab3d_businessman_three_quarter.png",
        "profile": f"{AUDIT_DIR}/cand_grab3d_businessman_profile.png",
        "is_photo": False
    },
    {
        "title": "C. Raw FaceBuilder Head Mesh (KeenTools OBJ)",
        "front": f"{AUDIT_DIR}/cand_fb_raw_front.png",
        "three_q": f"{AUDIT_DIR}/cand_fb_raw_three_quarter.png",
        "profile": f"{AUDIT_DIR}/cand_fb_raw_profile.png",
        "is_photo": False
    },
    {
        "title": "D. FaceBuilder + Custom Eyes + Glasses (v02b Blend)",
        "front": f"{AUDIT_DIR}/cand_fb_hair_glasses_front.png",
        "three_q": f"{AUDIT_DIR}/cand_fb_hair_glasses_three_quarter.png",
        "profile": f"{AUDIT_DIR}/cand_fb_hair_glasses_profile.png",
        "is_photo": False
    },
    {
        "title": "E. Assembled Shyam Character (Next GLB)",
        "front": f"{AUDIT_DIR}/cand_shyam_next_glb_front.png",
        "three_q": f"{AUDIT_DIR}/cand_shyam_next_glb_three_quarter.png",
        "profile": f"{AUDIT_DIR}/cand_shyam_next_glb_profile.png",
        "is_photo": False
    }
]

cell_w = 420
cell_h = 560
header_h = 40
row_h = cell_h + header_h
sheet_w = cell_w * 3 + 40
sheet_h = row_h * len(candidates) + 60

sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 20, 24))
draw = ImageDraw.Draw(sheet)

# Try font
try:
    font_title = ImageFont.truetype("arial.ttf", 22)
    font_sub = ImageFont.truetype("arial.ttf", 16)
except:
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()

for row_idx, cand in enumerate(candidates):
    y_base = 20 + row_idx * row_h
    
    # Title bar
    draw.rectangle([20, y_base, sheet_w - 20, y_base + header_h - 6], fill=(28, 32, 40))
    draw.text((32, y_base + 8), cand["title"], fill=(240, 210, 140) if row_idx == 0 else (220, 225, 235), font=font_title)
    
    views = [("Front", cand["front"]), ("Three-Quarter", cand["three_q"]), ("Profile / Glasses", cand["profile"])]
    for col_idx, (v_name, path) in enumerate(views):
        x_base = 20 + col_idx * cell_w
        y_img = y_base + header_h
        
        if os.path.exists(path):
            img = Image.open(path)
            # If photo, crop to head area
            if cand.get("is_photo"):
                w, h = img.size
                # Center-crop upper 60%
                crop_box = (int(w * 0.15), int(h * 0.05), int(w * 0.85), int(h * 0.75))
                img = img.crop(crop_box)
            
            img = img.resize((cell_w - 10, cell_h - 10), Image.Resampling.LANCZOS)
            sheet.paste(img, (x_base + 5, y_img + 5))
            
            # Label
            draw.text((x_base + 15, y_img + 12), v_name, fill=(255, 255, 255), font=font_sub)
        else:
            draw.rectangle([x_base + 5, y_img + 5, x_base + cell_w - 5, y_img + cell_h - 5], fill=(35, 38, 45))
            draw.text((x_base + 30, y_img + 50), f"File not found:\n{os.path.basename(path)}", fill=(255, 120, 120), font=font_sub)

out_sheet_path = os.path.join(AUDIT_DIR, "facebuilder_candidates_comparison.png")
sheet.save(out_sheet_path, "PNG")
shutil.copy2(out_sheet_path, os.path.join(ARTIFACT_DIR, "facebuilder_candidates_comparison.png"))

print(f"Comparison sheet successfully built and saved to:\n- {out_sheet_path}\n- {os.path.join(ARTIFACT_DIR, 'facebuilder_candidates_comparison.png')}")

