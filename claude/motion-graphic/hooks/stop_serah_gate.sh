#!/bin/bash
# stop_serah_gate.sh — hook Stop Claude Code (OPSIONAL, TIDAK terpasang otomatis): menahan agen berhenti dengan klaim
# "video selesai" bila render final terakhir proyek belum lolos serah_gate (bukti tonton+dengar terikat md5 dan
# setiap keluhan sudah diuji ulang). Alat ukur lain tidak diperiksa di sini: angka bukan pemblokir.
#
# Pasang manual (oleh Irfan, bukan oleh agen) di .claude/settings.json proyek video:
#   "hooks": { "Stop": [ { "hooks": [ { "type": "command",
#       "command": "MG_SERAH_PROYEK=/path/proyek bash /path/claude/motion-graphic/hooks/stop_serah_gate.sh" } ] } ] }
# Variabel: MG_SERAH_PROYEK = folder proyek (berisi qc/render.log). Tanpa variabel ini hook diam (exit 0).
# Perilaku: render final terakhir dibaca dari qc/render.log; serah_gate dijalankan dengan manifest qc/bukti-indera.json.
#   DITERIMA -> exit 0. DITOLAK -> exit 2 + alasan di stderr (Claude Code: Stop diblok, alasan dikirim ke agen).
#   stop_hook_active=true di masukan (agen sudah ditahan sekali) -> exit 0, supaya tidak berputar.
set -uo pipefail
masuk="$(cat 2>/dev/null || true)"
case "$masuk" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac
P="${MG_SERAH_PROYEK:-}"; [ -n "$P" ] && [ -f "$P/qc/render.log" ] || exit 0
OUT="$(grep -E '^final [0-9-]+ [0-9:]+ ke-[0-9]+ penuh -> ' "$P/qc/render.log" | tail -1 | sed 's/.* -> //')"
[ -n "$OUT" ] && [ -f "$OUT" ] || exit 0
HERE="$(cd "$(dirname "$0")" && pwd)"
hasil="$(python3 "$HERE/../scripts/gerbang/serah_gate.py" "$OUT" --manifest "$P/qc/bukti-indera.json" 2>&1)"; rc=$?
[ "$rc" = 0 ] && exit 0
{ echo "Render final $OUT belum lolos serah_gate (rc=$rc). Jangan menyatakan video selesai sebelum ditonton+didengar:"
  echo "$hasil" | tail -25; } >&2
exit 2
