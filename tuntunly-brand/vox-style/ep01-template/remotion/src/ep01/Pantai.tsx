// Pantai.tsx — diagram pantai 1 km tampak samping (pantai1/2/3, rugi). Semua keadaan = fungsi frame global,
// jadi gerobak, batas wilayah, dan pembeli kontinu lintas adegan (yang diam tetap diam: laut, pasir, penggaris).
// v2: tokoh = Character pustaka vox-vector-draw (lewat kit/Orang), gerobak = kit/Benda; diagram mengisi tinggi frame.
import React from "react";
import { AbsoluteFill } from "remotion";
import { MEDAN, MEREK, TURUNAN, type NamaMedan } from "../../../kit/tokens";
import { Orang, POSE, PEMERAN, dorong, pegang, handPositions, walk, type Pose } from "../../../kit/Orang";
import { Gerobak, peganganGerobak } from "../../../kit/Benda";
import { VoxTheme, TEMA, mix } from "../../../kit/vox";
import { Label } from "../../../kit/KineticText";
import { rakit, squash, duplikasi, move, lerp, guncang, react, pegas } from "../../../kit/gerak";
import { DG, xDari, posA, posB, batas, fraksiPembeli, tf, MASUK_F, PEJALAN } from "./data";
import { Panggung, Lapis, K } from "../../../kit/Kamera";
import { kamera, RUGI_PANTAI } from "./kamera";
import { f } from "../../../kit/gerak";

const SG = DG.lebarGerobak / 300;
const RODA_R = 38 * SG;
const kecepatan = (pos: (f: number) => number, fr: number) => (pos(fr) - pos(fr - 1)) * (DG.x1 - DG.x0);

/** Penjual + gerobak di diagram: penjual selalu tampak samping di sisi pegangan (A kiri menghadap kanan, B kanan menghadap kiri). */
const GerobakDiagram: React.FC<{ fr: number; siapa: "A" | "B"; medan: NamaMedan; zoom: boolean }> = ({ fr, siapa, medan, zoom }) => {
  const pos = siapa === "A" ? posA : posB;
  const mendarat = tf(siapa === "A" ? "gerobakA_d_mendarat" : "gerobakB_d_mendarat");
  if (fr < mendarat - MASUK_F) return null;
  const sq = squash(fr, mendarat);
  const x = xDari(pos(fr));
  const v = kecepatan(pos, fr);
  const bergerak = Math.abs(v) > 0.5;
  const putar = ((x - xDari(siapa === "A" ? -0.14 : 1.14)) / RODA_R) * (180 / Math.PI);
  const sisi = siapa === "A" ? "kiri" : "kanan";
  const hadapKiri = siapa === "B"; // menghadap gerobak
  // B mundur = menarik gerobak ke kanan: penjual tetap menghadap gerobak, kaki melangkah mundur (fase dibalik)
  const fase = (fr / 16) * (Math.sign(v) === (hadapKiri ? -1 : 1) ? 1 : -1);
  const pose: Pose = bergerak ? dorong(fase) : pegang;
  const h = DG.tinggiPenjual;
  const hp = handPositions({ x: 0, y: DG.kakiGerobak, height: h, pose, flip: hadapKiri });
  const pg = peganganGerobak(DG.lebarGerobak, sisi);
  const px = x + pg.dx - hp.R.x;
  const pm = PEMERAN[siapa === "A" ? "penjualA" : "penjualB"];
  return (
    <g>
      <ellipse cx={px} cy={DG.kakiGerobak + 2} rx={70} ry={10} fill={MEDAN[medan].kontak} />
      <Orang {...pm} name={`penjual${siapa}`} cropOk={zoom || x > 760} /* v3: B 'mundur ke ujung' boleh terpotong tepi kanan (itu isi beat-nya) */ x={px} y={DG.kakiGerobak} height={h} pose={pose} frame={fr} seed={siapa === "A" ? 1 : 2} flip={hadapKiri} diam={bergerak} />
      <ellipse cx={x} cy={DG.kakiGerobak + 4} rx={140} ry={12} fill={MEDAN[medan].kontak} />
      <Gerobak x={x} y={DG.kakiGerobak} size={DG.lebarGerobak} warna={siapa === "A" ? "pink" : "green"} roda={putar} sx={sq.sx} sy={sq.sy} pegangan={sisi} />
    </g>
  );
};

