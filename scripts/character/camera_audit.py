"""Final camera consistency audit of the staged FaceBuilder photographs. Read-only: originals and staged files are never modified.

Parts: A) original vs staged EXIF per photo, B) tags that differ between photos, C) mirror/rotate/crop/resize verification against the
original pixels, D) empirical focal-length check from image content, E) add-on / core version agreement.
usage: camera_audit.py [--json OUT]      env FIT_WORK
"""
import hashlib
import json
import math
import os
import re
import sys
import zipfile

import cv2
import numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, "C:/Users/SHYAMM~1/AppData/Local/Temp/claude/D--shyammohan-dev/fb3fcd55-92f3-474e-ba29-5e8d6e9ca938/scratchpad/pylib")
import exifread  # noqa: E402
import pefile  # noqa: E402

ROOT = "D:/shyammohan-dev/assets/character/"
W = os.environ["FIT_WORK"]
STAGED = ROOT + "facebuilder/photos/"
rows = json.load(open(STAGED + "photo_set.json"))
report = {}


def tags(path):
    with open(path, "rb") as f:
        return exifread.process_file(f, details=False, strict=False)


def val(t, k):
    return str(t[k]) if k in t else "(absent)"


# ---------------------------------------------------------------- A
print("=== A. per-photo metadata (original file -> staged working copy)")
A = []
for r in rows:
    orig = ROOT + f"references/original_photos/{r['photo']}.jpg"
    to, ts = tags(orig), tags(STAGED + r["file"])
    im = Image.open(orig)
    raw = im.size
    oriented = ImageOps.exif_transpose(im).size
    sw = Image.open(STAGED + r["file"]).size
    changed = sorted(k for k in set(to) | set(ts)
                     if k not in ("JPEGThumbnail", "TIFFThumbnail", "EXIF MakerNote") and str(to.get(k)) != str(ts.get(k)))
    A.append(dict(file=r["file"], original=f"{r['photo']}.jpg", model=val(to, "Image Model"), make=val(to, "Image Make"),
                  lens=val(to, "EXIF LensModel"), focal=val(to, "EXIF FocalLength"), focal35=val(to, "EXIF FocalLengthIn35mmFilm"),
                  fnumber=val(to, "EXIF FNumber"), dzoom=val(to, "EXIF DigitalZoomRatio"), software=val(to, "Image Software"),
                  orient=val(to, "Image Orientation"), raw=list(raw), oriented=list(oriented), staged=list(sw),
                  exif_dims=[val(to, "EXIF ExifImageWidth"), val(to, "EXIF ExifImageLength")], changed=changed,
                  sha=hashlib.sha256(open(orig, "rb").read()).hexdigest()[:12]))
for a in A:
    print(f"{a['file']:34s} {a['model']:14s} f={a['focal']:>7s} eq35={a['focal35']:>3s} {a['fnumber']:>6s} dz={a['dzoom']:>9s} "
          f"raw={a['raw'][0]}x{a['raw'][1]} orient='{a['orient']}' oriented={a['oriented'][0]}x{a['oriented'][1]} staged={a['staged'][0]}x{a['staged'][1]}")
    print(f"{'':34s} EXIF fields that differ original->staged: {a['changed']}")
report["A"] = A

# ---------------------------------------------------------------- B
print("\n=== B. EXIF tags that are NOT identical across the 10 originals")
allt = [tags(ROOT + f"references/original_photos/{r['photo']}.jpg") for r in rows]
keys = sorted(set().union(*[set(t) for t in allt]) - {"JPEGThumbnail", "TIFFThumbnail"})
diff, same = [], []
for k in keys:
    vals = [str(t.get(k)) for t in allt]
    (same if len(set(vals)) == 1 else diff).append((k, vals))
print("identical in all 10:", [k for k, _ in same if any(s in k for s in ("Model", "Make", "Focal", "FNumber", "Lens", "Zoom", "ColorSpace", "Scene", "Software", "MeteringMode", "WhiteBalance", "Exif"))][:30])
print("differ between photos:", [k for k, _ in diff])
report["B_differing_tags"] = [k for k, _ in diff]
report["B_identical_key_tags"] = {k: v[0] for k, v in same if any(s in k for s in ("Model", "Make", "FocalLength", "FNumber", "LensModel", "DigitalZoom", "SceneCaptureType", "Software"))}
print("key identical tags:", json.dumps(report["B_identical_key_tags"]))

# ---------------------------------------------------------------- C
print("\n=== C. mirror / rotate / crop / resize verification against the original pixels")
C = []
for r in rows:
    orig = Image.open(ROOT + f"references/original_photos/{r['photo']}.jpg")
    expect = np.asarray(ImageOps.mirror(ImageOps.exif_transpose(orig).convert("RGB")), dtype=np.int16)
    got = np.asarray(Image.open(STAGED + r["file"]).convert("RGB"), dtype=np.int16)
    same_shape = expect.shape == got.shape
    mad = float(np.abs(expect - got).mean()) if same_shape else None
    # would NOT flipping fit better?  (sanity: the staged copy must match the mirrored original, not the unmirrored one)
    noflip = float(np.abs(np.asarray(ImageOps.exif_transpose(orig).convert("RGB"), dtype=np.int16) - got).mean()) if same_shape else None
    C.append(dict(file=r["file"], same_shape=same_shape, mean_abs_diff=round(mad, 2) if mad is not None else None, vs_unflipped=round(noflip, 1) if noflip else None))
    print(f"{r['file']:34s} shape equal to oriented original: {same_shape}; mean abs diff vs mirrored original {mad:.2f}/255 (vs un-mirrored {noflip:.1f}/255)")
