#!/usr/bin/env bash
# Bake the 4096 albedo from the current fit_v04, finish it, render the identical-camera set, compose the comparison sheets.
set -e
ROOT="D:/shyammohan-dev"
export FIT_WORK="$ROOT/assets/character/blender_source/_work" BLENDER_USER_RESOURCES="$ROOT/assets/character/blender_source/_profile"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$ROOT"
echo "bake start $(date +%H:%M)"
TAG=v04 TEX_RES=4096 "$BL" --background --python scripts/character/hl_bake_texture.py 2>&1 | grep -E "RESULT_JSON|Traceback" | cut -c1-160
python -P scripts/character/finish_texture.py v04 "$ROOT/assets/character/textures/head_albedo_v04.png"
echo "texture done $(date +%H:%M)"
TAG=v04 TEXTURE="$ROOT/assets/character/textures/head_albedo_v04.png" OUT_BLEND="$ROOT/assets/character/blender_source/head_fit_v04.blend" \
  OUT_RENDERS="$ROOT/assets/character/renders" SCALE=1.0 SAMPLES=192 EXPOSURE=-0.3 HAIR=1 GLASSES=1 VIEWS=front,left34,profile,glasses_front,macro \
  "$BL" --background --python scripts/character/hl_build_v04.py 2>&1 | grep -E "RESULT_JSON|Traceback|Error" | cut -c1-200
RENDERS="$ROOT/assets/character/renders" python -P scripts/character/compare_v04.py "$ROOT/assets/character/renders"
echo "ALL DONE $(date +%H:%M)"
