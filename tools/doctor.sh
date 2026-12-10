#!/bin/bash
# Periksa alat yang dipakai model untuk melihat, mendengar, dan membangun video.
# Dijalankan sekali saat skill-development baru dipasang di sebuah mesin (atau saat sebuah alat gagal).
# Hasilnya ditulis ke ALAT (bawaan ~/.config/skill-development/alat.md): sesi berikutnya cukup membaca file itu.
#   ./tools/doctor.sh            periksa alat + pemasangan skill; tulis alat.md; exit 1 bila ada alat inti yang kurang
#   ./tools/doctor.sh --fix      PEMASANG, bukan pemeriksa: menjalankan tools/sync.sh (symlink skill, hook SessionStart, rujukan di folder masuk remote) lalu periksa ulang
#   ./tools/doctor.sh --repo     tambah cek pemeliharaan repo (PETA, cookbook, NEGATIF, sumber, font)
#   ./tools/doctor.sh --pc       tambah probe server render lewat ssh (PC_HOST, PC_REPO, PC_PY, PC_EKSPOR_PY, PC_CAPCUT); alat yang belum ada dicetak "PASANG DULU: <perintah>" dan exit 1
#   ./tools/doctor.sh --offline  jangan menyentuh jaringan (lewati `git fetch` status repo dan probe ssh server); tanpa jaringan fetch dilewati diam-diam
# Cadangan server: di macOS (atau dengan --pc), alat indera yang tidak ada di mesin ini tetapi siap di server dicatat
# "siap (<PC_HOST>)" beserta perintah ssh-nya, bukan KURANG. Satu probe ssh (lazy, sekali per jalan) dipakai bersama oleh
# cadangan ini dan bagian --pc, jadi tidak ada dua logika deteksi.
# Boleh digabung (mis. --repo --offline). Folder akun dari CLAUDE_CONFIG_DIR (bawaan ~/.claude).
# Python skrip repo: $MG_PY, lalu python3/python di PATH, lalu ~/work/mg-venv sebagai cadangan terakhir; font lokal: $FONTS_LOKAL (bawaan ~/fonts-lokal).
# Probe Remotion yang nyata (bundle + still) sengaja tidak ada: butuh node_modules dan unduhan Chrome (±100 MB); alat ini hanya memeriksa node >= 18 dan npx.
REPO="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"; DEST="$CFG/skills"
ALAT="${SD_ALAT:-${XDG_CONFIG_HOME:-$HOME/.config}/skill-development/alat.md}"
fail=0; warn=0; baris=()
bad()  { echo "KURANG $*"; fail=1; }
note() { echo "AWAS   $*"; warn=1; }
ok()   { echo "OK     $*"; }
catat() { baris+=("| $1 | $2 | $3 |"); }   # kemampuan | status | cara pakai / cara pasang

mode=""; offline=0; fix=0; pc=0
for a in "$@"; do case "$a" in --fix) fix=1 ;; --repo) mode="--repo" ;; --offline) offline=1 ;; --pc) pc=1 ;; esac; done
if [ "$fix" = 1 ]; then "$REPO/tools/sync.sh" || exit 1; echo; exec "$0" ${mode:+"$mode"} $([ "$offline" = 1 ] && echo --offline) $([ "$pc" = 1 ] && echo --pc); fi

echo "== Alat (indera model dan alat bangun) =="

# Python yang dipakai skrip repo: cari satu yang punya Playwright + PIL + numpy.
PY=""
for c in "${MG_PY:-}" python3 python /usr/bin/python3 "$HOME/work/mg-venv/bin/python"; do
  [ -n "$c" ] && command -v "$c" >/dev/null 2>&1 || continue
  "$c" -c 'import numpy, PIL, playwright' >/dev/null 2>&1 && { PY="$c"; break; }
