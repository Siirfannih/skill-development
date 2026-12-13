#!/bin/bash
# Pasang skill aktif dari repo ke akun Claude Code sebagai SYMLINK, supaya selalu ikut `git pull`
# (salinan membeku di versi lama dan tidak ikut pull). Ini PEMASANG: mengubah <config>/skills, settings.json, dan CLAUDE.md folder masuk remote.
#
#   ./tools/sync.sh                                   # akun default (~/.claude)
#   CLAUDE_CONFIG_DIR=~/.claude-2 ./tools/sync.sh     # akun lain
#   ./tools/sync.sh --codex                           # sekaligus pasang ke ~/.codex/skills (atau CODEX=1); bawaan: tidak
#   ./tools/sync.sh --gemini                          # sekaligus pasang ke ~/.gemini/config/skills (atau GEMINI=1); bawaan: tidak
#
# Yang dilakukan:
#   1. claude/*                          -> <config>/skills/<nama>  (symlink)
#      claude/*                          -> ~/.codex/skills/<nama> (symlink) HANYA dengan --codex / CODEX=1
#      claude/* + gemini/*               -> ~/.gemini/config/skills/<nama> (symlink) HANYA dengan --gemini / GEMINI=1,
#                                           plus rujukan ke GEMINI.md repo ini di ~/.gemini/GEMINI.md
#   2. external/remotion-skills/skills/* -> <config>/skills/<nama>  (skill Remotion resmi, symlink)
#   3. skill di archive/                 -> dicabut dari <config>/skills
#   4. hook SessionStart: git pull repo ini setiap sesi baru
# Folder lama yang bukan symlink dipindah ke <config>/skills-backup/<waktu>/ (tidak dihapus).
# Skill dari pustaka akun claude.ai (<config>/skills/synced/...) TIDAK bisa diatur dari sini:
# hapus/perbarui di claude.ai > Settings > Skills.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"; DEST="$CFG/skills"
BK="$CFG/skills-backup/$(date +%Y%m%d-%H%M%S)"
CODEX="${CODEX:-0}"; GEMINI="${GEMINI:-0}"
for a in "$@"; do [ "$a" = "--codex" ] && CODEX=1; [ "$a" = "--gemini" ] && GEMINI=1; done
CODEX_CFG="${CODEX_CONFIG_DIR:-$HOME/.codex}"; CODEX_DEST="$CODEX_CFG/skills"
CODEX_BK="$CODEX_CFG/skills-backup/$(date +%Y%m%d-%H%M%S)"
GEMINI_CFG="${GEMINI_CONFIG_DIR:-$HOME/.gemini}"; GEMINI_DEST="$GEMINI_CFG/config/skills"
GEMINI_BK="$GEMINI_CFG/config/skills-backup/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$DEST"
git -C "$REPO" submodule update --init -q external/remotion-skills external/earshot || echo "PERINGATAN: submodule gagal di-init"

link() { local src="${1%/}" n; n="$(basename "$src")"
  if [ -e "$DEST/$n" ] && [ ! -L "$DEST/$n" ]; then mkdir -p "$BK"; mv "$DEST/$n" "$BK/"; fi
  ln -sfn "$src" "$DEST/$n"; echo "symlink  $n"; }

for d in "$REPO"/claude/*/; do link "$d"; done
for d in "$REPO"/external/remotion-skills/skills/*/; do [ -f "$d/SKILL.md" ] && link "$d"; done
for d in "$REPO"/archive/*/; do n=$(basename "$d")
  [ "$n" = riwayat ] && continue   # arsip riwayat bukan skill
  if [ -e "$DEST/$n" ] || [ -L "$DEST/$n" ]; then mkdir -p "$BK"; mv "$DEST/$n" "$BK/"; echo "dicabut  $n"; fi; done

# Codex (opsional). Salinan lama dipindah, bukan dihapus; skill bawaan/plugin lain tidak disentuh.
if [ "$CODEX" = 1 ]; then
mkdir -p "$CODEX_DEST"
for d in "$REPO"/claude/*/; do
  n="$(basename "$d")"; src="${d%/}"
  if [ -e "$CODEX_DEST/$n" ] && [ ! -L "$CODEX_DEST/$n" ]; then
    mkdir -p "$CODEX_BK"; mv "$CODEX_DEST/$n" "$CODEX_BK/"
  fi
  ln -sfn "$src" "$CODEX_DEST/$n"; echo "symlink Codex  $n"