export const Pantai: React.FC<{ fr: number; id: string; medan: NamaMedan; pejalan?: boolean }> = ({ fr, id, medan, pejalan = false }) => {
  const m = MEDAN[medan];
  const fLaut = tf("laut_gambar");
  const pLaut = move(fr, fLaut - 6, 16, "reveal");
  const fPilih = tf("pilih");
  const pPilih = move(fr, fPilih - 4, 16, "heavy");
  const A = posA(fr), B = posB(fr), bt = batas(fr);
  const ada = { A: fr >= tf("gerobakA_d_mendarat") - MASUK_F, B: fr >= tf("gerobakB_d_mendarat") - MASUK_F };
  const shake = guncang(fr, tf("nempel"), 7) + guncang(fr, tf("B_nempel2"), 5);
  const span = DG.x1 - DG.x0;
  const kiriA = lerp(A, 0, pPilih), kananA = lerp(A, bt, pPilih);
  const kiriB = lerp(B, bt, pPilih), kananB = lerp(B, 1, pPilih);
  const titikTengah = pegas(fr, tf("B_nempel2"), "snappy");
  const kam = kamera(id, fr / 30);
  const lebar = kam.s < 1.06;
  const T = TEMA;
  // v4: laut diredam lebih jauh (38 -> 52 %) supaya latar tenang; satu garis ombak tetap
  const RED = 0.52;
  const laut = mix(MEREK.biru, m.latar, RED), lautGaris = mix(T.cloth.blue.light, m.latar, RED);
  if (pejalan && fr < f(RUGI_PANTAI)) return <AbsoluteFill style={{ backgroundColor: m.latar }} />; // "Yang rugi?" = tipografi layar penuh
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <VoxTheme theme={TEMA}>
      <div style={{ position: "absolute", inset: 0, transform: `translateX(${shake}px)` }}>
      <Panggung kam={kam}>
       {/* lapis JAUH (k 0,45): laut = bidang jauh (outdoor.md), memanjang ke bawah di balik pasir supaya parallax tidak membuka celah */}
       <Lapis k={K.jauh}>
        <rect x={-900} y={DG.lautY0} width={(1080 + 1800) * pLaut} height={DG.pasirY0 - DG.lautY0 + 400} fill={laut} />
        <path d={`M -840 ${DG.lautY0 + 40} ${Array.from({ length: 28 }, () => `q 26 -12 52 0 q 26 12 52 0`).join(" ")}`} fill="none" stroke={lautGaris} strokeWidth={6} strokeLinecap="round"
          strokeDasharray={3000} strokeDashoffset={3000 * (1 - pLaut)} />
       </Lapis>
       {/* lapis TOKOH (k 1): pasir, penggaris, pembeli, gerobak (satu bidang tanah: kaki tidak meluncur) */}
       <Lapis k={K.tokoh}>
        <rect x={-600} y={DG.pasirY0} width={2280} height={DG.pasirY1 - DG.pasirY0} fill={TURUNAN.pasir} />
        <rect x={-600} y={DG.pasirY0} width={2280} height={10} fill={T.cloth.sand.light} />
        {/* penggaris 1 km = pita wilayah */}
        {pPilih < 1 || !ada.A ? <rect x={DG.x0} y={DG.penggarisY} width={span} height={DG.penggarisH} rx={9} fill={TURUNAN.bakar} /> : null}
        {pPilih > 0 && ada.A ? <rect x={xDari(kiriA)} y={DG.penggarisY} width={Math.max(0, (kananA - kiriA) * span)} height={DG.penggarisH} rx={9} fill={MEREK.pink} /> : null}
        {pPilih > 0 && ada.B ? <rect x={xDari(kiriB)} y={DG.penggarisY} width={Math.max(0, (kananB - kiriB) * span)} height={DG.penggarisH} rx={9} fill={MEREK.hijau} /> : null}
        <rect x={DG.x0 - 4} y={DG.penggarisY - 14} width={8} height={46} rx={3} fill={MEREK.tinta} />
        <rect x={DG.x1 - 4} y={DG.penggarisY - 14} width={8} height={46} rx={3} fill={MEREK.tinta} />
        {lebar ? <>
        <Label teks="0" x={DG.x0} y={DG.labelY} frame={fr} at={tf("label_0")} medan="krem" />
        <Label teks="1 km" x={DG.x1} y={DG.labelY} frame={fr} at={tf("label_1km")} medan="krem" anchor="end" />
        {ada.A && fr < tf("A_geser1") ? <Label teks="1/4" x={xDari(0.25)} y={DG.penggarisY - 30} frame={fr} at={tf("label_q")} medan="krem" /> : null}
        {ada.B && fr < tf("B_geser1") ? <Label teks="3/4" x={xDari(0.75)} y={DG.penggarisY - 30} frame={fr} at={tf("label_3q")} medan="krem" /> : null}
        </> : null}
        {titikTengah > 0 ? <circle cx={540} cy={DG.penggarisY + DG.penggarisH / 2} r={18 * titikTengah} fill={TURUNAN.bakar} /> : null}
        {/* pembeli: 1 -> 7 dari tengah, lalu tersebar rata; setelah "pilih" kepala menoleh ke gerobak terdekat, alas berwarna wilayah */}
        {Array.from({ length: DG.nPembeli }, (_, i) => {
          const tengah = (DG.nPembeli - 1) / 2;
          const muncul = duplikasi(i, tengah, tf("pembeli_dup"));
          if (fr < muncul) return null;
          const r = rakit(fr, muncul, { dy: 50, s: 0.3 }, "lentur");
          const sebar = move(fr, tf("pembeli_rata") - 14, 20, "heavy");
          let fx = lerp(0.5 + (i - tengah) * 0.06, fraksiPembeli(i), sebar); // motion-ok: posisi rapat awal (tata letak)
          let pose: Pose = { ...POSE.stand };
          let flip = false;
          if (pejalan && i === 0) return null; // digambar di baris depan oleh <Pejalan>
          const dA = Math.abs(fx - A), dB = Math.abs(fx - B);
          const seri = ada.B && Math.abs(dA - dB) < 0.012; // tepat di tengah dua gerobak: belum memilih (logika dunia v3)
          const dekatA = dA <= dB || !ada.B;
          const tPilih = fPilih + react(Math.abs(i - tengah), 30, 0.6);
          const sudahPilih = fr >= tPilih && ada.A && !seri;
          if (sudahPilih) {
            const ke = (dekatA ? A : B) > fx ? 1 : -1;
            pose = { ...pose, turn: ke as 1 | -1, look: ke };
            flip = false;
          }
          const warnaPilih = sudahPilih ? (dekatA ? MEREK.pink : MEREK.hijau) : m.kontak;
          const balikWarna = sudahPilih ? Math.min(1, pegas(fr, tPilih, "snappy")) : 0;
          const x = xDari(fx);
          return (
            <g key={i} transform={`translate(${x} ${DG.kakiPembeli + r.y}) scale(${r.s}) translate(${-x} ${-DG.kakiPembeli})`}>
              <ellipse cx={x} cy={DG.kakiPembeli + 3} rx={64 * (0.6 + 0.4 * balikWarna)} ry={11} fill={warnaPilih} />
              <Orang {...PEMERAN.pembeli[i]} name={`pembeli${i}`} cropOk={!lebar} x={x} y={DG.kakiPembeli} height={DG.tinggiPembeli} pose={pose} frame={fr} seed={i * 0.7} flip={flip} /> {/* motion-ok: biji idle per orang (SKILL §7), bukan jeda */}
            </g>
          );
        })}
        {ada.A ? <GerobakDiagram fr={fr} siapa="A" medan={medan} zoom={!lebar} /> : null}
        {ada.B ? <GerobakDiagram fr={fr} siapa="B" medan={medan} zoom={!lebar} /> : null}
        {pejalan ? <JejakKaki fr={fr} /> : null}
        {pejalan ? <Pejalan fr={fr} /> : null}
       </Lapis>
       {/* lapis DEKAT (k 1,3): bibir pasir di depan lensa, satu warna turunan pasir; keluar bingkai lebih cepat saat dorong = kedalaman */}
       <Lapis k={K.dekat}>
        <path d="M -400 1890 C 0 1846 300 1858 560 1878 C 820 1898 1100 1850 1500 1872 L 1500 2400 L -400 2400 Z" fill={mix(TURUNAN.pasir, MEREK.tinta, 0.07)} />
       </Lapis>
      </Panggung>
      </div>
      </VoxTheme>
    </AbsoluteFill>
  );
};

