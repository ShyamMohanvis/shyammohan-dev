# Shared numbers for the avatar build. Used by the texture generator and the Blender scripts.
# Photo pixel (px, py) <-> avatar metres (x, z). The avatar faces +Y; its right is +X, which is
# the LEFT side of the photo, so x grows as px shrinks.

import os
HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, "/")
REPO = os.path.dirname(os.path.dirname(HERE))
# The reference photo is NOT in the repo. Point AVATAR_PHOTO at it (a front-facing photo, 1500x2000 here).
PHOTO = os.environ.get("AVATAR_PHOTO", REPO + "/assets-src/avatar_reference.jpg")
SCRATCH = os.environ.get("AVATAR_WORK", HERE + "/_work")   # generated texture goes here (git-ignored)
os.makedirs(SCRATCH, exist_ok=True)

S = 0.00064          # metres per photo pixel
PX_C = 720.0         # photo x of the face centre line
PY_E = 272.0         # photo y of the eye line
Z_E = 1.698          # avatar height of the eye line (matches the rig's head)

# photo landmarks (pixels)
LM = {
    "eye_L": (660, 272), "eye_R": (775, 272),   # image-left / image-right
    "brow_y": 235, "nose_tip": (718, 337), "nose_wing_x": (688, 752),
    "mouth_y": 375, "mouth_x": (670, 780), "chin_y": 465,
    "cheek_x": (600, 830), "ear_x": (580, 855), "ear_y": (300, 390),
    "hair_top_y": 50, "hairline_y": 150,
}

def px_to_xz(px, py):
    return (PX_C - px) * S, Z_E - (py - PY_E) * S

def xz_to_px(x, z):
    return PX_C - x / S, PY_E + (Z_E - z) / S

# texture layout: the photo crop sits top-left at 2 texels per photo pixel
TEX = 1024
CROP_X0, CROP_Y0, CROP_X1, CROP_Y1 = 500, 0, 940, 480
TEX_SCALE = 2.0
FLAT_UV = (0.975, 0.5)   # a flat skin-colour texel, for faces that do not look at the camera

def photo_to_uv(px, py):
    tx = (px - CROP_X0) * TEX_SCALE
    ty = (py - CROP_Y0) * TEX_SCALE
    return tx / TEX, 1.0 - ty / TEX

# colours (sRGB hex) sampled from the photo
COL = {
    "skin": "#966a54", "hand": "#b27a64", "blazer": "#3d444b", "shirt": "#cdd2f2",
    "trousers": "#15151d", "hair": "#100b0d", "shoe": "#0c0c0e", "thread": "#c9552a",
}
