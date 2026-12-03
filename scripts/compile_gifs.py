import os
from PIL import Image

frames_dir = os.path.abspath('docs/visual-qa/recordings/frames')
out_dir = os.path.abspath('docs/visual-qa/recordings')

targets = [
    ('walk_front', 72, 'walk_continuous_front.gif', 33), # 30fps
    ('walk_side', 72, 'walk_continuous_side.gif', 33),
    ('walk_rear', 72, 'walk_continuous_rear.gif', 33),
    ('idle_arrival', 60, 'idle_arrival_preview.gif', 33),
    ('penthouse_finale', 60, 'penthouse_finale_preview.gif', 33),
]

for tag, count, gif_name, duration in targets:
    frames = []
    for i in range(count):
        p = os.path.join(frames_dir, f"{tag}_{i:03d}.png")
        if os.path.exists(p):
            frames.append(Image.open(p))
    
    if frames:
        gif_path = os.path.join(out_dir, gif_name)
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=duration,
            loop=0,
            optimize=True
        )
        print(f"Generated {gif_name}: {len(frames)} frames, {os.path.getsize(gif_path)} bytes")
        
        # Also generate a contact strip (e.g. 6 keyframes across the animation)
        strip_count = 6
        step = max(1, len(frames) // strip_count)
        strip_frames = [frames[i] for i in range(0, len(frames), step)][:strip_count]
        w, h = strip_frames[0].size
        strip = Image.new('RGB', (w * len(strip_frames), h))
        for idx, sf in enumerate(strip_frames):
            strip.paste(sf, (idx * w, 0))
        strip_path = os.path.join(out_dir, f"{tag}_strip.png")
        strip.save(strip_path, quality=90)
        print(f"Generated contact strip: {strip_path}")
    else:
        print(f"Warning: No frames found for {tag}")

print("All GIF compilation complete!")

