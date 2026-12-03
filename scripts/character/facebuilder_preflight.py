"""Preflight: is everything ready so that the ONLY remaining action is the owner's licence acceptance and trial start?

Read-only. Checks vendor packages and version agreement, staged photos (same camera, original focal tags untouched, no crop), preserved MPFB2
versions, original photographs, Blender 5.2.3, output folder, disk space, v05 baseline renders and the post-trial toolkit.
Executes no KeenTools code.   usage: facebuilder_preflight.py
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import Image, ImageOps

ROOT = "D:/shyammohan-dev/assets/character/"
BLENDER = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# 1 vendor packages: hashes, integrity, version agreement
inst = ROOT + "facebuilder/install/"
manifest = {}
for line in open(inst + "SHA256.txt"):
    h, n = line.strip().split(" *")
    manifest[n] = h
for n, h in manifest.items():
    check(f"installer {n} hash", sha(inst + n) == h, h[:12] + "...")
core = zipfile.ZipFile(inst + "keentools-core-2026.3.1-windows.zip")
pack = zipfile.ZipFile(inst + "keentools_2026.3.1_for_blender.zip")
check("core zip integrity (all CRCs)", core.testzip() is None, f"{len(core.namelist())} entries")
check("core ships cp313 win_amd64 binary", any(n.endswith("pykeentools.cp313-win_amd64.pyd") for n in core.namelist()))
man = pack.read("keentools/blender_manifest.toml").decode()
cfg = pack.read("keentools/addon_config.py").decode()
loader = pack.read("keentools/blender_independent_packages/pykeentools_loader/config.py").decode()
v_manifest = re.search(r'^version\s*=\s*"([^"]+)"', man, re.M).group(1)
v_cfg = re.search(r"addon_version\s*=\s*'([^']+)'", cfg).group(1)
v_min = re.search(r"MINIMUM_VERSION_REQUIRED[^=]*=\s*\(([^)]*)\)", loader).group(1).replace(" ", "").replace(",", ".")
v_core = re.search(r"Project version\s*-\s*([\d.]+)", core.read("pykeentools_installation/build_info.txt").decode()).group(1)
check("add-on and Core Library versions match", len({v_manifest, v_cfg, v_min, v_core}) == 1, f"manifest {v_manifest}, config {v_cfg}, min core {v_min}, core build_info {v_core}")
check("pack manifest: no maximum Blender version", "blender_version_max" not in man and "blender_version_min" in man)
check("pack whitelists Blender 5.2", "(5, 0), (5, 1), (5, 2)" in cfg)

# 2 staged photos: same camera, original focal tags untouched, upright, nothing cropped
ph = ROOT + "facebuilder/photos/"
files = sorted(glob.glob(ph + "T*_*.jpg"))
check("7 photographs staged, no stale files", len(files) == 7, f"{len(files)} files")
rows = {r["file"]: r for r in json.load(open(ph + "photo_set.json"))}
check("every staged file is in the photo set", {os.path.basename(f) for f in files} == set(rows))
bad_cam, bad_focal, bad_size, bad_ops = [], [], [], []
ref = None
for f in files:
    im = Image.open(f)
    ex = im.getexif()
    ifd = ex.get_ifd(0x8769)
    sig = (ex.get(0x010F), ex.get(0x0110), ex.get(0x0131), str(ifd.get(0x920A)), ifd.get(0xA405), str(ifd.get(0x829D)), str(ifd.get(0xA404)))
    ref = ref or sig
    if sig != ref:
        bad_cam.append(os.path.basename(f))
    r = rows[os.path.basename(f)]
    o = Image.open(ROOT + f"references/original_photos/{r['photo']}.jpg")
    oi = o.getexif().get_ifd(0x8769)
    if not (str(oi.get(0x920A)) == str(ifd.get(0x920A)) and oi.get(0xA405) == ifd.get(0xA405) and str(oi.get(0xA404)) == str(ifd.get(0xA404))):
        bad_focal.append(os.path.basename(f))
    if im.size != (1536, 2048) or ifd.get(0xA002) != 1536 or ifd.get(0xA003) != 2048 or ex.get(0x0112) not in (None, 1):
        bad_size.append(os.path.basename(f))
check("all staged photos: same Make/Model/Software/focal/35mm/f-number/digital zoom", not bad_cam, ", ".join(bad_cam) or f"{ref[1]}, {ref[3]} mm, 35mm-equiv {ref[4]}, f/{eval(ref[5]):.1f}, digital zoom x{eval(ref[6]):.2f}")
check("focal length, 35mm-equivalent and digital-zoom tags identical to the originals", not bad_focal, ", ".join(bad_focal))
check("upright 1536x2048 and EXIF size tags consistent", not bad_size, ", ".join(bad_size))
check("pin-guide overlays present", len(glob.glob(ph + "guides/*_guide.jpg")) == 7)

# 3 originals untouched
bad = []
for line in open(ROOT + "references/original_photos_SHA256.txt"):
    h, p = line.rstrip("\r\n").split("  ", 1)
    fp = ROOT + "references/" + p
    if sha(fp) != h or os.access(fp, os.W_OK):
        bad.append(p)
check("35 original photographs unchanged and read-only", not bad, ", ".join(bad[:3]))

# 4 MPFB2 versions preserved
pm = ROOT + "blender_source/PRESERVED/"
bad = []
for line in open(ROOT + "blender_source/PRESERVED_SHA256.txt"):
    line = line.rstrip("\r\n")
    h, n = line.split(" *") if " *" in line else line.split("  ", 1)
    if not os.path.exists(pm + n) or sha(pm + n) != h or os.access(pm + n, os.W_OK):
        bad.append(n)
check("preserved MPFB2 versions intact and read-only", not bad, ", ".join(bad[:3]))
for v in ("v03", "v04", "v05"):
    check(f"head_fit_{v}.blend preserved", os.path.exists(pm + f"head_fit_{v}.blend"))

# 5 Blender
try:
    out = subprocess.run([BLENDER, "--version"], capture_output=True, text=True, timeout=60).stdout
    check("Blender 5.2.3 present", "Blender 5.2.3" in out, out.splitlines()[0] if out else "")
except Exception as exc:
    check("Blender 5.2.3 present", False, repr(exc))

# 6 folders and space
out_dir = ROOT + "facebuilder/output/"
os.makedirs(out_dir, exist_ok=True)
try:
    open(out_dir + ".write_test", "w").write("ok")
    os.remove(out_dir + ".write_test")
    check("output folder writable", True, out_dir)
except Exception as exc:
    check("output folder writable", False, repr(exc))
free = shutil.disk_usage("D:/").free / 1e9
check("free disk space on D: (>= 5 GB)", free >= 5, f"{free:.0f} GB")

# 7 baseline and toolkit
check("v05 bare baseline renders (8 views)", len(glob.glob(ROOT + "renders/facebuilder_prep/v05_bare/v05bare_*.png")) == 8)
tk = ["fb_inspect.py", "hl_build_fb.py", "compare_fb.py", "fb_export_check.py", "hl_make_mock_fb.py", "camera_audit.py"]
check("post-trial toolkit scripts present", all(os.path.exists("D:/shyammohan-dev/scripts/character/" + t) for t in tk))
check("toolkit dry-run on a stand-in project passed", os.path.exists(ROOT + "blender_source/_work/mock/compare/compare_fb_153113.jpg"))
check("no KeenTools installed in the private Blender profile", not glob.glob(ROOT + "blender_source/_profile/extensions/*/keentools*"))

ok = all(r[1] for r in results)
print("\n" + ("READY: the only remaining action is yours (accept the licence, install, start the trial)." if ok
              else "NOT READY: fix the FAIL lines above."))
sys.exit(0 if ok else 1)