done
punya() { [ -n "$PY" ] && "$PY" -c "import $1" >/dev/null 2>&1; }
bin_di() { command -v "$1" 2>/dev/null || { [ -n "$PY" ] && ls "$(dirname "$PY")/$1" 2>/dev/null; }; }

# Server render (PC): kerja berat (render, demucs, whisper, earshot) jalan di sana. Perintah selalu memuat jalur repo dan venv yang benar.
PC_HOST="${PC_HOST:-pc-server}"; PC_REPO="${PC_REPO:-\$HOME/work/skill-development}"; PC_PY="${PC_PY:-\$HOME/work/mg-venv/bin/python}"
pcsh() { ssh -o ConnectTimeout=8 -o BatchMode=yes "$PC_HOST" "$1" 2>/dev/null; }
pcjalan() { echo "ssh $PC_HOST 'cd $PC_REPO && $PC_PY claude/motion-graphic/$1'"; }
# Satu probe ssh, dijalankan saat pertama dibutuhkan (hanya di macOS atau dengan --pc; tidak dengan --offline).
# Token: JALAN REPO PY EARSHOT CHROMIUM FFMPEG FFPROBE m:<modul>. Chromium harus benar-benar bisa DIJALANKAN (bukan hanya
# modul terimpor): cache browser di drive noexec (mis. symlink ~/.cache/ms-playwright ke NTFS) membuat alat visual gagal diam-diam (10 Des 2026).
PC_MODUL="numpy PIL playwright earshot faster_whisper soundfile scipy jsonschema cv2 pyloudnorm demucs"
pc_cek=0; pc_ada=""
pc_punya() {
  if [ "$pc_cek" = 0 ]; then
    pc_cek=1
    if [ "$offline" = 0 ] && { [ "$pc" = 1 ] || [ "$(uname)" = Darwin ]; } && command -v ssh >/dev/null 2>&1; then
      pc_ada=" $(pcsh "echo JALAN; test -d $PC_REPO/claude/motion-graphic && echo REPO
        command -v ffmpeg >/dev/null && echo FFMPEG; command -v ffprobe >/dev/null && echo FFPROBE
        if test -x $PC_PY; then echo PY; test -x \$(dirname $PC_PY)/earshot && echo EARSHOT
          for m in $PC_MODUL; do $PC_PY -c \"import \$m\" 2>/dev/null && echo m:\$m; done
          $PC_PY -c 'from playwright.sync_api import sync_playwright as s; p = s().start(); p.chromium.launch().close(); p.stop()' >/dev/null 2>&1 && echo CHROMIUM
        fi" | tr '\n' ' ') "
    fi
  fi
  case "$pc_ada" in *" $1 "*) return 0 ;; esac
  return 1
}

# 1. Render frame (melihat hasil sendiri): board.py, lihat.py, jelajah_gaya.py
if [ -n "$PY" ] && "$PY" -c 'from playwright.sync_api import sync_playwright as s
with s() as p: p.chromium.launch().close()' >/dev/null 2>&1; then
  ok "render frame: $PY (Playwright + Chromium)"
  catat "Render frame, lihat per lapis" "siap" "\`$PY claude/motion-graphic/scripts/lihat.py\`, \`scripts/storyboard/board.py\`"
elif [ -n "$PY" ]; then
  bad "render frame: Playwright ada, Chromium belum ($PY -m playwright install chromium)"
  catat "Render frame, lihat per lapis" "KURANG" "\`$PY -m playwright install chromium\`"
elif pc_punya CHROMIUM && pc_punya m:numpy && pc_punya m:PIL; then
  ok "render frame: tidak ada di mesin ini; siap di $PC_HOST ($PC_PY, Chromium jalan)"
  catat "Render frame, lihat per lapis" "siap ($PC_HOST)" "\`$(pcjalan scripts/lihat.py)\`, \`scripts/storyboard/board.py\`"
