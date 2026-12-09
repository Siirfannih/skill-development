#!/usr/bin/env python3
"""Bundel spec JSON ke adaptor/inti/spec.gen.js (UMD: window.MGSpec / module.exports).

HyperFrames melarang fetch jaringan saat render, jadi spec tidak dibaca lewat fetch: kamera.js dan events_export.js
membaca window.MGSpec dari berkas hasil bundel ini. Sumber kebenaran tetap spec/*.json; jangan edit spec.gen.js.

  python3 adaptor/inti/bundel_spec.py          tulis ulang spec.gen.js
  python3 adaptor/inti/bundel_spec.py --cek    keluar 1 bila spec.gen.js basi (dipakai test_indera_v3.py)
"""
import json, sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[2]
KELUAR = Path(__file__).with_name("spec.gen.js")


def isi() -> str:
    preset = json.loads((AKAR / "spec/kamera-preset.json").read_text(encoding="utf-8"))
    kurva = json.loads((AKAR / "spec/kurva.json").read_text(encoding="utf-8"))
    sfx = AKAR / "spec/sfx-kelas.json"  # milik paket I1; opsional
    kelas = json.loads(sfx.read_text(encoding="utf-8")).get("kelas_event", {}) if sfx.exists() else None
    data = {"kameraPreset": preset, "kurva": kurva, "kelasEvent": kelas}
    js = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return ("/* HASIL BUNDEL adaptor/inti/bundel_spec.py dari spec/kamera-preset.json, spec/kurva.json, spec/sfx-kelas.json"
            " (kelas_event). Jangan edit tangan. */\n"
            "(function (root, d) { if (typeof module === \"object\" && module.exports) module.exports = d; else root.MGSpec = d; })"
            "(typeof self !== \"undefined\" ? self : this, " + js + ");\n")


if __name__ == "__main__":
    baru = isi()
    if "--cek" in sys.argv:
        lama = KELUAR.read_text(encoding="utf-8") if KELUAR.exists() else ""
        if lama != baru:
            print(f"spec.gen.js BASI: jalankan python3 {Path(__file__).relative_to(AKAR)}")
            sys.exit(1)
        print("spec.gen.js sesuai spec/*.json")
        sys.exit(0)
    KELUAR.write_text(baru, encoding="utf-8")
    print(f"ditulis {KELUAR}")
