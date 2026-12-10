#!/bin/bash
# pasang.sh [--bundel] <proyek-hyperframes> — salin rig kamera + ekspor event ke <proyek>/lib/mg/ (HyperFrames tidak boleh fetch saat render).
# Repo skill diperlakukan BACA-SAJA: yang disalin adalah adaptor/inti/spec.gen.js yang sudah dibundel dan di-commit.
# Sebelum menyalin, `bundel_spec.py --cek` (tidak menulis) memastikan spec.gen.js sama dengan spec/*.json; basi -> keluar 1
# tanpa menyalin. Bundel ulang (MENULIS adaptor/inti/spec.gen.js di repo skill) hanya dengan --bundel, untuk pemelihara
# skill / CI, bukan saat produksi proyek.
set -euo pipefail
BUNDEL=0
if [ "${1:-}" = "--bundel" ]; then BUNDEL=1; shift; fi
[ $# -eq 1 ] || { echo "pakai: $0 [--bundel] <proyek-hyperframes>"; exit 2; }
HERE="$(cd "$(dirname "$0")" && pwd)"; A="$(cd "$HERE/.." && pwd)"
if [ "$BUNDEL" = 1 ]; then
  python3 "$A/inti/bundel_spec.py"
elif ! python3 "$A/inti/bundel_spec.py" --cek >/dev/null; then
  echo "GAGAL: $A/inti/spec.gen.js basi terhadap spec/*.json; tidak ada yang disalin." >&2
  echo "  Pemelihara skill: $0 --bundel $1 (atau python3 $A/inti/bundel_spec.py) lalu commit spec.gen.js." >&2
  exit 1
fi
mkdir -p "$1/lib/mg"
cp "$A/inti/spec.gen.js" "$A/inti/kamera_inti.js" "$HERE/kamera.js" "$HERE/events_export.js" "$1/lib/mg/"
echo "lib/mg/ terpasang di $1 (spec.gen.js, kamera_inti.js, kamera.js, events_export.js)"