else
  bad "render frame: tidak ada Python dengan numpy + PIL + playwright (python3 -m venv <venv> && <venv>/bin/pip install numpy pillow playwright && <venv>/bin/python -m playwright install chromium; lalu MG_PY=<venv>/bin/python)"
  catat "Render frame, lihat per lapis" "KURANG" "buat venv dengan numpy, pillow, playwright; lalu \`playwright install chromium\`"
fi

# 2. Pemecah video (membedah frame visual)
if command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; then
  ok "pemecah video: ffmpeg + ffprobe"
  catat "Pecah video jadi frame" "siap" "\`ffmpeg\`, \`ffprobe\`; \`scripts/ref_spec.py <video>\` mengekstrak still per adegan"
else bad "pemecah video: ffmpeg/ffprobe tidak ada (sudo apt install ffmpeg / brew install ffmpeg)"
  catat "Pecah video jadi frame" "KURANG" "pasang ffmpeg"; fi

# 3. Analisa gerak (membedah frame pergerakan)
if [ -n "$PY" ] && command -v ffmpeg >/dev/null; then
  extra=""; punya cv2 && extra=" + OpenCV"
  ok "analisa gerak: ref_spec.py, banding.py ($PY$extra)"
  catat "Analisa gerak dan ukuran frame" "siap" "\`$PY claude/motion-graphic/scripts/ref_spec.py <video atau folder>\`; frame rapat: \`ffmpeg -i v.mp4 -vf fps=10 f_%04d.jpg\`"
elif pc_punya m:numpy && pc_punya m:PIL && pc_punya FFMPEG; then
  ok "analisa gerak: tidak ada di mesin ini; siap di $PC_HOST ($PC_PY + ffmpeg)"
  catat "Analisa gerak dan ukuran frame" "siap ($PC_HOST)" "\`$(pcjalan scripts/ref_spec.py) <video atau folder>\`, \`scripts/juri/frame_audit.py\`"
else bad "analisa gerak: butuh Python di atas + ffmpeg"
  catat "Analisa gerak dan ukuran frame" "KURANG" "lengkapi butir 1 dan 2"; fi

# 4. Dengar (audio: musik, SFX, level, ritme)
E="$(bin_di earshot)"
if [ -n "$E" ]; then ok "dengar: earshot ($E)"
  catat "Dengar audio (musik, SFX, level, sinkron)" "siap" "\`${PY:-python3} claude/motion-graphic/scripts/audio/earshot_aman.py describe / timeline / compare <file>\` (pembungkus earshot: gerbang disk + batas proses; \`$E --help\`)"
elif pc_punya EARSHOT; then ok "dengar: tidak ada di mesin ini; earshot siap di $PC_HOST"
  catat "Dengar audio (musik, SFX, level, sinkron)" "siap ($PC_HOST)" "\`$(pcjalan scripts/audio/earshot_aman.py) describe|timeline|compare <file>\`"
else bad "dengar: earshot tidak terpasang (pip install earshot di venv yang sama)"
  catat "Dengar audio (musik, SFX, level, sinkron)" "KURANG" "pasang earshot"; fi

# 5. Transkrip (narasi kata per kata)
T=""
if punya faster_whisper; then T="modul Python faster_whisper di $PY"
elif W="$(bin_di whisper-cli)" && [ -n "$W" ]; then T="$W"
elif W="$(bin_di whisper)" && [ -n "$W" ]; then T="$W"
elif pc_punya m:faster_whisper; then T="faster_whisper di $PC_HOST ($PC_PY; via ssh)"; fi
if [ -n "$T" ]; then ok "transkrip: $T"
  catat "Transkrip narasi" "siap" "$T; simpan kata + stempel waktu (words.json)"
else bad "transkrip: tidak ada Whisper (pip install faster-whisper di venv yang sama)"
  catat "Transkrip narasi" "KURANG" "pasang faster-whisper"; fi

