"""Headless Blender: install MPFB2 into a private profile (BLENDER_USER_RESOURCES) and list its service APIs.

Run:  BLENDER_USER_RESOURCES=<profile dir> blender --background --python hl_setup_profile.py
The private profile keeps this pipeline independent of the desktop Blender's own preferences.
"""
import json
import os
import sys

import addon_utils
import bpy

ZIP = os.environ.get("MPFB_ZIP", r"C:\Users\SHYAM MOHAN\Tools\_downloads\mpfb-2.0.18\add-on-mpfb-v2.0.18.zip")
MOD = "bl_ext.user_default.mpfb"
out = {"resources": os.environ.get("BLENDER_USER_RESOURCES"), "blender": bpy.app.version_string}

if MOD not in sys.modules:
    try:
        out["install"] = sorted(bpy.ops.extensions.package_install_files(
            filepath=ZIP, repo="user_default", enable_on_install=True, overwrite=True))
    except Exception as exc:
        out["install"] = "ERROR " + repr(exc)
addon_utils.enable(MOD, default_set=True, persistent=True)
out["loaded"] = MOD in sys.modules
out["extension_path"] = os.path.dirname(sys.modules[MOD].__file__) if MOD in sys.modules else None

api = {}
for svc in ("humanservice.HumanService", "targetservice.TargetService", "assetservice.AssetService",
            "rigservice.RigService", "locationservice.LocationService", "materialservice.MaterialService"):
    mod, cls = svc.split(".")
    try:
        m = __import__(f"{MOD}.services.{mod}", fromlist=[cls])
        api[cls] = sorted(n for n in dir(getattr(m, cls)) if not n.startswith("_"))
    except Exception as exc:
        api[cls] = "ERROR " + repr(exc)
out["api"] = api
bpy.ops.wm.save_userpref()
print("RESULT_JSON " + json.dumps(out, default=str))
