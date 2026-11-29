#!/usr/bin/env bash
# Regenerate library/catalog.json from library/catalog.tsx + cast.tsx (CATALOG.md table is written from the json by hand-run python in PROGRES r12 notes).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$here/.tmp"
npx --prefix "$here" esbuild "$here/library/gen-catalog.tsx" --bundle --platform=node --format=esm --jsx=automatic --log-level=error --outfile="$here/.tmp/gen.mjs"
node "$here/.tmp/gen.mjs" > "$here/library/catalog.json"
echo "wrote library/catalog.json"
