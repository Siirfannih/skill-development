// Benda.tsx — benda dunia Tuntunly Vox, digambar dengan resep objek pustaka vox-vector-draw (SKILL.md §4):
// asal = tengah-bawah (menapak y) · bentuk dasar rrect/roundPoly/capsule · SATU bidang bayangan datar di sisi kanan/bawah
// (cahaya kiri-atas) · SATU sorot di tepi terang · detail tipis terakhir. Tanpa outline, tanpa gradien, tanpa opacity untuk cahaya.
// Warna HANYA lewat useTheme() (tema kit = TEMA di vox.ts). Toko memakai `Shop` pustaka apa adanya.
import React from "react";
import { useTheme, rrect, roundPoly, capsule, Shop, type ClothName } from "./vox";

const Place: React.FC<{ x: number; y: number; s: number; sx?: number; sy?: number; children: React.ReactNode }> = ({ x, y, s, sx = 1, sy = 1, children }) => (
  <g transform={`translate(${x} ${y}) scale(${s * sx} ${s * sy})`}>{children}</g>
);

/** Gerobak es berpayung (tampak samping datar). size = lebar badan (px). Satuan dalam: badan 300.
 *  payung 0..1 (kanopi membuka), roda = derajat putar, tampak = rakit bertahap {roda, badan, tiang} 0..1,
 *  pegangan = sisi tempat penjual memegang/mendorong. Tinggi total ±820 satuan (puncak payung); kanopi di 700 supaya kepala orang setinggi 0,9 x badan tidak tertutup. */