# 6. Remotion (membangun dan merender video)
if command -v node >/dev/null && command -v npx >/dev/null; then
  nv="$(node -v 2>/dev/null)"; mj="${nv#v}"; mj="${mj%%.*}"
  if [ "${mj:-0}" -ge 18 ]; then ok "Remotion: node $nv + npx (toolkit: claude/motion-graphic/toolkit/mulai.sh)"
    catat "Bangun dan render video (Remotion)" "siap" "\`claude/motion-graphic/toolkit/mulai.sh\`, \`scripts/juri/render.sh <proyek> draft\`"
  else bad "Remotion: node $nv terlalu lama (butuh ≥ 18)"; catat "Bangun dan render video (Remotion)" "KURANG" "pasang Node ≥ 18"; fi
  [ "${mj:-0}" -ge 22 ] || note "node $nv: events_export.js dan lint tl_dump.js (puppeteer-core) butuh node ≥ 22.12; keduanya mencetak PASANG DULU dengan versi node"
else bad "Remotion: node/npx tidak ada (pasang Node ≥ 18)"
  catat "Bangun dan render video (Remotion)" "KURANG" "pasang Node ≥ 18"; fi
nrem=$(ls -d "$DEST"/remotion-*/ 2>/dev/null | wc -l | tr -d ' ')
[ "$nrem" -ge 5 ] && ok "skill Remotion: $nrem" || note "skill Remotion resmi belum terpasang di akun ini ($nrem)"

# 7. macOS: skrip shell repo ditulis untuk Linux; kerja berat di Mac lewat tools/mac-guard (alat GNU, shim setsid, bash 5, penjaga memori)
if [ "$(uname)" = Darwin ]; then
  kurang=""; for t in coreutils/libexec/gnubin/timeout findutils/libexec/gnubin/find; do [ -e "/opt/homebrew/opt/$t" ] || kurang="$kurang ${t%%/*}"; done
  [ -x /opt/homebrew/bin/flock ] || kurang="$kurang flock"; [ -x /opt/homebrew/bin/bash ] || kurang="$kurang bash"
  if [ -z "$kurang" ]; then ok "macOS: alat GNU + bash 5 ada; kerja berat lewat tools/mac-guard/mac_guard.py run -- <cmd>"
    catat "macOS: render tanpa crash memori" "siap" "\`tools/mac-guard/mac_guard.py run -- <cmd>\` (juga \`preflight\`, \`status\`, \`eval \"\$(tools/mac-guard/mac_guard.py env)\"\`)"
  else bad "macOS: render.sh dan bench.sh butuh: brew install$kurang"; catat "macOS: render tanpa crash memori" "KURANG" "brew install$kurang"; fi
fi

# Validasi spec (edl.json, cues.json, preset pustaka): jsonschema wajib; tanpa itu roughcut.py, pustaka/indeks.py,
# dan alat/ekspor keluar 2 "PASANG DULU" (bukan melewati validasi)
if [ -n "$PY" ]; then
  if punya jsonschema; then ok "validasi spec: jsonschema ($PY)"; catat "Validasi spec JSON (edl, cues, pustaka)" "siap" "\`$PY claude/motion-graphic/pustaka/indeks.py cek\`"
  else bad "validasi spec: jsonschema tidak ada. PASANG DULU: $PY -m pip install jsonschema"; catat "Validasi spec JSON (edl, cues, pustaka)" "KURANG" "\`$PY -m pip install jsonschema\`"; fi
fi