done
for d in "$REPO"/archive/*/; do n="$(basename "$d")"
  [ "$n" = riwayat ] && continue
  if [ -e "$CODEX_DEST/$n" ] || [ -L "$CODEX_DEST/$n" ]; then
    mkdir -p "$CODEX_BK"; mv "$CODEX_DEST/$n" "$CODEX_BK/"; echo "dicabut Codex  $n"
  fi
done
fi

# Gemini / Antigravity (opsional). Sama seperti Codex, ditambah skill khusus Gemini di gemini/*.
# gemini/* sengaja TIDAK dipasang ke Claude atau Codex.
if [ "$GEMINI" = 1 ]; then
mkdir -p "$GEMINI_DEST"
for d in "$REPO"/claude/*/ "$REPO"/gemini/*/; do
  [ -d "$d" ] || continue
  n="$(basename "$d")"; src="${d%/}"
  if [ -e "$GEMINI_DEST/$n" ] && [ ! -L "$GEMINI_DEST/$n" ]; then
    mkdir -p "$GEMINI_BK"; mv "$GEMINI_DEST/$n" "$GEMINI_BK/"
  fi
  ln -sfn "$src" "$GEMINI_DEST/$n"; echo "symlink Gemini $n"
done
for d in "$REPO"/archive/*/; do n="$(basename "$d")"
  [ "$n" = riwayat ] && continue
  if [ -e "$GEMINI_DEST/$n" ] || [ -L "$GEMINI_DEST/$n" ]; then
    mkdir -p "$GEMINI_BK"; mv "$GEMINI_DEST/$n" "$GEMINI_BK/"; echo "dicabut Gemini $n"
  fi
done
# Antigravity membaca ~/.gemini/GEMINI.md di workspace mana pun; GEMINI.md repo hanya terbaca bila workspace = repo.
python3 - "$GEMINI_CFG/GEMINI.md" "$REPO" <<'EOF'
import os, sys
p, repo = sys.argv[1], sys.argv[2]
s = open(p).read() if os.path.exists(p) else "# Gemini\n"
if f"{repo}/GEMINI.md" in s:
    print("Gemini: rujukan GEMINI.md sudah ada"); sys.exit()
block = f"""
## Video, content, scripts or skills -> skill-development
For this kind of task, run `cat {repo}/GEMINI.md` first and follow it. It overrides older skill routes in this file.
"""
i = s.index("\n") + 1 if s.startswith("#") else 0
open(p, "w").write(s[:i] + block + s[i:])
print(f"Gemini: rujukan GEMINI.md ditambahkan ke {p}")
EOF
fi

python3 - "$CFG/settings.json" "$REPO" <<'EOF'
import json, os, sys
p, repo = sys.argv[1], sys.argv[2]
d = json.load(open(p)) if os.path.exists(p) else {}
cmd = f'git -C "{repo}" pull -q --no-rebase --no-edit >/dev/null 2>&1; true'
ss = d.setdefault("hooks", {}).setdefault("SessionStart", [])
if not any("pull -q --no-rebase" in h.get("command", "") and f'"{repo}"' in h.get("command", "") for e in ss for h in e.get("hooks", [])):
    ss.append({"hooks": [{"type": "command", "command": cmd}]})
    json.dump(d, open(p, "w"), indent=2); print("hook SessionStart: git pull dipasang")
else:
    print("hook SessionStart: sudah ada")
EOF
ls "$DEST/synced"/*/ 2>/dev/null | grep -x -E "motion-director|motion-graphic-playbook|motion-graphic|irfan-motion-director|motion-reel" \
  | sed 's/^/PERINGATAN pustaka akun claude.ai masih memuat: /' || true
# 5. folder masuk remote (default ~/work di PC server): sesi remote mulai di sana, jadi CLAUDE.md-nya harus
# merujuk repo ini untuk tugas video/konten/skill. Lewati bila foldernya tidak ada.
ENTRY="${ENTRY_DIR:-$HOME/work}"
if [ -d "$ENTRY" ]; then
  python3 - "$ENTRY/CLAUDE.md" "$REPO" <<'EOF'
import os, sys
p, repo = sys.argv[1], sys.argv[2]
s = open(p).read() if os.path.exists(p) else "# Claude Code\n"
if "skill-development/AGENTS.md" in s:
    print("folder masuk remote: rujukan skill-development sudah ada"); sys.exit()
block = f'''
## Tugas video, konten, naskah, storyboard, atau skill -> repo skill-development
Folder ini adalah titik masuk remote, jadi aturan video tidak terbaca otomatis. Untuk tugas jenis ini:
1. Baca dulu `{repo}/AGENTS.md` dan ikuti tabel rutenya (git pull dulu; `./tools/doctor.sh` memeriksa, `--fix` memasang).
2. Skill utama video: `motion-graphic` (`{repo}/claude/motion-graphic/`); alat di `scripts/` folder itu.
3. Pelajaran yang Irfan setujui ditulis ke file skill di repo itu dan di-push ke `main` (lewat `claude/skill-steward/SKILL.md`).
Bagian lain file ini hanya berlaku untuk tugasnya sendiri.
'''
i = s.index("\n") + 1 if s.startswith("#") else 0
open(p, "w").write(s[:i] + block + s[i:])
print(f"folder masuk remote: rujukan skill-development ditambahkan ke {p}")
EOF
fi
echo "Selesai. Cadangan Claude (bila ada): $BK"
[ "$CODEX" != 1 ] || echo "Cadangan Codex (bila ada): $CODEX_BK"
[ "$GEMINI" != 1 ] || echo "Cadangan Gemini (bila ada): $GEMINI_BK"
