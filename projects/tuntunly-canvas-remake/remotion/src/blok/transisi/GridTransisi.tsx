// GridTransisi · grid effect antara dua adegan.
// - mode "kilat": membungkus GridFlashReveal toolkit (petak tumbuh + kilat petak). `kurva` membengkokkan waktu gelombang.
// - mode "balik": petak membalik 2D (lebar/tinggi petak A menyusut ke 0, petak B tumbuh dari 0) dengan urutan petak yang
//   sama (gridOrder toolkit). Dua clip-path pada dua lapis penuh, jadi murah: tidak merender adegan per petak. Celah
//   balikan memperlihatkan warna `warnaBalik` (sisi tipis kartu).
// Urutan dari arah: kardinal → sapuan dari tepi asal; diagonal → cincin dari sudut asal; `pola` menimpa.
import React from "react";
import { GridFlashReveal, gridOrder, type GridPattern } from "../../toolkit/inti/ae-primitives/transisi/GridFlashReveal";
import { GRID } from "../../toolkit/inti/ae-primitives/presets";
import { TOKENS } from "../../ui/tokens";
import { PENUH, clamp01, diagonal, sudutAsal, tepiAsal, useWaktu, type TransisiProps } from "./waktu";

export type GridTransisiProps = TransisiProps & {
  mode?: "kilat" | "balik";
  /** urutan petak; bawaan dari `arah` */
  pola?: GridPattern;
  /** titik pancar pola "ring" (0..1) */
  asal?: { x: number; y: number };
  kolom?: number;
  baris?: number;
  seed?: number;
  /** porsi durasi untuk menyebar jeda antarpetak (0..0,95) */
  sebaran?: number;
  /** warna kilat petak (mode kilat) atau sisi balikan (mode balik); kosong mode kilat = tanpa kilat */
  warna?: string;
  /** celah antarpetak kilat (px) */
  celah?: number;
  blend?: React.CSSProperties["mixBlendMode"];
};

export const GridTransisi: React.FC<GridTransisiProps> = ({
  a, b, arah = "kiri", mode = "kilat", pola, asal, kolom, baris, seed = 3, sebaran = GRID.sebaran,
  warna = TOKENS.colors.accent, celah = 4, blend, ...w
}) => {
  const { cur, W, H, D, lf, eDi } = useWaktu(w, 14, "drift");
  const pat: GridPattern = pola ?? (diagonal(arah) ? "ring" : "sweep");
  const org = asal ?? (diagonal(arah) ? sudutAsal(arah) : undefined);
  const edge = tepiAsal(arah);
  // frame virtual gelombang: dibengkokkan kurva selama transisi, linear sesudahnya (kilat petak sempat padam)
  const vf = lf < D ? eDi(lf) * D : lf;

  if (mode === "kilat") {
    return (
      <div style={{ ...PENUH, overflow: "hidden" }}>
        <div style={PENUH}>{a}</div>
        <GridFlashReveal from={cur - vf} durationInFrames={D} cols={kolom} rows={baris} pattern={pat} origin={org} edge={edge}
          seed={seed} spread={sebaran} flashColor={warna} flashGap={celah} flashBlend={blend}>
          {b}
        </GridFlashReveal>
      </div>
    );
  }

  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const C = kolom ?? GRID.kolomLanskap;
  const R = baris ?? Math.max(1, Math.round((C * H) / W));
  const tw = W / C, th = H / R;
  const sp = Math.min(0.95, Math.max(0, sebaran));
  const durPetak = Math.max(1, D * (1 - sp));
  const horizontal = arah === "kiri" || arah === "kanan" || diagonal(arah);
  let jalurA = "", jalurB = "";
  for (let i = 0; i < C; i++) {
    for (let j = 0; j < R; j++) {
      const jeda = gridOrder(i, j, C, R, pat, { origin: org, edge, seed }) * sp * D;
      const phi = clamp01((vf - jeda) / durPetak);
      // kartu 2D: |cos| lebar petak; paruh pertama A menyusut, paruh kedua B tumbuh
      const lebar = Math.abs(Math.cos(Math.PI * phi));
      const pw = horizontal ? tw * lebar : tw, ph = horizontal ? th : th * lebar;
      const x = i * tw + (tw - pw) / 2, y = j * th + (th - ph) / 2;
      const kotak = `M${x.toFixed(1)} ${y.toFixed(1)}h${(pw + 0.6).toFixed(1)}v${(ph + 0.6).toFixed(1)}h${(-(pw + 0.6)).toFixed(1)}Z`;
      if (phi < 0.5) jalurA += kotak; else jalurB += kotak;
    }
  }
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: warna }}>
      {jalurA ? <div style={{ ...PENUH, clipPath: `path('${jalurA}')` }}>{a}</div> : null}
      {jalurB ? <div style={{ ...PENUH, clipPath: `path('${jalurB}')` }}>{b}</div> : null}
    </div>
  );
};
