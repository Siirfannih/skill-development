#!/bin/bash
# pasang.sh <proyek-hyperframes> — salin rig kamera + ekspor event ke <proyek>/lib/mg/ (HyperFrames tidak boleh fetch saat render).
# Membundel ulang spec lebih dulu, jadi angka selalu dari spec/*.json.
set -euo pipefail
[ $# -eq 1 ] || { echo "pakai: $0 <proyek-hyperframes>"; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"; A="$(cd "$HERE/.." && pwd)"
python3 "$A/inti/bundel_spec.py" >/dev/null
mkdir -p "$1/lib/mg"
cp "$A/inti/spec.gen.js" "$A/inti/kamera_inti.js" "$HERE/kamera.js" "$HERE/events_export.js" "$1/lib/mg/"
echo "lib/mg/ terpasang di $1 (spec.gen.js, kamera_inti.js, kamera.js, events_export.js)"
