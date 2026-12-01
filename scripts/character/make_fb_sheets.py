"""Photo | FaceBuilder render | 50% blend sheets for every staged photo, from the identical photo camera (nothing retouched).

usage: python -P make_fb_sheets.py RENDER_DIR OUT_DIR [PREFIX]
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

PHOTOS = Path(r"D:\shyammohan-dev\assets\character\facebuilder\photos")
GREY = (205, 205, 208)
render_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
prefix = sys.argv[3] if len(sys.argv) > 3 else "fb"
out_dir.mkdir(parents=True, exist_ok=True)
H = 900
for photo in sorted(PHOTOS.glob("T[12]_*.jpg")):
    pid = re.search(r"(\d{6})\.jpg$", photo.name).group(1)
    render = render_dir / ("%s_%s.png" % (prefix, pid))
    if not render.exists():
        continue
    base = Image.open(photo).convert("RGB")
    rend = Image.open(render).convert("RGBA").resize(base.size, Image.LANCZOS)
    flat = Image.new("RGB", base.size, GREY)
    flat.paste(rend.convert("RGB"), mask=rend.getchannel("A"))
    blend = Image.composite(Image.blend(base, rend.convert("RGB"), 0.5), base, rend.getchannel("A"))
    tiles = [im.resize((int(im.width * H / im.height), H), Image.LANCZOS) for im in (base, flat, blend)]
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 8, H + 28), (20, 20, 20))
    x = 0
    for label, t in zip(("PHOTO", "FACEBUILDER RENDER (same camera)", "50% BLEND"), tiles):
        sheet.paste(t, (x, 28))
        ImageDraw.Draw(sheet).text((x + 8, 8), label + "   " + photo.stem, fill=(235, 235, 235))
        x += t.width + 4
    path = out_dir / ("sheet_%s.jpg" % photo.stem)
    sheet.save(path, quality=90)
    print(path)