export const Gerobak: React.FC<{
  x: number; y: number; size?: number; warna: ClothName; payung?: number; roda?: number; sx?: number; sy?: number;
  tampak?: { roda?: number; badan?: number; tiang?: number }; pegangan?: "kiri" | "kanan"; tinggiPegangan?: number;
}> = ({ x, y, size = 300, warna, payung = 1, roda = 0, sx = 1, sy = 1, tampak, pegangan = "kiri", tinggiPegangan = 262 }) => {
  const t = useTheme(), c = t.cloth[warna], krem = t.cloth.cream, ink = t.cloth.ink;
  const sR = tampak?.roda ?? 1, sB = tampak?.badan ?? 1, sT = tampak?.tiang ?? 1;
  const hs = pegangan === "kiri" ? -1 : 1;
  const Roda = ({ cx }: { cx: number }) => (
    <g transform={`translate(${cx} -38) scale(${sR}) rotate(${roda})`}>
      <circle r={38} fill={ink.base} />
      <path d="M 14 -35 A 38 38 0 0 1 35 14 L 24 9 A 26 26 0 0 0 9 -24 Z" fill={ink.shade} />
      <circle r={14} fill={krem.base} />
      <path d="M 0 -30 L 0 -16 M 0 16 L 0 30" stroke={krem.shade} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
  return (
    <Place x={x} y={y} s={size / 300} sx={sx} sy={sy}>
      {/* tiang + kanopi payung */}
      <g transform={`translate(0 -250) scale(1 ${sT}) translate(0 250)`}>
        <path d={rrect(-7, -704, 14, 456, 7)} fill={ink.base} />
      </g>
      <g transform={`translate(0 -700) scale(${payung} ${0.55 + 0.45 * payung})`} visibility={payung > 0.02 ? "visible" : "hidden"}>
        {/* 6 belang: tiap belang trapesium yang berakhir lengkung (bahasa yang sama dengan kanopi Shop pustaka) */}
        {Array.from({ length: 6 }, (_, i) => {
          const x0 = -210 + 70 * i, x1 = x0 + 70;
          const top = (xx: number) => -112 * Math.sqrt(Math.max(0, 1 - (xx / 214) ** 2));
          return <path key={i} d={`M ${x0} 0 L ${x0} ${top(x0)} Q ${(x0 + x1) / 2} ${top((x0 + x1) / 2) - 8} ${x1} ${top(x1)} L ${x1} 0 A 35 16 0 0 1 ${x0} 0 Z`} fill={i % 2 === 0 ? c.base : krem.base} />;
        })}
        {/* satu bayangan datar: sepertiga kanan kanopi */}
        <path d={`M 70 0 L 70 -100 Q 150 -84 210 -26 L 210 0 A 35 16 0 0 1 140 0 A 35 16 0 0 1 70 0 Z`} fill={c.shade} />
        <path d="M 120 -10 L 140 0 L 140 -60 Z" fill={c.shade} />
        {/* sorot di tepi kiri-atas */}
        <path d="M -170 -62 Q -130 -96 -80 -108" stroke={c.light} strokeWidth={8} strokeLinecap="round" fill="none" />
        <circle cx={0} cy={-118} r={10} fill={ink.base} />
      </g>
      {/* badan */}
      <g transform={`translate(0 -70) scale(${sB}) translate(0 70)`}>
        <path d={rrect(-150, -250, 300, 176, 16)} fill={c.base} />
        <path d="M 96 -250 L 134 -250 Q 150 -250 150 -234 L 150 -90 Q 150 -74 134 -74 L 96 -74 Z" fill={c.shade} />
        <path d={rrect(-162, -272, 324, 30, 12)} fill={krem.base} />
        <path d="M 110 -272 L 150 -272 Q 162 -272 162 -260 L 162 -254 Q 162 -242 150 -242 L 110 -242 Z" fill={krem.shade} />
        <path d="M -136 -232 L -136 -110" stroke={c.light} strokeWidth={7} strokeLinecap="round" />
        {/* label es: pelat krem + tiga garis tinta */}
        <path d={rrect(-96, -212, 168, 70, 12)} fill={krem.base} />
        <path d="M -76 -190 L 40 -190 M -76 -172 L 10 -172" stroke={ink.base} strokeWidth={5} strokeLinecap="round" />
        <circle cx={50} cy={-166} r={10} fill={c.base} />
        {/* sasis + pegangan */}
        <path d={rrect(-150, -84, 300, 16, 6)} fill={ink.base} />
        <path d={capsule(hs * 150, -230, hs * 214, -tinggiPegangan, 14)} fill={ink.base} />
      </g>
      <Roda cx={-92} />
      <Roda cx={92} />
    </Place>
  );
};
/** Titik pegangan gerobak (px, relatif ke x,y gerobak) untuk menaruh tangan penjual. tinggi = satuan Gerobak (bawaan 262; v3 close-up Mikir 360). */
export const peganganGerobak = (size: number, sisi: "kiri" | "kanan", tinggi = 262) => ({ dx: (sisi === "kiri" ? -214 : 214) * (size / 300), dy: -tinggi * (size / 300) });

/** Toko minimarket generik = Shop pustaka (tanpa logo/nama merek). size = lebar bangunan. */
export const Toko: React.FC<{ x: number; y: number; size?: number; warna: ClothName }> = ({ x, y, size = 440, warna }) => <Shop x={x} y={y} size={size} color={warna} />;

/** Rumah tampak depan. size = lebar dinding. Atap pelana (satu bayangan di belahan kanan), pintu, jendela. */
export const Rumah: React.FC<{ x: number; y: number; size?: number; atap?: ClothName; dinding?: ClothName }> = ({ x, y, size = 360, atap = "burnt", dinding = "sand" }) => {
  const t = useTheme(), a = t.cloth[atap], d = t.cloth[dinding];
  return (
    <Place x={x} y={y} s={size / 360}>
      <path d={rrect(-180, -270, 360, 270, 6)} fill={d.base} />
      <path d="M 130 -270 L 180 -270 L 180 0 L 130 0 Z" fill={d.shade} />
      <path d={roundPoly([[-220, -250], [0, -440], [220, -250]], 16)} fill={a.base} />
      <path d={roundPoly([[0, -440], [220, -250], [0, -250]], 14)} fill={a.shade} />
      <path d="M -170 -268 L -60 -362" stroke={a.light} strokeWidth={8} strokeLinecap="round" />
      <path d={rrect(-130, -200, 110, 96, 8)} fill={t.cloth.sky.base} />
      <path d="M -75 -200 L -75 -104 M -130 -152 L -20 -152" stroke={t.cloth.cream.base} strokeWidth={7} />
      <path d={rrect(30, -190, 96, 190, 8)} fill={a.shade} />
      <circle cx={108} cy={-92} r={7} fill={t.accent.yellow} />
      <path d={rrect(-200, -12, 400, 16, 6)} fill={t.paperShade} />
    </Place>
  );
};

/** Pin peta berisi toko mini. size = diameter kepala pin. Asal = ujung pin (menapak titik di peta). */
export const PinToko: React.FC<{ x: number; y: number; size?: number; warna: ClothName }> = ({ x, y, size = 200, warna }) => {
  const t = useTheme(), c = t.cloth[warna];
  return (
    <Place x={x} y={y} s={size / 200}>
      <path d="M 0 0 L -56 -112 L 56 -112 Z" fill={c.shade} />
      <circle cx={0} cy={-170} r={100} fill={c.base} />
      <path d="M 40 -258 A 100 100 0 0 1 60 -90 L 0 -60 Z" fill={c.shade} />
      <circle cx={0} cy={-170} r={70} fill={t.cloth.cream.base} />
      <g transform="translate(0 -122)"><Shop x={0} y={0} size={96} color={warna} /></g>
      <path d="M -74 -220 Q -60 -250 -30 -262" stroke={c.light} strokeWidth={8} strokeLinecap="round" fill="none" />
    </Place>
  );
};

/** Papan kertas di dinding (model Hotelling). w x h px; anak digambar di koordinat lokal (0,0 = tengah papan). Asal = tengah. */
export const Papan: React.FC<{ x: number; y: number; w: number; h: number; rot?: number; children?: React.ReactNode }> = ({ x, y, w, h, rot = 0, children }) => {
  const t = useTheme(), p = t.cloth.cream, ink = t.cloth.ink;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <path d={rrect(-w / 2, -h / 2, w, h, 10)} fill={p.base} />
      <path d={`M ${w / 2 - 34} ${-h / 2} L ${w / 2 - 10} ${-h / 2} Q ${w / 2} ${-h / 2} ${w / 2} ${-h / 2 + 10} L ${w / 2} ${h / 2 - 10} Q ${w / 2} ${h / 2} ${w / 2 - 10} ${h / 2} L ${w / 2 - 34} ${h / 2} Z`} fill={p.shade} />
      <path d={rrect(-22, -h / 2 - 22, 44, 44, 8)} fill={ink.base} />
      <path d={`M ${-w / 2 + 18} ${-h / 2 + 30} L ${-w / 2 + 18} ${-h / 2 + 140}`} stroke={t.white} strokeWidth={6} strokeLinecap="round" />
      {children}
    </g>
  );
};

