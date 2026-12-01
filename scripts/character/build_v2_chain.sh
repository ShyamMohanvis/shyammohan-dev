#!/usr/bin/env bash
# Rebuilds the v2 character from the eye stage on (each stage reads the previous stage's .blend). START=N re-runs from stage N.
# 1 hair+glasses  2 body shape  3 blazer  4 shirt+trousers  5 shoes+watch  6 rig  7 clips  8 web export + optimise
set -e
ROOT="D:/shyammohan-dev"
BS="$ROOT/assets/character/blender_source/v2"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
export BLENDER_USER_RESOURCES="$ROOT/assets-src/blender-studio-hbm/_profile"
cd "$ROOT"
START="${START:-1}"
step() { [ "$START" -le "$1" ]; }
run() { echo "== $1 $(date +%H:%M:%S)"; shift; "$BL" --background --python "$@" 2>&1 | grep -E "RESULT_JSON|^V2[A-Z]+ (saved|body|Blazer|Shirt|Trousers|Shoes|total)|Traceback|rror:" | cut -c1-200 || true; }
step 1 && { IN_BLEND="$BS/v2_body_eyes.blend" OUT_BLEND="$BS/v2_body_hair.blend" OUT_DIR="$ROOT/assets/character/renders/v2_eval" TAG=hair2 SAMPLES=4 RES=64 GUIDES=1200 CHILDREN=6 run hair scripts/character/v2_hair_glasses.py; }
step 2 && { IN_BLEND="$BS/v2_body_hair.blend" OUT_BLEND="$BS/v2_body_shaped.blend" OUT_DIR="" run shape scripts/character/v2_body_shape.py; }
step 3 && { IN_BLEND="$BS/v2_body_shaped.blend" OUT_BLEND="$BS/v2_blazer2.blend" OUT_DIR="" run blazer scripts/character/v2_blazer.py; }
step 4 && { IN_BLEND="$BS/v2_blazer2.blend" OUT_BLEND="$BS/v2_outfit1.blend" OUT_DIR="" run outfit scripts/character/v2_shirt_trousers.py; }
step 5 && { IN_BLEND="$BS/v2_outfit1.blend" OUT_BLEND="$BS/v2_outfit2.blend" OUT_DIR="" run shoes scripts/character/v2_shoes_watch.py; }
step 6 && { IN_BLEND="$BS/v2_outfit2.blend" OUT_BLEND="$BS/v2_rigged.blend" run rig scripts/character/v2_rig.py; }
step 7 && { IN_BLEND="$BS/v2_rigged.blend" OUT_BLEND="$BS/v2_animated.blend" QC_DIR="" run anim scripts/character/v2_anim.py; }
step 8 && { IN_BLEND="$BS/v2_animated.blend" OUT_GLB="$ROOT/assets/character/exports/shyam_character_v2_raw.glb" WORK_DIR="$ROOT/assets/character/exports/work_v2" ALBEDO="$ROOT/assets/character/textures/v2_head_albedo.png" run export scripts/character/v2_export_web.py; }
step 8 && { node scripts/character/optimize-human.mjs assets/character/exports/shyam_character_v2_raw.glb public/models/shyam_character_v2.glb | tail -1; cp "$BS/v2_animated.blend" assets/character/blender_source/shyam_master_v2.blend; }
echo "V2 CHAIN DONE $(date +%H:%M:%S)"