report["C"] = C

# ---------------------------------------------------------------- D
print("\n=== D. focal length from image content (PnP on a generic, un-fitted head; every detected photo)")
M = np.load(W + "/model_v0.npz", allow_pickle=True)
LM = np.load(W + "/landmark_map.npz")
det = json.load(open(W + "/photo_landmarks.json"))
OVAL = {10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109}
BROWS = {46, 53, 52, 65, 55, 70, 63, 105, 66, 107, 276, 283, 282, 295, 285, 300, 293, 334, 296, 336}
sel = np.array([k for k in np.flatnonzero(LM["ok"] & (LM["spread"] < 0.004) & (LM["nviews"] >= 4)) if k not in OVAL and k not in BROWS])
P3 = np.einsum("kc,kcx->kx", LM["bary"][sel], M["V0"].astype(float)[LM["tri"][sel]])
NOLM = {"153119", "152839"}
D = []
for r in rows:
    pid = r["photo"]
    d = det.get(pid + ".jpg", {})
    if not d.get("landmarks") or pid[-6:] in NOLM:
        print(f"{r['file']:34s} no reliable landmarks: not testable")
        continue
    obs = np.array(d["landmarks"])[sel][:, :2].astype(float)
    size = max(np.ptp(obs[:, 0]), np.ptp(obs[:, 1]))
    best, curve = None, {}
    for f in range(1000, 2001, 25):
        K = np.array([[f, 0, 768], [0, f, 1024], [0, 0, 1.0]])
        ok, rv, tv, inl = cv2.solvePnPRansac(P3, obs, K, None, reprojectionError=8.0, iterationsCount=300)
        if not ok or inl is None or len(inl) < 30:
            continue
        pr = cv2.projectPoints(P3, rv, tv, K, None)[0][:, 0]
        e = float(np.median(np.linalg.norm(pr - obs, axis=1))) / size * 100
        curve[f] = e
    fb = min(curve, key=curve.get)
    near = [f for f, e in curve.items() if e <= curve[fb] * 1.03]
    D.append(dict(file=r["file"], best_f=fb, within3pct=[min(near), max(near)], err_at_best=round(curve[fb], 2),
                  err_1422=round(curve.get(1425, float("nan")), 2), err_1479=round(curve.get(1475, float("nan")), 2)))
    print(f"{r['file']:34s} best f = {fb} px (error within 3% of minimum for {min(near)}-{max(near)} px); median error {curve[fb]:.2f}% of face size "
          f"(at 1425: {curve.get(1425, float('nan')):.2f}%, at 1475: {curve.get(1475, float('nan')):.2f}%)")
if D:
    bf = np.array([x["best_f"] for x in D], float)
    print(f"-> {len(D)} testable photos: median best f = {np.median(bf):.0f} px, spread (min-max) {bf.min():.0f}-{bf.max():.0f} px, "
          f"relative std {bf.std() / bf.mean() * 100:.1f}%.  EXIF-derived values: 1479 px (diagonal convention), 1422 px (FaceBuilder with EXIF 25)")
report["D"] = D

# ---------------------------------------------------------------- E
print("\n=== E. add-on and Core Library versions")
pack = zipfile.ZipFile(ROOT + "facebuilder/install/keentools_2026.3.1_for_blender.zip")
core = zipfile.ZipFile(ROOT + "facebuilder/install/keentools-core-2026.3.1-windows.zip")
man = pack.read("keentools/blender_manifest.toml").decode()
v_manifest = re.search(r'^version\s*=\s*"([^"]+)"', man, re.M).group(1)
cfg = pack.read("keentools/addon_config.py").decode()
v_cfg = re.search(r"addon_version\s*=\s*'([^']+)'", cfg).group(1)
loader = pack.read("keentools/blender_independent_packages/pykeentools_loader/config.py").decode()
v_min = re.search(r"MINIMUM_VERSION_REQUIRED[^=]*=\s*\(([^)]*)\)", loader).group(1).replace(" ", "")
pyd = next(n for n in core.namelist() if n.endswith("pykeentools.cp313-win_amd64.pyd"))
blob = core.read(pyd)
hits = len(re.findall(rb"2026\.3\.1", blob))
pe = pefile.PE(data=blob, fast_load=True)
pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_RESOURCE"]])
fv = []
for fi in getattr(pe, "FileInfo", []) or []:
    for e in fi:
        if hasattr(e, "StringTable"):
            for st in e.StringTable:
                for k, v in st.entries.items():
                    if k in (b"FileVersion", b"ProductVersion"):
                        fv.append((k.decode(), v.decode()))
other_versions = sorted({m.group(0).decode() for m in re.finditer(rb"20\d\d\.\d\.\d", blob)})
print(f"add-on manifest version       : {v_manifest}")
print(f"add-on addon_config version   : {v_cfg}")
print(f"add-on minimum core required  : {v_min}")
print(f"core package file name        : keentools-core-2026.3.1-windows.zip")
print(f"core binary '2026.3.1' strings: {hits} occurrences; other version-like strings: {other_versions}")
print(f"core binary PE version info   : {fv or 'none present'}")
report["E"] = dict(manifest=v_manifest, addon_config=v_cfg, min_core=v_min, core_binary_hits=hits, core_other_versions=other_versions, pe_version=fv)
json.dump(report, open(W + "/camera_audit.json", "w"), indent=1)
print("\nwrote", W + "/camera_audit.json")
