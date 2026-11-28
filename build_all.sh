#!/usr/bin/env bash
# Regenerate every asset (geometry -> render -> GLB) headlessly.
set -e
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"

for script in \
  m_prop_chest.py \
  m_kit_nature.py \
  m_vehicle_car.py \
  m_char_slime.py \
  m_prop_crate_textured.py \
  m_prop_chest_soft.py \
  m_kit_nature_soft.py \
  m_vehicle_car_soft.py \
  m_char_slime_soft.py \
  m_prop_crate_soft.py
do
  echo "=== $script ==="
  "$BLENDER" --background --python "$HERE/$script" 2>&1 | grep -E "::ASSET::|DONE|Error|Traceback"
done

echo "=== validating GLBs ==="
"$BLENDER" --background --python "$HERE/validate.py" 2>&1 | grep -E "asset|OK|FAILED|TOTAL"
echo "Done. Outputs in out/glb, out/renders, out/blend."