# Alat tambahan (tidak menghentikan apa pun)
if punya soundfile; then ok "ukur audio: numpy + soundfile"; catat "Ukur audio (level, potongan VO)" "siap" "\`$PY claude/motion-graphic/scripts/audio/…\`"
elif pc_punya m:soundfile; then ok "ukur audio: tidak ada di mesin ini; siap di $PC_HOST"; catat "Ukur audio (level, potongan VO)" "siap ($PC_HOST)" "\`$(pcjalan scripts/gerbang/g01_g10_audio.py)\`, \`scripts/audio/…\`"
else note "ukur audio: soundfile tidak ada (pip install soundfile)"; catat "Ukur audio (level, potongan VO)" "belum" "pip install soundfile"; fi
D="$(bin_di demucs)"
if [ -n "$D" ]; then ok "pisah stem: demucs"; catat "Pisah stem musik" "siap" "\`$D\`"
elif pc_punya m:demucs; then ok "pisah stem: tidak ada di mesin ini; demucs siap di $PC_HOST"; catat "Pisah stem musik" "siap ($PC_HOST)" "\`ssh $PC_HOST '$PC_PY -m demucs …'\`"
else note "demucs tidak terpasang (pasang saat tugas audio)"; catat "Pisah stem musik" "belum" "pip install demucs"; fi
command -v tesseract >/dev/null && { ok "baca teks di frame: tesseract"; catat "Baca teks di frame (OCR)" "siap" "\`tesseract\`, \`scripts/juri/teks_cek.py\`"; } || { note "tesseract tidak terpasang (sudo apt install tesseract-ocr)"; catat "Baca teks di frame (OCR)" "belum" "pasang tesseract-ocr"; }
# Pustaka SFX kurasi: SFXIrfan ikut repo (Asset/musik, md5 di guide/sfx/pustaka.md5.json); Kenyset/Epidemic opsional lewat
# MG_SFX_PUSTAKA. Katalog proyek yang tidak terlacak ke pustaka dicetak PERINGATAN KERAS oleh katalog_sfx.py.
PS_OUT="$(python3 "$REPO/claude/motion-graphic/scripts/audio/pustaka_sfx.py" status 2>&1)"; PS_RC=$?
PS_RING="$(echo "$PS_OUT" | grep -E 'berkas audio|md5 cocok|TIDAK ADA' | sed 's/^ *//' | tr '\n' ';' | sed 's/;$//')"
if [ "$PS_RC" = 0 ]; then ok "pustaka SFX kurasi: $PS_RING"
  catat "Pustaka SFX kurasi" "siap" "\`python3 claude/motion-graphic/scripts/audio/pustaka_sfx.py status\`; tambahan: MG_SFX_PUSTAKA=<folder>[:<folder>]"
else note "pustaka SFX kurasi kosong, hilang, atau md5 beda: $PS_RING (git pull untuk Asset/musik; pustaka tambahan lewat MG_SFX_PUSTAKA)"
  catat "Pustaka SFX kurasi" "KURANG" "git pull (Asset/musik) lalu \`pustaka_sfx.py status\`"; fi
FL="${FONTS_LOKAL:-$HOME/fonts-lokal}"
[ -d "$FL" ] && ok "font lokal berlisensi ada ($FL)" || note "folder font lokal ($FL; atur FONTS_LOKAL) tidak ada: font berlisensi diganti padanan (fonts/README.md §B)"

RP="${RENDER_PROFILE:-$HOME/work/render-profile.json}"
if [ -f "$RP" ] && "${PY:-python3}" -c 'import json,socket,sys;sys.exit(json.load(open(sys.argv[1])).get("host")!=socket.gethostname())' "$RP" 2>/dev/null; then
  ok "profil render mesin ini ada ($RP)"
elif command -v npx >/dev/null; then
  note "mesin ini belum dibenchmark: jalankan tools/bench-render/bench.sh sekali sebelum render pertama (menulis $RP)"
fi

