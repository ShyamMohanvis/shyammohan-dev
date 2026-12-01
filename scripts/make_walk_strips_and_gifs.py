import os
from PIL import Image

base = r"D:\shyammohan-dev\docs\visual-qa\walk_audit"
views = ["front", "side", "rear"]

for v in views:
    v_dir = os.path.join(base, v)
    frame_files = sorted([os.path.join(v_dir, f) for f in os.listdir(v_dir) if f.endswith(".png")])
    if not frame_files:
        continue
    images = [Image.open(f) for f in frame_files]
    w, h = images[0].size
    
    # 1. Contact strip (horizontal)
    strip = Image.new("RGB", (w * len(images), h), (255, 255, 255))
    for i, im in enumerate(images):
        strip.paste(im, (i * w, 0))
    strip_path = os.path.join(base, f"walk_strip_{v}.png")
    strip.save(strip_path)
    print(f"Saved strip: {strip_path}")
    
    # 2. Animated GIF (at 10 fps)
    gif_path = os.path.join(base, f"walk_cycle_{v}.gif")
    images[0].save(
        gif_path,
        save_all=True,
        append_images=images[1:],
        duration=100, # 100ms per frame
        loop=0
    )
    print(f"Saved animation GIF: {gif_path}")

