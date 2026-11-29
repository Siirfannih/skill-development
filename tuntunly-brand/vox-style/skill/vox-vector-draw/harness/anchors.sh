#!/usr/bin/env bash
# anchors.sh (r10): extract the visual anchors (frames of the project's reference video) for the self-critique step.
# Third-party frames: written to anchors/local/ (gitignored), NEVER committed. Fallback that IS committed: anchors/own/.
# Usage: harness/anchors.sh [ref.mp4]   (default: $VOX_REF or ../../../tuntunly-fox-20261128-bahan/ref.mp4)
# Needs ffmpeg. Each line: name  timestamp_s  crop(w:h:x:y at 1920x1080, "full" = whole frame)  why
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
ref="${1:-${VOX_REF:-$here/../../../tuntunly-fox-20261128-bahan/ref.mp4}}"
out="$here/anchors/local"
[ -f "$ref" ] || { echo "no reference video at $ref; kritik.py falls back to anchors/own/"; exit 0; }
mkdir -p "$out"
while read -r name ts crop why; do
  [ -z "$name" ] || [ "${name:0:1}" = "#" ] && continue
  vf="scale=1920:1080"; [ "$crop" != "full" ] && vf="$vf,crop=$crop"
  ffmpeg -nostdin -v error -y -ss "$ts" -i "$ref" -frames:v 1 -vf "$vf" "$out/$name.png"
  echo "wrote $out/$name.png  ($ts s, $why)"
done <<'LIST'
a1-duo-desk     40.5  full            two people at a desk: three-quarter heads, held book with thumb in front, lamp/pen-cup/plant built from 3-6 shapes
a1-hand-book    40.5  520:420:820:520  hand holding a book: palm + thumb over the edge, prop ~ shoulder width
a2-carry-push   50.5  full            figures acting ON big props (pushing a folder, leaning on a laptop): body weight shows the action
a2-hands-prop   50.5  560:460:180:600  hands on a carried folder at 100 %
a3-object       5     full            an object built from flat halves: one shade half, one highlight, no outline
LIST
