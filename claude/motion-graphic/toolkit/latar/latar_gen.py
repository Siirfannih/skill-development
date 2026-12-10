#!/usr/bin/env python3
"""CLI & library generator latar editorial (gaya getwaves.io untuk model & produksi HTML/HyperFrames/Remotion).

Memaksa latar tetap di 6 arketipe terkurasi (smooth-glow, editorial-light, dark-matte,
dot-grid, line-grid, soft-mesh), menghitung falloff Gaussian multi-stop tanpa tepi radial kasar,
menambahkan anti-banding micro-grain <= 0.025, serta menolak pola slop (spotlight radial di tengah,
gradien 2-stop ragu-ragu, grid/grain terlalu keras).

Contoh:
  python3 latar_gen.py list
  python3 latar_gen.py generate --preset blue-sweep --format css
  python3 latar_gen.py generate --archetype smooth-glow --base "#03050C" --accent "#2563EB" --corner top-right
  python3 latar_gen.py generate --archetype dot-grid --mode dark --base "#0D0E12" --accent "#584CE8" --format html
  python3 latar_gen.py audit path/to/build_html_v3.py

`audit` hanya pembungkus `adaptor/hyperframes/lint/latar_lint.py` (satu logika lint latar di repo): lint SUMBER,
bukan meteran MP4 dan bukan pemblokir; mencetak temuan + exit 1 untuk dibaca, keputusan tetap di Fase 4 (serah_gate).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PRESETS_PATH = HERE / "presets-html.json"
LINT_DIR = HERE.parents[1] / "adaptor" / "hyperframes" / "lint"

ARCHETYPES = ("smooth-glow", "editorial-light", "dark-matte", "dot-grid", "line-grid", "soft-mesh")
CORNER_MAP = {
    "top-right": (1.06, -0.04),
    "top-left": (-0.06, -0.04),
    "bottom-right": (1.06, 1.04),
    "bottom-left": (-0.06, 1.04),
    "bottom-center": (0.50, 1.15),
    "top-center": (0.50, -0.15),
    "right-mid": (1.12, 0.42),
    "left-mid": (-0.12, 0.42),
}
GAUSS_STOPS = (0.00, 0.08, 0.16, 0.25, 0.35, 0.46, 0.58, 0.70, 0.82, 0.92, 1.00)
GRAIN_MAX = 0.025
GRID_OPACITY_MAX = 0.20

GRAIN_SVG_URI = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E"
    "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.80' numOctaves='2' "
    "stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E\")"
)


def load_catalog() -> dict[str, Any]:
    return json.loads(PRESETS_PATH.read_text(encoding="utf-8"))


def parse_hex(color: str) -> tuple[int, int, int]:
    s = color.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if not m:
        raise ValueError(f"Warna harus format #RGB atau #RRGGBB, bukan: {color}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, round(v))) for v in rgb))


def mix_hex(c1: str, c2: str, t: float) -> str:
    a, b = parse_hex(c1), parse_hex(c2)
    return to_hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def rel_luma(color: str) -> float:
    def ch(v: int) -> float:
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = parse_hex(color)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = rel_luma(c1), rel_luma(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def hsl_stats(color: str) -> tuple[float, float]:
    """Return (lightness_0_100, saturation_0_1)."""
    r, g, b = (v / 255.0 for v in parse_hex(color))
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2.0
    d = mx - mn
    s = 0.0 if d < 1e-9 else d / (1.0 - abs(2.0 * l - 1.0))
    return l * 100.0, s


def rgba_str(color: str, alpha: float) -> str:
    r, g, b = parse_hex(color)
    return f"rgba({r},{g},{b},{alpha:.4f})"


def is_off_frame(x: float, y: float) -> bool:
    """True bila pusat cahaya berada di tepi atau luar frame (x atau y <= 0.12 atau >= 0.88)."""
    return x <= 0.12 or x >= 0.88 or y <= 0.12 or y >= 0.88


def gaussian_radial_css(
    x: float,
    y: float,
    radius: float,
    color: str,
    intensity: float,
    falloff: float = 2.6,
    ratio: float = 0.72,
    enforce_off_frame: bool = True,
) -> str:
    """Bangun 11-stop Gaussian radial-gradient CSS tanpa tepi lingkaran keras."""
    if enforce_off_frame and not is_off_frame(x, y):
        raise ValueError(
            f"Pusat cahaya ({x:.2f}, {y:.2f}) terlalu dekat tengah frame; wajib di tepi/luar frame "
            "(x atau y <= 0.12 atau >= 0.88) agar tidak membentuk spotlight radial."
        )
    rx = max(20.0, radius * 100.0)
    ry = max(20.0, radius * ratio * 100.0)
    tail_norm = math.exp(-falloff)
    stops = []
    for s in GAUSS_STOPS:
        raw = (math.exp(-falloff * s * s) - tail_norm) / (1.0 - tail_norm)
        a = max(0.0, min(1.0, intensity * raw))
        stops.append(f"{rgba_str(color, a)} {s * 100:.1f}%")
    return f"radial-gradient({rx:.1f}% {ry:.1f}% at {x * 100:.1f}% {y * 100:.1f}%, {', '.join(stops)})"


def validate_params(archetype: str, p: dict[str, Any]) -> None:
    if archetype not in ARCHETYPES:
        raise ValueError(f"Arketipe '{archetype}' tidak dikenal. Pilih salah satu dari: {', '.join(ARCHETYPES)}")
    grain = float(p.get("grain", 0.015))
    if grain < 0 or grain > GRAIN_MAX:
        raise ValueError(f"Grain ({grain}) harus di antara 0 dan {GRAIN_MAX} (anti-banding, bukan noise kasar).")
    for k in ("dot_opacity", "line_opacity"):
        if k in p and float(p[k]) > GRID_OPACITY_MAX:
            raise ValueError(f"{k} ({p[k]}) melebihi batas maksimum {GRID_OPACITY_MAX}; grid tidak boleh menyaingi konten.")
    if archetype == "smooth-glow":
        cx, cy = float(p.get("core_x", 1.05)), float(p.get("core_y", 0.15))
        if not is_off_frame(cx, cy):
            raise ValueError(
                f"smooth-glow core ({cx}, {cy}) berada di dalam frame. Pindahkan ke tepi/luar frame (<=0.12 atau >=0.88)."
            )
        base_l, _ = hsl_stats(p["base"])
        core_l, _ = hsl_stats(p["core"])
        r, g, b = parse_hex(p["core"])
        rgb_chroma = (max(r, g, b) - min(r, g, b)) / 255.0
        if abs(core_l - base_l) < 18 and rgb_chroma < 0.12:
            raise ValueError(
                "F1 Gradien ragu-ragu: selisih luma & kroma core terlalu lemah terhadap base. "
                "Naikkan kroma/terang core atau pakai editorial-light/dark-matte."
            )
    if archetype == "soft-mesh":
        corners = p.get("corners") or []
        if not corners:
            raise ValueError("soft-mesh membutuhkan daftar `corners` minimal 2 titik sudut.")
        for idx, c in enumerate(corners):
            if not is_off_frame(float(c["x"]), float(c["y"])):
                raise ValueError(f"soft-mesh corners[{idx}] ({c['x']}, {c['y']}) harus berada di tepi/luar frame.")


def _build_layers(archetype: str, p: dict[str, Any]) -> dict[str, Any]:
    validate_params(archetype, p)
    base = p["base"]
    grain = float(p.get("grain", 0.015))
    layers: list[str] = []
    extra_css: list[str] = []

    if archetype == "smooth-glow":
        core_css = gaussian_radial_css(
            float(p.get("core_x", 1.05)),
            float(p.get("core_y", 0.15)),
            float(p.get("core_radius", 1.05)),
            p["core"],
            float(p.get("core_intensity", 0.80)),
            falloff=2.4,
            ratio=0.78,
        )
        amb_css = gaussian_radial_css(
            float(p.get("ambient_x", 0.72)),
            float(p.get("ambient_y", 0.45)),
            float(p.get("ambient_radius", 1.35)),
            p.get("ambient", mix_hex(base, p["core"], 0.45)),
            float(p.get("ambient_intensity", 0.55)),
            falloff=1.7,
            ratio=0.70,
            enforce_off_frame=False,
        )
        angle = float(p.get("angle", -24))
        sweep = (
            f"linear-gradient({angle:.0f}deg, {rgba_str(base, 0.96)} 0%, "
            f"{rgba_str(mix_hex(base, p.get('ambient', p['core']), 0.35), 0.35)} 55%, "
            f"{rgba_str(base, 0.0)} 100%)"
        )
        layers.extend([core_css, amb_css, sweep])

    elif archetype == "editorial-light":
        if p.get("tint"):
            layers.append(
                gaussian_radial_css(
                    float(p.get("tint_x", 1.05)),
                    float(p.get("tint_y", 0.0)),
                    1.25,
                    p["tint"],
                    float(p.get("tint_intensity", 0.35)),
                    falloff=1.8,
                    ratio=0.85,
                )
            )

    elif archetype == "dark-matte":
        if p.get("lift"):
            layers.append(
                gaussian_radial_css(
                    float(p.get("lift_x", 0.50)),
                    float(p.get("lift_y", 1.05)),
                    1.25,
                    p["lift"],
                    float(p.get("lift_intensity", 0.38)),
                    falloff=2.0,
                    ratio=0.65,
                )
            )

    elif archetype == "dot-grid":
        sp = int(p.get("spacing", 28))
        sz = float(p.get("dot_size", 1.25))
        dc = rgba_str(p.get("dot_color", "#FFFFFF"), float(p.get("dot_opacity", 0.11)))
        layers.append(f"radial-gradient(circle, {dc} {sz:.2f}px, transparent {sz + 0.4:.2f}px)")
        extra_css.append(f"background-size: {sp}px {sp}px, 100% 100%;")
        if p.get("glow_color"):
            layers.append(
                gaussian_radial_css(
                    float(p.get("glow_x", 0.50)),
                    float(p.get("glow_y", 1.15)),
                    1.10,
                    p["glow_color"],
                    float(p.get("glow_intensity", 0.40)),
                    falloff=2.2,
                    ratio=0.65,
                )
            )

    elif archetype == "line-grid":
        sp = int(p.get("spacing", 64))
        lc = rgba_str(p.get("line_color", "#161616"), float(p.get("line_opacity", 0.08)))
        if p.get("ruled_only"):
            layers.append(
                f"repeating-linear-gradient(to bottom, transparent 0px, transparent {sp - 1}px, {lc} {sp - 1}px, {lc} {sp}px)"
            )
            if p.get("margin_pct") or p.get("margin_x"):
                mc = rgba_str(p.get("margin_color", "#B93A3A"), GRID_OPACITY_MAX)  # garis tipis: plafon sama dengan grid (latar_lint GRID_OPACITY)
                if p.get("margin_pct"):
                    mp = float(p["margin_pct"])
                    layers.append(
                        f"linear-gradient(to right, transparent 0%, transparent {mp:.1f}%, {mc} {mp:.1f}%, {mc} calc({mp:.1f}% + 2px), transparent calc({mp:.1f}% + 2px))"
                    )
                else:
                    mx = int(p["margin_x"])
                    layers.append(
                        f"linear-gradient(to right, transparent 0px, transparent {mx}px, {mc} {mx}px, {mc} {mx + 2}px, transparent {mx + 2}px)"
                    )
        else:
            layers.append(
                f"repeating-linear-gradient(to right, {lc} 0px, {lc} 1px, transparent 1px, transparent {sp}px)"
            )
            layers.append(
                f"repeating-linear-gradient(to bottom, {lc} 0px, {lc} 1px, transparent 1px, transparent {sp}px)"
            )
        if p.get("beam_color"):
            layers.append(
                gaussian_radial_css(
                    float(p.get("beam_x", 1.05)),
                    float(p.get("beam_y", 0.10)),
                    1.20,
                    p["beam_color"],
                    float(p.get("beam_intensity", 0.55)),
                    falloff=2.0,
                    ratio=0.72,
                )
            )

    elif archetype == "soft-mesh":
        for c in p["corners"]:
            layers.append(
                gaussian_radial_css(
                    float(c["x"]),
                    float(c["y"]),
                    float(c.get("r", 0.85)),
                    c["color"],
                    float(c.get("alpha", 0.65)),
                    falloff=2.2,
                    ratio=0.82,
                )
            )

    layers.append(f"linear-gradient({base}, {base})")
    mode = "light" if rel_luma(base) > 0.35 else "dark"
    ink_primary = "#141417" if mode == "light" else "#F4F4F5"
    ink_contrast = contrast_ratio(base, ink_primary)

    return {
        "archetype": archetype,
        "mode": mode,
        "base": base,
        "grain": grain,
        "recommended_ink": ink_primary,
        "ink_contrast_vs_base": round(ink_contrast, 2),
        "background_css": ",\n    ".join(layers),
        "extra_css": "\n  ".join(extra_css),
    }


def resolve_spec(args: argparse.Namespace) -> dict[str, Any]:
    cat = load_catalog()
    if args.preset:
        if args.preset not in cat["presets"]:
            raise ValueError(f"Preset '{args.preset}' tidak ada. Jalankan `latar_gen.py list`.")
        entry = cat["presets"][args.preset]
        archetype = entry["archetype"]
        p = dict(entry["params"])
        preset_name = args.preset
        source_ref = entry.get("source_ref", "")
    else:
        archetype = args.archetype or "smooth-glow"
        preset_name = "custom"
        source_ref = "custom-cli"
        mode = args.mode or "dark"
        base = args.base or ("#F7F7F5" if mode == "light" else "#05070E")
        accent = args.accent or ("#2563EB" if mode == "dark" else "#6F86FF")
        cx, cy = CORNER_MAP[args.corner]
        if archetype == "smooth-glow":
            p = {
                "base": base,
                "core": accent,
                "ambient": args.accent2 or mix_hex(base, accent, 0.42),
                "core_x": cx,
                "core_y": cy,
                "core_radius": args.radius,
                "core_intensity": args.intensity,
                "ambient_x": 0.5 + (cx - 0.5) * 0.45,
                "ambient_y": 0.5 + (cy - 0.5) * 0.45,
                "ambient_radius": args.radius * 1.32,
                "ambient_intensity": round(args.intensity * 0.68, 2),
                "angle": args.angle,
                "grain": args.grain,
            }
        elif archetype == "editorial-light":
            p = {"base": base, "tint": args.accent2 or mix_hex(base, "#E4DDD0", 0.5), "tint_x": cx, "tint_y": cy, "tint_intensity": 0.35, "grain": args.grain}
        elif archetype == "dark-matte":
            p = {"base": base, "lift": args.accent2 or mix_hex(base, "#2A324B", 0.35), "lift_x": cx, "lift_y": cy, "lift_intensity": 0.35, "grain": args.grain}
        elif archetype == "dot-grid":
            dot_c = "#111114" if rel_luma(base) > 0.35 else "#FFFFFF"
            p = {
                "base": base, "dot_color": dot_c, "dot_opacity": args.grid_opacity,
                "dot_size": 1.25, "spacing": args.spacing,
                "glow_color": accent if args.accent else None,
                "glow_x": cx, "glow_y": cy, "glow_intensity": args.intensity * 0.5,
                "grain": args.grain,
            }
        elif archetype == "line-grid":
            line_c = "#161616" if rel_luma(base) > 0.35 else "#FFFFFF"
            p = {
                "base": base, "line_color": line_c, "line_opacity": args.grid_opacity,
                "spacing": args.spacing, "ruled_only": args.ruled,
                "beam_color": accent if args.accent else None,
                "beam_x": cx, "beam_y": cy, "beam_intensity": args.intensity * 0.65,
                "grain": args.grain,
            }
        else:  # soft-mesh
            c2 = args.accent2 or mix_hex(accent, "#A855F7", 0.5)
            p = {
                "base": base,
                "corners": [
                    {"color": accent, "x": -0.05, "y": 0.08, "r": 0.90, "alpha": args.intensity * 0.78},
                    {"color": c2, "x": 1.05, "y": 0.92, "r": 0.90, "alpha": args.intensity * 0.72},
                ],
                "grain": args.grain,
            }

    # Explicit overrides on presets
    if args.preset:
        if args.base: p["base"] = args.base
        if args.accent:
            for k in ("core", "glow_color", "beam_color", "tint"):
                if k in p: p[k] = args.accent
        if args.grain is not None: p["grain"] = args.grain
        if args.corner_explicit:
            cx, cy = CORNER_MAP[args.corner]
            for kx, ky in (("core_x", "core_y"), ("glow_x", "glow_y"), ("beam_x", "beam_y")):
                if kx in p: p[kx], p[ky] = cx, cy

    built = _build_layers(archetype, p)
    built["preset"] = preset_name
    built["source_ref"] = source_ref
    return built


def format_css(b: dict[str, Any], selector: str = ".bg-stage") -> str:
    extra = f"\n  {b['extra_css']}" if b["extra_css"] else ""
    blend = "multiply" if b["mode"] == "light" else "overlay"
    grain_block = ""
    if b["grain"] > 0:
        grain_block = (
            f"\n{selector}::after {{\n"
            f"  content: \"\";\n  position: absolute;\n  inset: 0;\n  pointer-events: none;\n"
            f"  background-image: {GRAIN_SVG_URI};\n  background-size: 200px 200px;\n"
            f"  opacity: {b['grain']:.3f};\n  mix-blend-mode: {blend};\n}}"
        )
    return (
        f"/* latar_gen: preset={b['preset']} archetype={b['archetype']} mode={b['mode']} "
        f"ink={b['recommended_ink']} ({b['ink_contrast_vs_base']}:1) */\n"
        f"{selector} {{\n  position: relative;\n  overflow: hidden;\n"
        f"  background:\n    {b['background_css']};{extra}\n}}{grain_block}"
    )


def format_html(b: dict[str, Any]) -> str:
    css = format_css(b, ".bg-stage")
    return f"<style>\n{css}\n</style>\n<div class=\"bg-stage\" data-latar-preset=\"{b['preset']}\" data-latar-archetype=\"{b['archetype']}\"></div>"


def audit_file(path: Path) -> list[dict[str, Any]]:
    """Lint latar pada berkas sumber lewat `latar_lint.periksa` (satu logika; aturan & ambang ada di sana).

    Mengembalikan temuan yang tidak diberi izin sadar (`latar-lint: izinkan <alasan>`), dengan kunci
    line/rule/detail/fix agar keluaran CLI ini tetap sama bentuknya.
    """
    if str(LINT_DIR) not in sys.path:
        sys.path.insert(0, str(LINT_DIR))
    import latar_lint  # noqa: E402  (adaptor/hyperframes/lint/latar_lint.py)

    return [
        {"line": t["baris"], "rule": t["aturan"], "detail": t["detail"], "fix": t["saran"]}
        for t in latar_lint.periksa(str(path))
        if not t["izin"]
    ]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="Tampilkan semua arketipe & preset terkurasi")

    g = sub.add_parser("generate", help="Bangkitkan CSS/HTML/JSON latar tervalidasi")
    g.add_argument("--preset", help="Nama preset dari presets-html.json")
    g.add_argument("--archetype", choices=ARCHETYPES, help="Arketipe latar (bila tanpa --preset)")
    g.add_argument("--mode", choices=["dark", "light"], help="Mode terang/gelap untuk build custom")
    g.add_argument("--base", help="Warna dasar #RRGGBB")
    g.add_argument("--accent", help="Warna aksen cahaya utama #RRGGBB")
    g.add_argument("--accent2", help="Warna wash/sudut kedua #RRGGBB")
    g.add_argument("--corner", choices=sorted(CORNER_MAP), default="top-right", help="Posisi sumber cahaya di luar/tepi frame")
    g.add_argument("--radius", type=float, default=1.05, help="Radius cahaya relatif tinggi kanvas")
    g.add_argument("--intensity", type=float, default=0.80, help="Intensitas cahaya (0..1)")
    g.add_argument("--angle", type=float, default=-24.0, help="Sudut sapuan linear (derajat)")
    g.add_argument("--spacing", type=int, default=28, help="Jarak dot-grid atau line-grid (px)")
    g.add_argument("--grid-opacity", type=float, default=0.10, help="Opasitas grid/dot (<= 0.20)")
    g.add_argument("--ruled", action="store_true", help="Untuk line-grid: garis buku catatan horizontal saja")
    g.add_argument("--grain", type=float, default=None, help="Film grain anti-banding (0..0.025)")
    g.add_argument("--selector", default=".bg-stage", help="Selector CSS keluaran")
    g.add_argument("--format", choices=["css", "html", "json"], default="css")

    a = sub.add_parser("audit", help="Lint berkas HTML/CSS/Python lewat adaptor/hyperframes/lint/latar_lint.py")
    a.add_argument("target", type=Path, help="Berkas yang diaudit")
    a.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "list":
        cat = load_catalog()
        print("Arketipe wajib:", ", ".join(cat["archetypes"]))
        print("\nPreset terkurasi:")
        for name, item in cat["presets"].items():
            print(f"  - {name:24s} [{item['archetype']:15s} | {item['mode']:5s}]  {item['use_for']}")
        return 0

    if args.cmd == "generate":
        args.corner_explicit = "--corner" in (argv or sys.argv[1:])
        if args.grain is None and not args.preset:
            args.grain = 0.018
        try:
            built = resolve_spec(args)
        except ValueError as exc:
            print(f"DITOLAK: {exc}", file=sys.stderr)
            return 2
        if args.format == "css":
            print(format_css(built, args.selector))
        elif args.format == "html":
            print(format_html(built))
        else:
            built["css"] = format_css(built, args.selector)
            print(json.dumps(built, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "audit":
        if not args.target.is_file():
            print(f"Berkas tidak ditemukan: {args.target}", file=sys.stderr)
            return 2
        findings = audit_file(args.target)
        if args.json:
            print(json.dumps({"file": str(args.target), "findings": findings}, indent=2, ensure_ascii=False))
        else:
            if not findings:
                print(f"BERSIH (lint sumber, bukan MP4): {args.target} bebas pola latar radial/slop.")
            else:
                print(f"TEMUAN ({len(findings)}) di {args.target} (lint sumber, bukan pemblokir):")
                for f in findings:
                    print(f"  L{f['line']} [{f['rule']}]: {f['detail']}\n    -> {f['fix']}")
        return 1 if findings else 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
