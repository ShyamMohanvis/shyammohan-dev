"""Check that a finished FaceBuilder session left everything needed to keep working AFTER the trial.

usage: fb_export_check.py [OUTPUT_DIR]     (default assets/character/facebuilder/output)
Required files (names are what START_HERE tells you to use):
  facebuilder_shyam.blend            the saved Blender project
  facebuilder_shyam_texture.png|jpg  the baked head texture (>= 2048 px)
  facebuilder_shyam_head.obj|fbx     the head mesh exported from Blender (File > Export)
Optional: facebuilder_shyam_arkit.fbx (blendshapes), facebuilder_shyam_screenshots/ (anything)
Writes SHA256.txt and (with --lock) makes the files read-only.
"""
import glob
import hashlib
import os
import sys

from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
out = args[0] if args else "D:/shyammohan-dev/assets/character/facebuilder/output"
problems, rows = [], []


def find(*patterns):
    for p in patterns:
        hits = sorted(glob.glob(os.path.join(out, p)))
        if hits:
            return hits[0]
    return None


blend = find("facebuilder_shyam.blend")
tex = find("facebuilder_shyam_texture.png", "facebuilder_shyam_texture.jpg", "facebuilder_shyam_texture.jpeg")
mesh = find("facebuilder_shyam_head.obj", "facebuilder_shyam_head.fbx")
opt = find("facebuilder_shyam_arkit.fbx")
for label, p in (("project", blend), ("texture", tex), ("mesh export", mesh)):
    if not p:
        problems.append(f"missing {label}")
        continue
    size = os.path.getsize(p)
    rows.append((label, os.path.basename(p), size))
    if size < 100_000:
        problems.append(f"{label} looks too small ({size} bytes)")
if tex:
    w, h = Image.open(tex).size
    rows.append(("texture size", f"{w}x{h}", 0))
    if min(w, h) < 2048:
        problems.append(f"texture is only {w}x{h}; bake at 2048 or more before the trial ends")
if mesh and mesh.endswith(".obj"):
    v = sum(1 for line in open(mesh, errors="ignore") if line.startswith("v "))
    rows.append(("obj vertices", str(v), 0))
    if v < 3000:
        problems.append(f"OBJ has only {v} vertices")
for r in rows:
    print(f"  {r[0]:14s} {r[1]:40s} {r[2] / 1e6:8.2f} MB" if r[2] else f"  {r[0]:14s} {r[1]}")
print("  optional ARKit blendshapes FBX:", os.path.basename(opt) if opt else "not present")
if problems:
    print("INCOMPLETE:", "; ".join(problems))
    sys.exit(1)
files = [p for p in (blend, tex, mesh, opt) if p]
with open(os.path.join(out, "SHA256.txt"), "w") as f:
    for p in files:
        f.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + os.path.basename(p) + "\n")
if "--lock" in sys.argv:
    for p in files:
        os.chmod(p, 0o444)
print("COMPLETE: everything needed to continue after the trial is saved" + (" (files locked read-only)" if "--lock" in sys.argv else ""))
