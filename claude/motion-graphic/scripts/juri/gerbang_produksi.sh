#!/bin/bash
# Gerbang produksi untuk render final: komposisi episode, ujung SFX, dan mix di speaker HP. Netral gaya: tidak ada
# daftar format atau template; yang diperiksa hanya ukuran yang berlaku di gaya apa pun.
#
#   gerbang_produksi.sh [--ketat] <proyek> [<folder audio terkunci>] [<python ber-numpy+soundfile>]
#
# Dipanggil render.sh mode final/lego. Tiap gerbang bersyarat pada adanya file terkait di proyek, supaya proyek tanpa
# file itu tetap berjalan; begitu filenya ada, hasil gagal atau tidak terbaca = keluar 1 (fail-closed).
#   KOMPOSISI  data episode (remotion/src/data/*.json yang memuat "adegan" dan "kt"; atau daftar di KOMPOSISI_DATA) dan
#              remotion/public/*/aset.json ada -> gate/cek_komposisi.py (WAJAH, INSET, TEPI, ASET selalu memblokir).
#   KETAT      pilihan proyek, tidak pernah bawaan: flag --ketat, atau file <proyek>/qc/ketat. File kosong (atau hanya
#              komentar #) = semua tanda memblokir (cek_komposisi.py --ketat). File berisi nama tanda (mis. "JEDA KARTU
#              LOGO") = tanda itu ikut memblokir di samping empat tanda bawaan. Nama tanda tak dikenal = keluar 1.
#              Mode ketat mewajibkan data episode + aset.json ada.
#   PERMUKAAN  <proyek>/remotion/src dan <proyek>/storyboard (bila ada) -> gate/permukaan_cek.py: INVENTARIS sistem huruf, bayangan,
#              gradien, kaca/blur, 3D (KEBIJAKAN-v2: sistem, bukan larangan). Hanya dicetak, tidak pernah memblokir. Perilaku lama
#              (K1/K2 memblokir): PERMUKAAN_GERBANG=1. Placeholder (negatif_cek.py) tidak dipanggil di sini; jalankan terpisah.
#   WARNA      palet.json di <proyek> atau <proyek>/qc (dari warna/cek-warna.mjs masuk) -> warna/cek-warna.mjs keluar pada
#              qc/stills dan storyboard/png (html di panels/ atau still tanpa teks <nama>.tanpa-teks.png di sebelahnya): warna nyasar,
#              kontras APCA, warna nanggung. Node atau node_modules hilang = GAGAL (fail-closed). Lewati hanya dengan alasan tertulis
#              di qc/warna_lewati.txt (>= 20 huruf selain komentar #); laporan JSON: qc/warna.json.
#   POTONG     sfx_potong.json di folder audio terkunci, <proyek>/audio, atau <proyek>/qc -> audio/sfx_potong.py --laporan.
#   HP         stem_vo.wav + stem_music.wav + stem_sfx.wav di salah satu folder itu -> audio/audio_phone.py --gate
#              (mix.wav dan cues.json wajib ada di folder yang sama).
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FLAG_KETAT=0; ARGS=()
for a in "$@"; do if [ "$a" = "--ketat" ]; then FLAG_KETAT=1; else ARGS+=("$a"); fi; done
[ "${#ARGS[@]}" -ge 1 ] || { sed -n '2,20p' "$0"; exit 1; }
P="$(cd "${ARGS[0]}" && pwd)" || exit 1; AUDIO_DIR="${ARGS[1]:-$P/audio}"; PY="${ARGS[2]:-python3}"
R="$P/remotion"; QC="$P/qc"; gagal=0; KETAT=(); WAJIB=0

if [ "$FLAG_KETAT" = 1 ]; then KETAT=(--ketat); WAJIB=1; echo "komposisi ketat: semua tanda memblokir (flag --ketat)"
elif [ -f "$QC/ketat" ]; then
  WAJIB=1; TANDA="$(sed 's/#.*//' "$QC/ketat" | tr ',a-z' ' A-Z' | xargs)"
  if [ -z "$TANDA" ]; then KETAT=(--ketat); echo "komposisi ketat: semua tanda memblokir (qc/ketat)"
  else KETAT=(--blok "WAJAH,INSET,TEPI,ASET,${TANDA// /,}"); echo "komposisi ketat: bawaan + $TANDA memblokir (qc/ketat)"; fi