/** Sekolah tampak atas: bangunan U (atap kuning, sisi bayangan) + lapangan + tiang bendera. size = lebar. Asal = tengah. */
export const SekolahAtas: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 260 }) => {
  const t = useTheme(), k = t.cloth.yellow, ink = t.cloth.ink;
  return (
    <Place x={x} y={y} s={size / 260}>
      <path d={roundPoly([[-130, -90], [130, -90], [130, 80], [74, 80], [74, -34], [-74, -34], [-74, 80], [-130, 80]], 10)} fill={k.base} />
      <path d="M 116 -90 L 130 -90 L 130 80 L 116 80 Z M 60 -34 L 74 -34 L 74 80 L 60 80 Z M -88 -34 L -74 -34 L -74 80 L -88 80 Z" fill={k.shade} />
      <path d="M -120 -80 L 40 -80" stroke={k.light} strokeWidth={6} strokeLinecap="round" />
      <path d={rrect(-66, -22, 132, 96, 8)} fill={t.cloth.sand.base} />
      <circle cx={0} cy={30} r={6} fill={ink.base} />
      <path d="M 0 30 L 0 -8 L 30 0 L 0 8 Z" fill={t.accent.burnt} />
    </Place>
  );
};

/** Rumah tampak atas: atap pelana dua bidang (terang kiri, bayangan kanan). size = lebar. Asal = tengah. */
export const RumahAtas: React.FC<{ x: number; y: number; size?: number; atap?: ClothName }> = ({ x, y, size = 90, atap = "burnt" }) => {
  const t = useTheme(), a = t.cloth[atap];
  return (
    <Place x={x} y={y} s={size / 90}>
      <path d={rrect(-41, -36, 90, 80, 6)} fill={t.paperShade} />
      <path d={rrect(-45, -40, 45, 80, 6)} fill={a.base} />
      <path d={rrect(0, -40, 45, 80, 6)} fill={a.shade} />
      <path d="M -36 -28 L -36 24" stroke={a.light} strokeWidth={5} strokeLinecap="round" />
    </Place>
  );
};

/** Batu karang (penanda ujung pantai). size = lebar. Asal = tengah-bawah. */
export const Batu: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 260 }) => {
  const t = useTheme(), b = t.cloth.ink;
  return (
    <Place x={x} y={y} s={size / 260}>
      <path d={roundPoly([[-130, 0], [-110, -120], [-30, -170], [60, -140], [130, -40], [130, 0]], 22)} fill={b.base} />
      <path d={roundPoly([[30, -150], [60, -140], [130, -40], [130, 0], [40, 0]], 18)} fill={b.shade} />
      <path d="M -96 -110 L -40 -150" stroke={b.light} strokeWidth={7} strokeLinecap="round" />
    </Place>
  );
};

/** Sekolah tampak depan (ikon peta bergaya sama dengan Rumah/Shop). size = lebar dinding. Asal = tengah-bawah. */
export const Sekolah: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 380 }) => {
  const t = useTheme(), d = t.cloth.cream, a = t.cloth.burnt, k = t.cloth.sky;
  return (
    <Place x={x} y={y} s={size / 380}>
      <path d={rrect(-190, -210, 380, 210, 6)} fill={d.base} />
      <path d="M 140 -210 L 190 -210 L 190 0 L 140 0 Z" fill={d.shade} />
      <path d={rrect(-210, -246, 420, 48, 10)} fill={a.base} />
      <path d="M 120 -246 L 200 -246 Q 210 -246 210 -236 L 210 -208 Q 210 -198 200 -198 L 120 -198 Z" fill={a.shade} />
      <path d="M -196 -236 L -60 -236" stroke={a.light} strokeWidth={6} strokeLinecap="round" />
      {[-150, -84, 54, 120].map((wx) => <path key={wx} d={rrect(wx, -170, 46, 60, 6)} fill={k.base} />)}
      <path d={rrect(-30, -130, 60, 130, 6)} fill={a.shade} />
      {/* tiang bendera di atap */}
      <path d={rrect(-4, -360, 8, 116, 4)} fill={t.cloth.ink.base} />
      <path d="M 4 -356 L 64 -356 L 64 -334 L 4 -334 Z" fill={t.accent.burnt} />
      <path d="M 4 -334 L 64 -334 L 64 -312 L 4 -312 Z" fill={t.white} />
      <path d={rrect(-210, -12, 420, 16, 6)} fill={t.paperShade} />
    </Place>
  );
};
