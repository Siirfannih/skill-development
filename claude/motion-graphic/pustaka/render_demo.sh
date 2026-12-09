#!/bin/bash
# render_demo.sh <preset-id> [<folder-adaptor>] [<variabel.json>]
# Render demo preset HyperFrames + strip + events.json. JALANKAN DI PC (render berat; Mac dilarang render).
#   <folder-adaptor>  bawaan pustaka/hyperframes/<preset-id>
#   <variabel.json>   nilai variabel demo; ditulis sebagai default di SALINAN index.html supaya render DAN
#                     events_export memakai nilai yang sama (events_export membaca default komposisi).
# Env: KELUAR (folder hasil, bawaan pustaka/demo), FPS (bawaan 24 = REF-SPEC Tuntunly, D b),
#      HF_CLI (plugin-cli.mjs), PUPPETEER_MODULE, CHROME (untuk events_export.js).
# Hasil: <id>.mp4 (960 px, tanpa audio), <id>-strip.jpg (8 fps, label waktu), <id>.events.json.
# Keluar 2 bila alat tidak ada (PASANG DULU), 1 bila lint/render/ekspor gagal.
set -euo pipefail
[ $# -ge 1 ] || { echo "pakai: $0 <preset-id> [<folder-adaptor>] [<variabel.json>]"; exit 2; }
ID=$1
AKAR="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${2:-$AKAR/pustaka/hyperframes/$ID}"; SRC="$(cd "$SRC" && pwd)"
VARS="${3:-}"; [ -n "$VARS" ] && VARS="$(cd "$(dirname "$VARS")" && pwd)/$(basename "$VARS")"
FPS="${FPS:-24}"
KELUAR="${KELUAR:-$AKAR/pustaka/demo}"; mkdir -p "$KELUAR"; KELUAR="$(cd "$KELUAR" && pwd)"
HF="${HF_CLI:-$HOME/.claude/skills/hyperframes/scripts/plugin-cli.mjs}"
for a in node ffmpeg ffprobe python3; do command -v $a >/dev/null || { echo "PASANG DULU: $a"; exit 2; }; done
[ -f "$HF" ] || { echo "PASANG DULU: skill hyperframes (set HF_CLI=<.../plugin-cli.mjs>)"; exit 2; }
[ -f "$SRC/index.html" ] || { echo "tidak ada $SRC/index.html"; exit 1; }
if [ -z "${PUPPETEER_MODULE:-}" ]; then PUPPETEER_MODULE=$(ls -d "$HOME"/.npm/_npx/*/node_modules/puppeteer-core 2>/dev/null | head -1 || true); fi
[ -n "$PUPPETEER_MODULE" ] || { echo "PASANG DULU: npm i -g puppeteer-core (atau set PUPPETEER_MODULE)"; exit 2; }
export PUPPETEER_MODULE

KERJA="$(mktemp -d)/$ID"; mkdir -p "$KERJA"; cp -r "$SRC/." "$KERJA/"
rm -f "$KERJA"/demo-*.json
if [ -n "$VARS" ]; then
  python3 - "$KERJA/index.html" "$VARS" <<'PY'
import html, json, re, sys
p, v = sys.argv[1], json.load(open(sys.argv[2]))
s = open(p, encoding="utf-8").read()
m = re.search(r"data-composition-variables='(.*?)'", s, re.S)
if not m: sys.exit("index.html tanpa data-composition-variables")
dek = json.loads(html.unescape(m.group(1)))
ids = {d["id"] for d in dek}
asing = set(v) - ids
if asing: sys.exit("variabel tidak dikenal: %s" % sorted(asing))
for d in dek:
    if d["id"] in v: d["default"] = v[d["id"]]
baru = json.dumps(dek, ensure_ascii=False).replace("'", "&#39;")
open(p, "w", encoding="utf-8").write(s[:m.start(1)] + baru + s[m.end(1):])
print("variabel demo:", json.dumps(v, ensure_ascii=False))
PY
fi
bash "$AKAR/adaptor/hyperframes/pasang.sh" "$KERJA"
cd "$KERJA"
echo "== lint"; node "$HF" lint
echo "== render fps=$FPS"; node "$HF" render . --fps "$FPS" --quality standard -o "$KERJA/penuh.mp4" --quiet
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration -of compact penuh.mp4
ffmpeg -y -v error -i penuh.mp4 -vf scale=960:-2 -c:v libx264 -crf 26 -pix_fmt yuv420p -an "$KELUAR/$ID.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 penuh.mp4)
N=$(python3 -c "import math;print(max(1,math.ceil(float('$DUR')*8)))"); BARIS=$(( (N + 7) / 8 ))
ffmpeg -y -v error -i penuh.mp4 -vf "setpts=PTS-STARTPTS,fps=8,scale=320:-2,drawtext=text='%{pts\\:flt}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6,tile=8x$BARIS:padding=2:color=black" -frames:v 1 -update 1 "$KELUAR/$ID-strip.jpg"
echo "== events_export"
node lib/mg/events_export.js index.html --fps "$FPS" --out "$KELUAR/$ID.events.json"
python3 -c "import json;e=json.load(open('$KELUAR/$ID.events.json'));print('events:',[(x['kelas'],x['frame'],x.get('wajib_bunyi')) for x in e['events']]);print('catatan:',e.get('catatan_ekspor'))"
md5sum "$KELUAR/$ID.mp4"
echo "SELESAI $ID -> $KELUAR"
