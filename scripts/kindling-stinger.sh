#!/usr/bin/env bash
# Encode the Kindling stinger: Blender frames + the synthesized paper sound
# -> stingers/kindling.webm (VP9 with alpha, Opus audio). Needs ffmpeg with libvpx.
#
#   blender --background --factory-startup --python blender/kindling_stinger.py
#   python3 scripts/kindling-stinger-audio.py
#   bash scripts/kindling-stinger.sh
#
# -auto-alt-ref 0 because libvpx's alt-ref frames and an alpha plane do not
# mix in some decoders; the cost at 1.2 s is nothing.
set -euo pipefail
cd "$(dirname "$0")/.."
frames=(blender/out/stinger/*.png)
[ "${#frames[@]}" -eq 72 ] || { echo "expected 72 frames in blender/out/stinger, found ${#frames[@]}"; exit 1; }
ffmpeg -hide_banner -loglevel error -y \
  -framerate 60 -i blender/out/stinger/%04d.png \
  -i stingers/kindling-stinger.wav \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 28 -row-mt 1 -auto-alt-ref 0 -deadline good -cpu-used 2 \
  -c:a libopus -b:a 128k -shortest \
  stingers/kindling.webm
ls -l stingers/kindling.webm