/** Pembeli ujung (adegan rugi): berjalan di baris depan dari ujung kiri ke sudut gerobak A; jejak kaki memanjang di belakangnya. */
const pPejalan = (fr: number) => move(fr, tf("ujung_pembeli") + 8, 70, "drift");
const Pejalan: React.FC<{ fr: number }> = ({ fr }) => {
  const pj = pPejalan(fr);
  const x = lerp(PEJALAN.x0, PEJALAN.x1, pj);
  const pose: Pose = pj > 0 && pj < 1 ? walk(fr / 18) : { ...walk(0, 0) };
  return (
    <g>
      <ellipse cx={x} cy={PEJALAN.y + 3} rx={60} ry={10} fill={MEDAN.hijauTua.kontak} />
      <Orang {...PEMERAN.pembeli[0]} name="pejalan" x={x} y={PEJALAN.y} height={DG.tinggiPembeli * 1.04} pose={pose} frame={fr} seed={0} diam cropOk />
    </g>
  );
};
const JejakKaki: React.FC<{ fr: number }> = ({ fr }) => {
  const xNow = lerp(PEJALAN.x0, PEJALAN.x1, pPejalan(fr));
  const n = 9;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const x = lerp(PEJALAN.x0 - 60, PEJALAN.x1 - 40, i / (n - 1));
        if (x > xNow - 50) return null;
        return <ellipse key={i} cx={x} cy={PEJALAN.y + (i % 2 === 0 ? 6 : 24)} rx={16} ry={8} fill={TURUNAN.bakar} />;
      })}
    </g>
  );
};