# Bagian --pc: daftar lengkap dari probe yang sama + cek tambahan (node, skrip aktif, alat/ekspor).
if [ "$pc" = 1 ]; then
  echo; echo "== Server render ($PC_HOST) =="
  if [ "$offline" = 1 ]; then
    note "server render: --offline, probe ssh $PC_HOST dilewati"
  elif ! pc_punya JALAN; then
    bad "server render: $PC_HOST tidak terjangkau. PASANG DULU: pastikan ssh $PC_HOST berjalan (kunci, jaringan)"
    catat "Server render" "KURANG" "ssh $PC_HOST tidak terjangkau"
  else
    ok "server render: $PC_HOST terjangkau"
    pc_punya REPO && ok "repo di server: $PC_REPO" \
      || { bad "repo di server tidak ada. PASANG DULU: ssh $PC_HOST 'git clone <url repo> $PC_REPO'"; catat "Repo di server" "KURANG" "git clone ke $PC_REPO"; }
    if pc_punya PY; then
      ok "venv server: $PC_PY"
      # cv2: frame_statis, keterbacaan_hp, g12 (_indera_umum.py); pyloudnorm: mix_cues.py (temuan B2 F005 putaran 2)
      for pair in numpy:numpy PIL:pillow playwright:playwright earshot:earshot faster_whisper:faster-whisper soundfile:soundfile scipy:scipy jsonschema:jsonschema cv2:opencv-python-headless pyloudnorm:pyloudnorm; do
        m="${pair%%:*}"; p="${pair##*:}"
        if pc_punya "m:$m"; then ok "server: modul $m"
        else bad "server: modul $m tidak ada. PASANG DULU: ssh $PC_HOST '$PC_PY -m pip install $p'"; catat "Modul $m di server" "KURANG" "ssh $PC_HOST '$PC_PY -m pip install $p'"; fi
      done
      pc_punya EARSHOT && catat "Dengar audio (earshot di server)" "siap" "\`$(pcjalan scripts/audio/earshot_aman.py) compare|critique|timeline <file>\`" \
        || { bad "server: perintah earshot tidak ada. PASANG DULU: ssh $PC_HOST '$PC_PY -m pip install earshot'"; catat "Dengar audio (earshot di server)" "KURANG" "pip install earshot di venv server"; }
    else bad "venv server tidak ada ($PC_PY). PASANG DULU: ssh $PC_HOST 'python3 -m venv ~/work/mg-venv && ~/work/mg-venv/bin/pip install numpy pillow scipy soundfile playwright earshot faster-whisper jsonschema opencv-python-headless pyloudnorm'"
      catat "Venv server" "KURANG" "buat venv di server"; fi
    if pc_punya CHROMIUM; then ok "server: Chromium bisa dijalankan (Playwright)"
    else bad "server: Chromium tidak bisa dijalankan. PASANG DULU: ssh $PC_HOST '$PC_PY -m playwright install chromium' (bila cache ada di drive noexec: set PLAYWRIGHT_BROWSERS_PATH ke folder di disk ext4, mis. ~/work/.pw-exec)"
      catat "Chromium di server" "KURANG" "playwright install chromium / PLAYWRIGHT_BROWSERS_PATH ke disk yang bisa exec"; fi
    # node >= 22: puppeteer-core (adaptor/hyperframes/events_export.js, lint/tl_dump.js) butuh node >= 22.12. PATH ssh
    # non-interaktif bisa jatuh ke node sistem lama (v18): PC_NODE menunjuk node yang dipakai pipeline.
    PC_NODE="${PC_NODE:-node}"
    nv="$(pcsh "$PC_NODE --version")"
    if [ -n "$nv" ] && [ "$(echo "$nv" | sed 's/^v//; s/\..*//')" -ge 22 ] 2>/dev/null; then ok "server: node $nv (>= 22, puppeteer-core)"
    else alt="$(pcsh '$HOME/.local/bin/node --version')"
      bad "server: node ${nv:-tidak ada} di PATH ssh (< 22). PASANG DULU: node >= 22.12 untuk puppeteer-core (events_export.js, tl_dump.js)${alt:+; node $alt ada di ~/.local/bin: jalankan pipeline dengan PATH=\$HOME/.local/bin:\$PATH atau set PC_NODE=~/.local/bin/node}"
      catat "node >= 22 di server" "KURANG" "node >= 22.12 (puppeteer-core); set PATH/PC_NODE"; fi
    for b in ffmpeg ffprobe; do pc_punya "$(echo "$b" | tr a-z A-Z)" && ok "server: $b" || { bad "server: $b tidak ada. PASANG DULU: ssh $PC_HOST 'sudo apt install ffmpeg'"; catat "$b di server" "KURANG" "apt install ffmpeg"; }; done
    # Skrip aktif v3 (indera, meteran, rough cut, pustaka, ekspor), relatif ke claude/motion-graphic di repo server.
    # Skrip lama yang sudah diganti (audio/mix_check.py, gate/sfx_density.py -> G1-G12, references/audio-editor.md) tidak diperiksa.
    for f in scripts/juri/frame_audit.py scripts/audio/earshot_aman.py scripts/gerbang/g01_g10_audio.py scripts/gerbang/serah_gate.py \
             scripts/gerbang/frame_statis.py scripts/gerbang/keterbacaan_hp.py scripts/audio/turunkan_cue.py scripts/audio/mix_cues.py \
             scripts/audio/katalog_sfx.py scripts/roughcut/roughcut.py pustaka/indeks.py alat/ekspor/ke_otio.py alat/ekspor/ke_capcut.py \
             alat/ekspor/ke_ae_jsx.py alat/ekspor/cek_pratinjau.py scripts/gerbang/gerak_sfx.py scripts/gerbang/sambung_sfx.py \
             adaptor/hyperframes/events_klip.py scripts/gerbang/jeda_mati.py scripts/audio/pustaka_sfx.py; do
      if pcsh "test -f $PC_REPO/claude/motion-graphic/$f"; then ok "server: $f"; catat "$f di server" "siap" "\`$(pcjalan $f)\`"
      else bad "server: $f tidak ada. PASANG DULU: ssh $PC_HOST 'cd $PC_REPO && git pull' (atau pcrun --sync <worktree>/claude/motion-graphic)"; catat "$f di server" "KURANG" "git pull di $PC_REPO atau pcrun --sync"; fi
    done
    # alat/ekspor memakai Python sendiri ($PC_EKSPOR_PY, bawaan = $PC_PY) dengan OpenTimelineIO + adapter; capcut-cli di $PC_CAPCUT
    PC_EKSPOR_PY="${PC_EKSPOR_PY:-$PC_PY}"; PC_CAPCUT="${PC_CAPCUT:-\$HOME/.local/share/capcut-cli/dist/index.js}"
    if pcsh "$PC_EKSPOR_PY -c 'import opentimelineio, jsonschema, numpy, soundfile'"; then ok "server: alat/ekspor ($PC_EKSPOR_PY: opentimelineio + jsonschema)"
    else note "server: alat/ekspor belum siap di $PC_EKSPOR_PY. PASANG DULU (saat ekspor ke CapCut/Premiere/AE dibutuhkan): ssh $PC_HOST '$PC_EKSPOR_PY -m pip install opentimelineio otio-fcp-adapter otio-cmx3600-adapter jsonschema numpy soundfile' (atau set PC_EKSPOR_PY)"
      catat "alat/ekspor di server" "belum" "pip install opentimelineio otio-fcp-adapter otio-cmx3600-adapter jsonschema numpy soundfile"; fi
    pcsh "test -f $PC_CAPCUT" && ok "server: capcut-cli ($PC_CAPCUT)" \
      || { note "server: capcut-cli tidak ada di $PC_CAPCUT. PASANG DULU (untuk alat/ekspor/ke_capcut.py): lihat claude/motion-graphic/alat/ekspor/README.md, atau set PC_CAPCUT / CAPCUT_CLI"; catat "capcut-cli di server" "belum" "alat/ekspor/README.md"; }
  fi
