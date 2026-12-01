#!/usr/bin/env bash
# v05: bake (4096, per-view data) -> best-view-detail texture -> scene build + identical-camera renders -> comparison sheets.
set -e
ROOT="D:/shyammohan-dev"
export FIT_WORK="$ROOT/assets/character/blender_source/_work" BLENDER_USER_RESOURCES="$ROOT/assets/character/blender_source/_profile"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$ROOT"
echo "bake start $(date +%H:%M)"
TAG=v05 TEX_RES=4096 SAVE_VIEWS=1 "$BL" --background --python scripts/character/hl_bake_texture.py 2>&1 | grep -E "RESULT_JSON|Traceback" | cut -c1-120
python -P scripts/character/finish_texture_v05.py v05 "$ROOT/assets/character/textures/head_albedo_v05.png" | tail -n 2
echo "texture done $(date +%H:%M)"
TAG=v05 TEXTURE="$ROOT/assets/character/textures/head_albedo_v05.png" OUT_BLEND="$ROOT/assets/character/blender_source/head_fit_v05.blend" \
  OUT_RENDERS="$ROOT/assets/character/renders" PREFIX=head_v05 SCALE=1.0 SAMPLES=192 EXPOSURE=-0.3 EYE_FWD=0.0030 HAIR=1 GLASSES=1 \
  VIEWS=front,left34,profile,glasses_front,macro "$BL" --background --python scripts/character/hl_build_v05.py 2>&1 | grep -E "RESULT_JSON|Traceback|Error" | cut -c1-200
RENDERS="$ROOT/assets/character/renders" python -P scripts/character/compare_v05.py "$ROOT/assets/character/renders"
echo "V05 DONE $(date +%H:%M)"