fi

EPS=()
if [ -n "${KOMPOSISI_DATA:-}" ]; then read -r -a EPS <<< "$KOMPOSISI_DATA"
else
  for f in "$R"/src/data/*.json; do [ -f "$f" ] || continue
    python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));sys.exit(0 if isinstance(d,dict) and "adegan" in d and "kt" in d else 1)' "$f" 2>/dev/null && EPS+=("$f")
  done
fi
ASET="$(ls "$R"/public/*/aset.json 2>/dev/null | head -1)"
if [ "${#EPS[@]}" -gt 0 ] && [ -n "$ASET" ]; then
  python3 "$HERE/../gate/cek_komposisi.py" "${EPS[@]}" --public "$R/public" ${KETAT[@]+"${KETAT[@]}"} \
    || { echo "GAGAL gerbang komposisi: perbaiki tanda di atas pada data episode (cek_komposisi.py), lalu build ulang."; gagal=1; }
elif [ "$WAJIB" = 1 ]; then
  echo "GAGAL gerbang komposisi: mode ketat butuh data episode (remotion/src/data/*.json) dan remotion/public/<ep>/aset.json."; gagal=1
else echo "gerbang komposisi: dilewati (tidak ada data episode + aset.json)"; fi

SRC=(); for d in "$R/src" "$P/storyboard"; do [ -d "$d" ] && SRC+=("$d"); done
if [ "${#SRC[@]}" -gt 0 ]; then
  if [ "${PERMUKAAN_GERBANG:-0}" = 1 ]; then
    python3 "$HERE/../gate/permukaan_cek.py" --gerbang "${SRC[@]}" \
      || { echo "GAGAL gerbang permukaan (PERMUKAAN_GERBANG=1): K1/K2 memblokir."; gagal=1; }
  else
    echo "permukaan: inventaris sistem (laporan, tidak memblokir):"
    python3 "$HERE/../gate/permukaan_cek.py" "${SRC[@]}" || echo "catatan: inventaris permukaan tidak terbaca (tidak memblokir)"
  fi
else echo "permukaan: dilewati (tidak ada remotion/src atau storyboard)"; fi

