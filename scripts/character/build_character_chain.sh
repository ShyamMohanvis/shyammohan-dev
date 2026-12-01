#!/usr/bin/env bash
# Rebuilds the whole production character from the preserved FaceBuilder head, step by step (each stage reads the previous stage's .blend).
# Needs: Blender 5.2 with the MPFB2 extension in the project profile, Python with PIL, Node with the project's gltf-transform packages.
set -e
ROOT="D:/shyammohan-dev"
BS="$ROOT/assets/character/blender_source"
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
export BLENDER_USER_RESOURCES="$BS/_profile"
cd "$ROOT"
START="${START:-1}"                       # START=4 re-runs from the outfit stage on
step() { [ "$START" -le "$1" ]; }
run() { echo "== $1 $(date +%H:%M:%S)"; shift; "$BL" --background --python "$@" 2>&1 | grep -E "RESULT_JSON|Traceback|rror:" | cut -c1-160 || true; }

# 1 eyes + skin on the preserved neutral FaceBuilder head (texture v03)
step 1 && { IN_BLEND="$BS/PRESERVED/shyam_facebuilder_v01_neutral_best.blend" OUT_BLEND="$BS/shyam_human_v02a_eyes.blend" TEXTURE="$ROOT/assets/character/textures/facebuilder/facebuilder_shyam_albedo_4096_v03.png" RENDER_DIR="" run eyes scripts/character/hl_eyes_v02.py; }
# 2 hair + glasses
step 2 && { IN_BLEND="$BS/shyam_human_v02a_eyes.blend" OUT_BLEND="$BS/shyam_human_v02b_hair_glasses.blend" RENDER_DIR="$ROOT/assets/character/renders/face_v02" PREFIX=v02b SAMPLES=96 VIEWS="153113,153200,152914,152830,153119" run hair scripts/character/hl_hair_glasses_v02.py; }
# 3 body + rig, head attached
step 3 && { IN_BLEND="$BS/shyam_human_v02b_hair_glasses.blend" OUT_BLEND="$BS/shyam_human_v03a_body.blend" RENDER_DIR="" run body scripts/character/hl_body_v03.py; }
# 4 outfit
step 4 && { IN_BLEND="$BS/shyam_human_v03a_body.blend" OUT_BLEND="$BS/shyam_human_v04a_outfit.blend" RENDER_DIR="" run outfit scripts/character/hl_outfit_v04.py; }
# 5 shape keys + clips
step 5 && { IN_BLEND="$BS/shyam_human_v04a_outfit.blend" OUT_BLEND="$BS/shyam_human_v05a_rigged.blend" QC_DIR="" run anim scripts/character/hl_anim_v05.py; }
# 6 web export + optimise
step 6 && { IN_BLEND="$BS/shyam_human_v05a_rigged.blend" OUT_GLB="$ROOT/assets/character/exports/shyam_character_next_raw.glb" WORK_DIR="$ROOT/assets/character/exports/work" run export scripts/character/hl_export_web_v06.py; }
step 6 && { node scripts/character/optimize-human.mjs assets/character/exports/shyam_character_next_raw.glb public/models/shyam_character_next.glb | tail -1; }
# 7 final stills
step 7 && { IN_BLEND="$BS/shyam_human_v05a_rigged.blend" OUT_DIR="$ROOT/assets/character/renders/final_v05" SAMPLES=96 run finals scripts/character/hl_final_renders_v05.py; }
step 7 && { python -P scripts/character/make_fb_sheets.py assets/character/renders/face_v02 assets/character/renders/final_v05/vs_photos v02b | tail -1; }
echo "CHAIN DONE $(date +%H:%M:%S)"
