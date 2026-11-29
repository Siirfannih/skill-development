#!/bin/bash
# render-ep.sh — pembungkus render.sh untuk proyek yang memakai kit/ di luar remotion/src.
# render.sh hanya melihat remotion/src dan public untuk memutuskan bundle basi; perubahan kit/ tidak terlihat.
# Skrip ini menyentuh src/index.ts bila ada berkas kit/ yang lebih baru, lalu meneruskan semua argumen ke render.sh.
#   kit/alat/render-ep.sh <proyek> <mode> <Comp> ...
set -euo pipefail
P="$(cd "$1" && pwd)"; KIT="$P/kit"; IDX="$P/remotion/src/index.ts"
if [ -n "$(find "$KIT" -type f \( -name "*.ts" -o -name "*.tsx" -o -name "*.json" \) -newer "$IDX" 2>/dev/null | head -1)" ]; then touch "$IDX"; echo "kit berubah: bundle dibuat ulang"; fi
SKILL="${SKILL_DEV:-$(git -C "$P" rev-parse --show-toplevel)}/claude/motion-graphic/scripts/juri/render.sh"
exec bash "$SKILL" "$@"
