"""Draw the solved FaceBuilder head and its pins over each reference photo (reads state.npz written by fb_lib.dump()).

usage: python -P fb_overlay.py [--state PATH] [--tag NAME] [--views 0,1,2] [--full]
Writes <output>/overlays/<tag>_v<cam>.jpg: face crop (2x the photo pixels where it fits), front-facing mesh edges in cyan,
pins as red dots with their index (pin dots use the image position the solver was given, edges use the solved model).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(r"D:\shyammohan-dev\assets\character\facebuilder\output")


def front_facing(cam_space, tri):
    p0, p1, p2 = (cam_space[tri[:, i]] for i in range(3))
    normal = np.cross(p1 - p0, p2 - p0)
    centroid = (p0 + p1 + p2) / 3.0
    return np.einsum("ij,ij->i", normal, centroid) < 0  # camera at the origin looking down -z


def draw_view(state, meta, cam, tag, full):
    view = meta["views"][cam]
    if "px%d" % cam not in state:
        return None
    w, h = view["w"], view["h"]
    px = state["px%d" % cam].copy()
    px[:, 1] = h - px[:, 1]                      # y up (solver) -> y down (image rows)
    tri = state["tri"]
    ok = front_facing(state["cam%d" % cam], tri)
    photo = Image.open(view["image"]).convert("RGBA")
    layer = Image.new("RGBA", photo.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    edges = set()
    for a, b, c in tri[ok]:
        for u, v in ((a, b), (b, c), (c, a)):
            edges.add((u, v) if u < v else (v, u))
    for u, v in edges:
        draw.line([tuple(px[u]), tuple(px[v])], fill=(0, 235, 255, 120), width=1)
    pins = state["pins%d" % cam].copy()
    pins[:, 1] = h - pins[:, 1]
    for i, (x, y) in enumerate(pins):
        draw.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 40, 40, 255), width=2)
        draw.text((x + 6, y - 6), str(i), fill=(255, 255, 0, 255))
    img = Image.alpha_composite(photo, layer).convert("RGB")
    if not full:
        vis = px[np.unique(tri[ok])]
        x0, y0 = vis.min(0) - 60
        x1, y1 = vis.max(0) + 60
        box = (int(max(0, x0)), int(max(0, y0)), int(min(w, x1)), int(min(h, y1)))
        img = img.crop(box)
    scale = 1400 / max(img.size)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    out = OUT / "overlays" / ("%s_v%d.jpg" % (tag, cam))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=92)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(OUT / "state.npz"))
    ap.add_argument("--tag", default="ov")
    ap.add_argument("--views", default="")
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    state = np.load(args.state)
    meta = json.load(open(args.state + ".json", encoding="utf-8"))
    cams = [int(c) for c in args.views.split(",")] if args.views else range(len(meta["views"]))
    for cam in cams:
        path = draw_view(state, meta, cam, args.tag, args.full)
        v = meta["views"][cam]
        print(cam, path, "pins", v["pins"], "focal", round(v.get("focal_mm", 0), 2), "res med/max", round(v.get("residual_median_px", 0), 2), round(v.get("residual_max_px", 0), 2))


if __name__ == "__main__":
    main()