PALET=""; for c in "$P/palet.json" "$QC/palet.json"; do [ -f "$c" ] && { PALET="$c"; break; }; done
if [ -n "$PALET" ]; then
  ALASAN_W="$( [ -f "$QC/warna_lewati.txt" ] && sed 's/#.*//' "$QC/warna_lewati.txt" | tr -d '[:space:]' || true )"
  if [ "${#ALASAN_W}" -ge 20 ]; then echo "warna: dilewati dengan alasan tertulis (qc/warna_lewati.txt)"
  else
    WD=(); for d in "$QC/stills" "$P/storyboard/png"; do [ -d "$d" ] && ls "$d"/*.png >/dev/null 2>&1 && WD+=("$d"); done
    if [ "${#WD[@]}" -eq 0 ]; then echo "GAGAL gerbang warna: palet.json ada tetapi tidak ada still (qc/stills atau storyboard/png) untuk diperiksa."; gagal=1
    elif ! command -v node >/dev/null 2>&1 || [ ! -d "$HERE/../warna/node_modules" ]; then
      echo "GAGAL gerbang warna: node atau scripts/warna/node_modules tidak ada (jalankan 'npm ci' di scripts/warna), atau tulis alasan di qc/warna_lewati.txt."; gagal=1
    else
      mkdir -p "$QC"
      for d in "${WD[@]}"; do
        node "$HERE/../warna/cek-warna.mjs" keluar "$d" --palet "$PALET" --json > "$QC/warna.json" \
          || { echo "GAGAL gerbang warna ($d): warna nyasar, kontras APCA, atau warna nanggung (laporan qc/warna.json; palet = $PALET)."; gagal=1; }
      done
    fi
  fi
else echo "warna: dilewati (tidak ada palet.json; buat dengan warna/cek-warna.mjs masuk <referensi>)"; fi

AUDIO_DIRS=("$AUDIO_DIR" "$P/audio" "$QC")
# Jika stem tidak berada langsung di top-level folder audio, pindai subfolder render terbaru (mis. audio/render_r11 atau audio/render)
HAS_TOP_STEM=0
for d in "${AUDIO_DIRS[@]}"; do
  if [ -f "$d/stem_vo.wav" ] && [ -f "$d/stem_music.wav" ] && [ -f "$d/stem_sfx.wav" ]; then
    HAS_TOP_STEM=1; break
  fi
done
if [ "$HAS_TOP_STEM" = 0 ]; then
  NEWEST_RENDER="$(ls -td "$P"/audio/render_* "$P/audio/render" 2>/dev/null | while read -r rd; do
    [ -f "$rd/stem_vo.wav" ] && [ -f "$rd/stem_music.wav" ] && [ -f "$rd/stem_sfx.wav" ] && { echo "$rd"; break; }
  done || true)"
  [ -n "$NEWEST_RENDER" ] && AUDIO_DIRS+=("$NEWEST_RENDER")
fi

SUDAH=":"
CUES_FOUND=""
for d in "${AUDIO_DIRS[@]}"; do
  [ -d "$d" ] || continue; d="$(cd "$d" && pwd)"; case "$SUDAH" in *":$d:"*) continue ;; esac; SUDAH="$SUDAH$d:"
  [ -f "$d/cues.json" ] && [ -z "$CUES_FOUND" ] && CUES_FOUND="$d/cues.json"
  if [ -f "$d/sfx_potong.json" ]; then
    "$PY" "$HERE/../audio/sfx_potong.py" --laporan "$d/sfx_potong.json" \
      || { echo "GAGAL gerbang potong SFX ($d/sfx_potong.json): potong di jeda sunyi atau fade 150-300 ms yang selesai di batas objek."; gagal=1; }
  fi
  if [ -f "$d/stem_vo.wav" ] && [ -f "$d/stem_music.wav" ] && [ -f "$d/stem_sfx.wav" ]; then
    "$PY" "$HERE/../audio/audio_phone.py" --root "$d" --gate \
      || { echo "GAGAL gerbang speaker HP / BGM ($d): periksa harsh SFX, kejelasan VO, dan kehadiran BGM vs SFX (audio_phone.py --root $d --list)."; gagal=1; }
  fi
done

# VO-scene sync gate (jika manifest scene_timing + words.json tersedia)
SCENE_TIMING="$(ls -t "$QC"/scene_timing*.json 2>/dev/null | head -1 || true)"
WORDS_JSON="$(ls -t "$P"/vo/words*.json "$P"/audio/words*.json 2>/dev/null | head -1 || true)"
if [ -n "$SCENE_TIMING" ] && [ -n "$WORDS_JSON" ]; then
  "$PY" "$HERE/../gate/vo_scene_sync.py" --words "$WORDS_JSON" --scenes "$SCENE_TIMING" \
    || { echo "GAGAL gerbang sinkron VO-adegan ($SCENE_TIMING vs $WORDS_JSON)."; gagal=1; }
fi

# SFX density gate ketat (jika cues.json + video deliverable sudah ada)
VID_CAND="$(ls -t "$P"/deliver/*.mp4 "$QC/final.mp4" 2>/dev/null | head -1 || true)"
if [ -n "$CUES_FOUND" ] && [ -n "$VID_CAND" ]; then
  "$PY" "$HERE/../gate/sfx_density.py" "$VID_CAND" "$CUES_FOUND" --ketat \
    || { echo "GAGAL gerbang sfx_density ($CUES_FOUND pada $VID_CAND)."; gagal=1; }
fi
exit "$gagal"
