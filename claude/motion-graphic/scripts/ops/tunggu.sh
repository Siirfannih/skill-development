#!/bin/bash
# Satu panggilan yang memblok sampai proses selesai, ganti polling (claude, agy, qwen; tanpa notifikasi latar pun jalan).
#
#   tunggu.sh --pid N [--log F] [--selesai RE] [--galat RE] [--maks 9m] [--baris 15]
#   tunggu.sh --log F --selesai RE [--galat RE] [--maks 9m]
#   tunggu.sh --job NAMA [--maks 9m]          job yang dimulai `tools/tunggu.sh jalan NAMA -- …` (folder $JOBS_DIR/NAMA)
#
# Selesai bila: PID hilang, pola --selesai muncul di log, atau rc job tertulis. Pola --galat menang atas --selesai.
# --maks (dtk, atau 30s/9m/1h; default 9m) dibuat di bawah timeout alat shell (claude 10 menit). Habis = cetak
# "MASIH JALAN" + ringkasan, keluar 3: panggil lagi perintah yang sama. Jangan menyelipkan `sleep`/cek status sendiri.
# Keluaran: satu baris status + ≤ --baris baris terakhir log. Kode keluar: 0 selesai, 1 galat/rc≠0, 2 salah pakai, 3 masih jalan.
set -uo pipefail
pid=""; log=""; ok=""; err=""; job=""; maks="9m"; baris=15; jeda="${TUNGGU_JEDA:-5}"
pakai() { sed -n '2,11p' "$0"; exit 2; }
while [ $# -gt 0 ]; do
  case "$1" in
    --pid) pid="${2:-}"; shift 2 ;;
    --log) log="${2:-}"; shift 2 ;;
    --selesai) ok="${2:-}"; shift 2 ;;
    --galat) err="${2:-}"; shift 2 ;;
    --job) job="${2:-}"; shift 2 ;;
    --maks) maks="${2:-}"; shift 2 ;;
    --baris) baris="${2:-}"; shift 2 ;;
    -h|--help) pakai ;;
    *) echo "argumen tidak dikenal: $1"; pakai ;;
  esac
done
case "$maks" in
  *h) m=$(( ${maks%h} * 3600 )) ;; *m) m=$(( ${maks%m} * 60 )) ;; *s) m=${maks%s} ;; *) m=$maks ;;
esac
[[ "$m" =~ ^[0-9]+$ ]] || { echo "--maks tidak sah: $maks"; exit 2; }
if [ -n "$job" ]; then
  d="${JOBS_DIR:-$HOME/work/jobs}/$job"; [ -d "$d" ] || { echo "job $job tidak ada ($d)"; exit 2; }
  log="$d/log"; [ -n "$pid" ] || pid="$(cat "$d/pid" 2>/dev/null)"
fi
[ -n "$pid$log" ] || { echo "beri --pid, --log, atau --job"; exit 2; }
[ -z "$pid" ] && [ -z "$ok" ] && { echo "--log tanpa --pid butuh --selesai RE (kapan dianggap selesai?)"; exit 2; }

ekor() { [ -n "$log" ] && [ -f "$log" ] && tail -n "$baris" "$log"; return 0; }
cocok() { [ -n "$1" ] && [ -n "$log" ] && [ -f "$log" ] && grep -Eq -- "$1" "$log"; }
# Hidup = ada dan bukan zombie (proses selesai yang belum dipungut induknya, mis. latar shell agen).
hidup() { kill -0 "$1" 2>/dev/null || return 1; [ "$(sed 's/.*) //' "/proc/$1/stat" 2>/dev/null | cut -c1)" != Z ]; }
baris_cocok() { grep -Em1 -- "$1" "$log" | cut -c1-200; }
t0=$(date +%s)
while :; do
  dt=$(( $(date +%s) - t0 ))
  if [ -n "$job" ] && [ -f "$d/rc" ]; then
    rc=$(cat "$d/rc"); echo "SELESAI rc=$rc · job $job · $(( $(cat "$d/selesai" 2>/dev/null || date +%s) - $(cat "$d/mulai" 2>/dev/null || echo "$t0") )) dtk"
    ekor; [ "$rc" = 0 ] && exit 0 || exit 1
  fi
  if cocok "$err"; then echo "GALAT · pola '$err' di $log setelah ${dt} dtk tunggu: $(baris_cocok "$err")"; ekor; exit 1; fi
  if cocok "$ok"; then echo "SELESAI · pola '$ok' di $log setelah ${dt} dtk tunggu"; ekor; exit 0; fi
  if [ -n "$pid" ] && ! hidup "$pid"; then
    [ -n "$job" ] && { sleep 1; [ -f "$d/rc" ] && continue; echo "GALAT · job $job mati tanpa rc"; ekor; exit 1; }
    if [ -n "$ok" ] && ! cocok "$ok"; then echo "GALAT · pid $pid berhenti tanpa pola '$ok' di log"; ekor; exit 1; fi
    echo "SELESAI · pid $pid berhenti setelah ${dt} dtk tunggu (kode keluar tidak terbaca dari luar; cek log)"; ekor; exit 0
  fi
  if [ "$dt" -ge "$m" ]; then
    n=""; [ -n "$log" ] && [ -f "$log" ] && n=" · log $(wc -l < "$log") baris"
    echo "MASIH JALAN setelah ${dt} dtk${pid:+ · pid $pid}${n} · panggil lagi perintah yang sama"; ekor; exit 3
  fi
  sleep "$jeda"
done