fi

echo; echo "== Pemasangan skill =="
echo "Akun Claude Code: $CFG"
# Status repo butuh jaringan: opsional. --offline atau fetch gagal/lama = lewati diam-diam (bukan temuan).
if [ "$offline" = 0 ] && timeout 10 git -C "$REPO" fetch -q origin main >/dev/null 2>&1; then
  behind=$(git -C "$REPO" rev-list --count HEAD..origin/main)
  [ "$behind" -eq 0 ] && ok "repo terbaru" || note "repo tertinggal $behind commit dari origin/main (git pull)"
fi
sk=0
for d in "$REPO"/claude/*/; do n=$(basename "$d")
  if [ -L "$DEST/$n" ] && [ "$(readlink "$DEST/$n")" = "${d%/}" ]; then :
  elif [ -e "$DEST/$n" ]; then note "skill $n terpasang sebagai salinan, bukan symlink ke repo (membeku)"; sk=1
  else note "skill $n tidak terpasang"; sk=1; fi
done
[ "$sk" -eq 0 ] && ok "skill claude/* terpasang sebagai symlink" || echo "       (./tools/doctor.sh --fix memasangnya; atau baca SKILL.md langsung dari repo)"

if [ "$mode" = "--repo" ]; then
  echo; echo "== Pemeliharaan repo =="
  python3 "$REPO/tools/peta.py" --check >/dev/null 2>&1 && ok "PETA.md terbaru" || bad "PETA.md basi (python3 tools/peta.py)"
  python3 "$REPO/tools/cookbook.py" cek >/dev/null 2>&1 && ok "cookbook valid" || bad "cookbook tidak valid (python3 tools/cookbook.py cek)"
  python3 "$REPO/tools/sync_lantai.py" --check >/dev/null 2>&1 && ok "MIGRASI-LANTAI.md memetakan semua ID" || bad "ID LANTAI tidak cocok (python3 tools/sync_lantai.py)"
  python3 "$REPO/tools/sync_negatif.py" --check >/dev/null 2>&1 && ok "daftar NEGATIF sama di _bersama dan SKILL.md" || bad "daftar NEGATIF beda (python3 tools/sync_negatif.py --tulis)"
  python3 "$REPO/tools/sumber_cek.py" >/dev/null 2>&1 && ok "file instruksi tanpa tanda sumber" || bad "tanda sumber di file instruksi (python3 tools/sumber_cek.py)"
  nf=$(ls "$REPO"/claude/motion-graphic/fonts/*/*.woff2 2>/dev/null | wc -l | tr -d ' ')
  [ "$nf" -ge 200 ] && ok "font repo: $nf file" || bad "folder font repo tidak lengkap ($nf file)"
  for d in "$REPO"/archive/*/; do n=$(basename "$d"); [ "$n" = riwayat ] && continue
    [ -e "$DEST/$n" ] && bad "skill arsip masih aktif: $n"; done
fi

mkdir -p "$(dirname "$ALAT")" 2>/dev/null && {
  echo "# Alat skill-development di mesin ini"
  echo
  echo "Ditulis \`tools/doctor.sh\` pada $(date +%F) di $(hostname). Baca ini di awal kerja; jalankan ulang doctor hanya bila sebuah alat gagal atau baris berstatus KURANG."
  echo
  echo "Python skrip repo: \`${PY:-belum ada}\`"
  echo
  echo "| Kemampuan | Status | Cara pakai / cara pasang |"
  echo "|---|---|---|"
  printf '%s\n' "${baris[@]}"
} > "$ALAT" 2>/dev/null && echo && echo "Daftar alat ditulis ke $ALAT"

echo
if [ "$fail" -ne 0 ]; then
  echo "Ada alat inti yang KURANG. Pasang dengan perintah di atas (atau sebut ke pemilik mesin) sebelum menganalisis atau merender."
  exit 1
fi
[ "$warn" -ne 0 ] && echo "Siap, dengan catatan AWAS di atas." || echo "Siap."
