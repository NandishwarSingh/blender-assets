#!/usr/bin/env bash
# Photographic finishing grade (ImageMagick) — applies the "lens effects /
# imperfections" tips from the Medium photorealism articles:
#   subtle bloom on highlights + radial vignette + fine film grain + slight warmth.
# Usage: ./post_grade.sh in.png [out.png]
set -e
IN="$1"; OUT="${2:-${1%.*}_graded.png}"
W=$(identify -format "%w" "$IN"); H=$(identify -format "%h" "$IN")
magick "$IN" \
  \( +clone -level 58%,100% -blur 0x12 \) -compose screen -composite \
  \( -size "${W}x${H}" radial-gradient:white-gray62 \) -compose multiply -composite \
  \( -size "${W}x${H}" xc:gray50 -attenuate 0.16 +noise Gaussian -colorspace gray \) -compose overlay -composite \
  -modulate 102,108,100 \
  "$OUT"
echo "graded -> $OUT"
