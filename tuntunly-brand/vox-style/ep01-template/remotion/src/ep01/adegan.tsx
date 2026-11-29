// adegan.tsx — adegan ep01 selain diagram pantai. Kamera diam (head-on); gerak datang dari benda.
// v2: tokoh = Character pustaka (kit/Orang), benda = kit/Benda (resep objek pustaka); satu benda fokus besar per beat,
// komposisi vertikal: teks atas (Y_TEKS), benda tengah, tanah bawah.
import React from "react";
import { AbsoluteFill } from "remotion";
import { MEDAN, MEREK, TURUNAN, HURUF } from "../../../kit/tokens";
import { Orang, POSE, PEMERAN, poseDi, dorong } from "../../../kit/Orang";
import { Gerobak, Toko, Rumah, PinToko, Papan, Sekolah, RumahAtas, Batu } from "../../../kit/Benda";
import { VoxTheme, TEMA, mix, handAt, pointAt, Whiteboard, whiteboardSlot, Scooter, Pencil, Character, POSES, type Pose } from "../../../kit/vox";
import { Label } from "../../../kit/KineticText";
import { rakit, squash, move, lerp, pegas, react, gambarGaris, duplikasi, napas, geser, f } from "../../../kit/gerak";
import { tf, T } from "./data";
import { Panggung, Lapis, K } from "../../../kit/Kamera";
import { kamera, BOARD } from "./kamera";

/** v4: tiap adegan = Panggung berkamera (kamera.ts) berisi Lapis per kedalaman. */
const Svg: React.FC<{ id: string; fr: number; children: React.ReactNode }> = ({ id, fr, children }) => (
  <VoxTheme theme={TEMA}>
    <Panggung kam={kamera(id, fr / 30)}>{children}</Panggung>
  </VoxTheme>
);
const C = TEMA.cloth;

/* ---------- 1. pembuka (krem): gerobak A merakit diri di ujung pantai, gerobak B didorong masuk tepat di sebelahnya ---------- */
export const Pembuka: React.FC<{ fr: number }> = ({ fr }) => {
  const m = MEDAN.krem;
  const G = 1640, UK = 380, XA = 300, XB = 790, H = 720; // v3: lebih besar (FIG 9:16), kanopi tetap di bawah pita teks (601)
  const t0 = tf("gerobakA_rakit");
  const roda = pegas(fr, t0, "lentur");
  const badan = pegas(fr, t0 + react(2, 30), "lentur");
  const tiang = pegas(fr, t0 + react(3, 30), "snappy");
  const payung = Math.min(1.06, pegas(fr, tf("payungA_buka") - 3, "lentur"));
  const pA = rakit(fr, tf("penjualA_muncul"), { dy: 120, s: 0.9 }, "lentur");
  // gerobak B didorong masuk dari kanan oleh penjualnya yang berjalan di belakang gerobak (kaki tertutup badan gerobak),
  // berhenti tepat di "persis"
  const fB = tf("gerobakB_mendarat");
  const xB = geser(fr, fB - 26, 26, 1560, XB, "land");
  const tampakB = fr >= fB - 26;
  const sqB = squash(fr, fB);
  const jalanB = fr > fB - 26 && fr < fB;
  const bobB = jalanB ? -Math.abs(Math.sin(((fr - fB) / 7) * Math.PI)) * 12 : 0;
  const poseB = poseDi(fr, [{ at: 0, pose: { ...POSE.dorongDepan, torso: -8, look: -1, turn: -1 as const, ...{ shoulderL: -40, elbowL: -10, shoulderR: -30, elbowR: -14 } } }, { at: fB, pose: { ...POSE.stand, turn: -1 as const, look: -1 } }]);
  const ayun = jalanB ? Math.sin(((fr - fB) / 14) * Math.PI * 2) * 12 : 0; // kaki melangkah selama mendorong (tidak meluncur)
  const poseBJ = { ...poseB, hipL: poseB.hipL + ayun, hipR: poseB.hipR - ayun };
  const rodaB = ((xB - 1560) / (38 * UK / 300)) * (180 / Math.PI);
  const batu = pegas(fr, tf("ujung_tanda"), "snappy");
  const lirik = tf("lirikA");
  const poseA = poseDi(fr, [{ at: 0, pose: POSE.stand }, { at: lirik, pose: { ...POSE.lesu, turn: 1, look: 1 } }]);
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <Svg id="pembuka" fr={fr}>
        {/* lapis JAUH: laut = bidang jauh (outdoor.md), horizon 0,47 H, biru diredam 52 % ke medan (v4: lebih tenang), satu garis ombak;
            memanjang ke bawah di balik pasir supaya parallax tidak membuka celah */}
        <Lapis k={K.jauh}>
        <rect x={-300} y={900} width={1680} height={500} fill={mix(MEREK.biru, m.latar, 0.52)} />
        <path d={`M -300 950 ${Array.from({ length: 17 }, () => "q 26 -12 52 0 q 26 12 52 0").join(" ")}`} fill="none" stroke={mix(C.blue.light, m.latar, 0.52)} strokeWidth={6} strokeLinecap="round" />
        </Lapis>
        <Lapis k={K.tokoh}>
        <rect x={-300} y={1070} width={1680} height={850} fill={TURUNAN.pasir} />
        <rect x={-300} y={1070} width={1680} height={10} fill={C.sand.light} />
        {/* ujung pantai: batu karang di tepi kiri */}
        <g transform={`translate(40 1110) scale(${batu}) translate(-40 -1110)`}><Batu x={40} y={1110} size={240} /></g>
        {/* penjual berdiri di belakang gerobaknya, menjauhi tiang payung */}
        {fr >= tf("penjualA_muncul") ? (
          <g transform={`translate(0 ${pA.y})`}><Orang {...PEMERAN.penjualA} name="penjualA" x={XA - 130} y={G - 34} height={H} pose={poseA} frame={fr} seed={1} /></g>
        ) : null}
        {tampakB ? <Orang {...PEMERAN.penjualB} name="penjualB" x={xB + 130} y={G - 34 + bobB} height={H} pose={poseBJ} frame={fr} seed={2} diam={jalanB} /> : null}
        <ellipse cx={XA} cy={G + 4} rx={205 * Math.min(1, roda)} ry={15} fill={m.kontak} />
        {fr >= t0 ? <Gerobak x={XA} y={G} size={UK} warna="pink" payung={payung} tampak={{ roda: Math.min(1.1, roda), badan: Math.min(1.08, badan), tiang: Math.min(1, tiang) }} pegangan="kiri" /> : null}
        {tampakB ? (
          <g>
            <ellipse cx={xB} cy={G + 4} rx={205} ry={15} fill={m.kontak} />
            <Gerobak x={xB} y={G} size={UK} warna="green" sx={sqB.sx} sy={sqB.sy} roda={rodaB} pegangan="kanan" />
          </g>
        ) : null}
        </Lapis>
      </Svg>
    </AbsoluteFill>
  );
};

/* ---------- 2. kok bisa (bakar): medan warna penuh, hanya tipografi hero (penanda babak) ---------- */
export const KokBisa: React.FC = () => <AbsoluteFill style={{ backgroundColor: MEDAN.bakar.latar }} />;

/* ---------- 4. mikir (kuning): close-up penjual kiri berpikir, "loh", menunjuk ke tengah, lalu menggeser gerobak sedikit ---------- */
// v3: ukuran FIG_9x16 "1 berdiri + benda" (1060), aksi tangan dari tabel aksi pustaka: "loh" = dua telapak terbuka di sisi kepala
// (handAt, siku di bawah) + bahu/kepala terangkat + lompat kecil; tunjuk = pointAt ke tengah pantai (kanan layar, di bawah kanopi);
// geser = dua kepalan di pegangan gerobak (handAt), bukan dorongan di udara.
export const Mikir: React.FC<{ fr: number }> = ({ fr }) => {
  const m = MEDAN.kuning;
  const G = 1700, X = 390, H = 1060, UK = 400, XG = 890;
  const fGeser = f(18.35);
  const dx = geser(fr, fGeser, 18, 0, 120);
  const c = { x: X, y: G, height: H, anchor: "feet" as const, build: "regular" as const };
  const pc = (pose: Pose) => ({ ...c, pose });
  const think: Pose = { ...POSE.think, look: 0.6 };
  let loh: Pose = { ...POSE.stand, head: -8, torso: -2, look: 0.4, turn: 1, smile: false };
  loh = handAt(pc(loh), "L", X - 0.25 * H, G - 0.78 * H, { hand: "open", angle: 160 });
  loh = handAt(pc(loh), "R", X + 0.24 * H, G - 0.78 * H, { hand: "open", angle: -160 });
  const tunjuk = pointAt(pc({ ...POSE.stand }), XG - 50, G - 0.8 * H); // ke tengah pantai (kanan layar), di bawah kanopi; ujung jari berhenti sebelum tiang
  const PEG = 360; // pegangan lebih tinggi di close-up: tokoh 1060 px tidak bisa meraih pegangan 0,33 H tanpa membungkuk patah
  const hx = XG - 214 * (UK / 300), hy = G - PEG * (UK / 300);
  // geser: tampak samping (pergantian view tertutup gerak cepat mulai mendorong, SKILL §7), dua kepalan di ujung pegangan
  const cs = { ...c, x: hx - 0.2 * H };
  let pegang: Pose = { ...dorong(0, 0), torso: 14, head: -6 };
  pegang = handAt({ ...cs, pose: pegang }, "R", hx + 4, hy, { hand: "fist", angle: -80 });
  pegang = handAt({ ...cs, pose: pegang }, "L", hx - 8, hy + 4, { hand: "fist", angle: -80 });
  const sisi = fr >= fGeser + 3; // titik tengah transisi pose (blend 0,5) ~ 3 frame setelah mulai
  const xOrang = sisi ? cs.x : X;
  let pose = poseDi(fr, [
    { at: 0, pose: POSE.stand },
    { at: tf("mikir_pose") - 3, pose: think },
    { at: tf("lho") - 2, pose: loh },
    { at: tf("tunjuk") - 5, pose: tunjuk },
    { at: fGeser - 2, pose: pegang },
    { at: fGeser + 22, pose: { ...pegang, smile: true } },
  ]);
  if (fr > fGeser + 3 && fr < fGeser + 22) { const w = dorong((fr - fGeser) / 16); pose = { ...pose, hipL: w.hipL, kneeL: w.kneeL, hipR: w.hipR, kneeR: w.kneeR }; }
  const lompat = fr >= tf("lho") && fr < tf("lho") + 12 ? -Math.sin(((fr - tf("lho")) / 12) * Math.PI) * 30 : 0;
  const roda = (dx / (38 * UK / 300)) * (180 / Math.PI);
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <Svg id="mikir" fr={fr}>
        {/* lapis MID: pasir (tepi belakangnya bergerak lebih lambat dari tokoh = kedalaman; warna rata di bawah kaki, jadi kaki tidak meluncur) */}
        <Lapis k={K.mid}>
        <rect x={-300} y={G - 80} width={1680} height={1920 - G + 400} fill={TURUNAN.pasir} />
        <rect x={-300} y={G - 80} width={1680} height={10} fill={C.sand.light} />
        </Lapis>
        <Lapis k={K.tokoh}>
        <g transform={`translate(${dx} 0)`}>
          <ellipse cx={xOrang} cy={G + 4} rx={170} ry={15} fill={m.kontak} />
          <ellipse cx={XG} cy={G + 4} rx={220} ry={16} fill={m.kontak} />
          <g transform={`translate(0 ${lompat})`}><Orang {...PEMERAN.penjualA} name="penjualA" x={xOrang} y={G} height={H} pose={pose} frame={fr} seed={1} layer="body" /></g>
          <Gerobak x={XG} y={G} size={UK} warna="pink" roda={roda} pegangan="kiri" tinggiPegangan={PEG} />
          <g transform={`translate(0 ${lompat})`}><Orang {...PEMERAN.penjualA} name="penjualA" x={xOrang} y={G} height={H} pose={pose} frame={fr} seed={1} layer="hands" /></g>
        </g>
        </Lapis>
      </Svg>
    </AbsoluteFill>
  );
};

/* ---------- 7. hotelling (bakar): papan tulis (Whiteboard pustaka) dengan model 1929, ekonom menggambar busur lalu menunjuk titik temu ---------- */
// v3: tabel aksi "pointing at a board": Whiteboard + pointAt ke titik hero; area tulis di atas bahu, tokoh di sisi kanan (FIG 1000),
// tangan menggambar mengikuti ujung busur (handAt, spidol di tangan), lalu menunjuk titik temu, lalu menoleh ke kamera.
export const Hotelling: React.FC<{ fr: number }> = ({ fr }) => {
  const m = MEDAN.bakar;
  const lantai = 1720, X = 870, H = 1000;
  const sl = whiteboardSlot(BOARD);
  const papan = rakit(fr, tf("kertas_rakit"), { dy: 60, s: 0.6 }, "normal");
  const tokoh = rakit(fr, tf("tokoh_muncul"), { dy: 140, s: 0.92 }, "lentur");
  const pg = gambarGaris(fr, tf("kertas_rakit") + 10, 14);
  const fT = tf("titik_ketemu");
  const temu = move(fr, fT, 18, "heavy");
  const titik = pegas(fr, tf("kertas_rakit") + 22, "snappy");
  const panah = gambarGaris(fr, tf("garis_gambar"), 12);
  const Y = sl.at(0, 0.3).y, ka = sl.at(0.12, 0).x, kb = sl.at(0.88, 0).x, tengah = sl.at(0.5, 0).x;
  const xA = lerp(sl.at(0.2, 0).x, tengah - 30, temu), xB = lerp(sl.at(0.8, 0).x, tengah + 30, temu);
  // busur hijau (kanan, dekat tokoh): titik ujung saat digambar = posisi tangan
  const busur = (k: number, a0: number, a1: number) => { // motion-ok: titik pada kurva Bezier geometri busur (posisi tangan), bukan easing
    const x0 = sl.at(a0, 0).x, x1 = sl.at(a1, 0).x, xm = (x0 + x1) / 2, ym = sl.at(0, 0.62).y;
    const t = k; /* motion-ok: Bezier geometri busur */ return { x: (1 - t) ** 2 * x0 + 2 * (1 - t) * t * xm + t * t * x1, y: (1 - t) ** 2 * Y + 2 * (1 - t) * t * ym + t * t * Y, d: `M ${x0} ${Y - 30} Q ${xm} ${ym - 30} ${x1} ${Y - 30}` };
  };
  const bA = busur(0, 0.2, 0.46), bB = busur(panah, 0.8, 0.54);
  const c = { x: X, y: lantai, height: H, anchor: "feet" as const, flip: true };
  const lihat: Pose = { ...POSES.stand, turn: -1, look: -1 };
  const tulis = handAt({ ...c, pose: { ...lihat, torso: -4 } }, "L", bB.x + 10, bB.y - 30, { hand: "pinch", angle: 130 });
  const tunjuk = pointAt({ ...c, pose: lihat }, tengah, Y - 10, "L");
  const kamera: Pose = { ...POSES.stand, turn: -1, look: 0, smile: true };
  const menulis = fr >= tf("garis_gambar") - 8 && fr < f(39.1);
  const pose = poseDi(fr, [{ at: 0, pose: lihat }, { at: tf("garis_gambar") - 8, pose: tulis }, { at: f(39.1), pose: tunjuk }, { at: f(39.75), pose: kamera }]);
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <Svg id="hotelling" fr={fr}>
        <Lapis k={K.mid}>
        <rect x={-300} y={lantai - 60} width={1680} height={1920 - lantai + 400} fill={m.kontak} />
        </Lapis>
        {/* papan di dinding = sedikit lebih jauh dari tokoh (k 0,95): dorong kamera membuka kedalaman tanpa memutus tunjuk */}
        <Lapis k={0.95}>
        {fr >= tf("kertas_rakit") ? (
          <g transform={`translate(${BOARD.x} ${BOARD.y}) scale(${papan.s}) translate(${-BOARD.x} ${-BOARD.y + papan.y})`}>
            <Whiteboard {...BOARD} color="ink">
              <line x1={ka} y1={Y} x2={kb} y2={Y} stroke={MEREK.tinta} strokeWidth={10} strokeLinecap="round" strokeDasharray={kb - ka} strokeDashoffset={(kb - ka) * (1 - pg)} />
              {pg > 0 ? <rect x={ka - 5} y={Y - 22} width={10} height={44} rx={3} fill={MEREK.tinta} /> : null}
              {pg > 0.98 ? <rect x={kb - 5} y={Y - 22} width={10} height={44} rx={3} fill={MEREK.tinta} /> : null}
              <path d={bA.d} fill="none" stroke={MEREK.pink} strokeWidth={10} strokeLinecap="round" strokeDasharray={300} strokeDashoffset={300 * (1 - panah)} />
              <path d={bB.d} fill="none" stroke={TURUNAN.hijauTua} strokeWidth={10} strokeLinecap="round" strokeDasharray={300} strokeDashoffset={300 * (1 - panah)} />
              <circle cx={xA} cy={Y} r={30 * titik} fill={MEREK.pink} />
              <circle cx={xB} cy={Y} r={30 * titik} fill={MEREK.hijau} />
              {temu > 0.9 ? <circle cx={tengah} cy={Y} r={12} fill={MEREK.tinta} data-vox-hero="titik-temu" /> : null}
              {/* v4: "1929" = teks terjangkar ke papan, besar, scale-pop dari titik kirinya (kurva land, tanpa overshoot) */}
              {fr >= tf("angka1929") ? (
                <g transform={`translate(${sl.at(0.05, 0.8).x} ${sl.at(0, 0.8).y}) scale(${1.3 - 0.3 * move(fr, tf("angka1929"), 10, "land")}) translate(${-sl.at(0.05, 0.8).x} ${-sl.at(0, 0.8).y})`}>
                  <Label teks="1929" x={sl.at(0.05, 0.8).x} y={sl.at(0, 0.8).y} frame={fr} at={tf("angka1929")} medan="krem" ukuran={HURUF.ukuran.label * 2.3} anchor="start" />
                </g>
              ) : null}
            </Whiteboard>
          </g>
        ) : null}
        </Lapis>
        <Lapis k={K.tokoh}>
        {fr >= tf("tokoh_muncul") ? (
          <g transform={`translate(0 ${tokoh.y})`}>
            <ellipse cx={X} cy={lantai + 2} rx={160} ry={14} fill={mix(m.kontak, MEREK.tinta, 0.3)} />
            <Orang {...PEMERAN.ekonom} name="ekonom" x={X} y={lantai} height={H} pose={pose} frame={fr} seed={4} flip holdL={menulis ? <Pencil size={150} rotate={-30} /> : undefined} />
          </g>
        ) : null}
        </Lapis>
      </Svg>
    </AbsoluteFill>
  );
};

/* ---------- 8+9. peta (krem): dua toko besar -> pin; jalan, sekolah, perumahan; tiga titik ramai; dua pin mengincar titik yang sama ---------- */
// v3: lebih sedikit, lebih besar (jalan 240 px, sekolah 460, 2 rumah 270, pin 240); "jalan besar" diberi bukti ramai: satu skuter
// berpengendara (Scooter pustaka r9) melintas 41,95-44,0 dtk, masuk bersama gambar jalan (satu peristiwa = satu bunyi yang sudah ada).
const JALAN_Y = 1500;
const RAMAI = [
  { x: 540, y: JALAN_Y },  // tepi jalan besar (yang diincar)
  { x: 280, y: 1300 },     // depan sekolah
  { x: 825, y: 1300 },     // depan perumahan
];
/** Pengendara skuter (tampak samping): duduk di jok, dua kepalan di setang (handAt). L = panjang skuter (px). */
const Pengendara: React.FC<{ x: number; y: number; L: number; fr: number }> = ({ x, y, L, fr }) => {
  const s = L / 1000, H = L * 0.92;
  const c = { x: x - 110 * s, y: y - 380 * s, height: H, anchor: "hip" as const, pose: { ...POSES.sitType, torso: 14, head: -6, look: 1 } };
  let p = handAt(c, "R", x + 290 * s, y - 662 * s, { hand: "fist", angle: -70 });
  p = handAt({ ...c, pose: p }, "L", x + 270 * s, y - 662 * s, { hand: "fist", angle: -70 });
  const goyang = Math.sin(fr * 0.9) * 2;
  return (
    <g transform={`translate(0 ${goyang})`}>
      <Scooter x={x} y={y} size={L} color="sky" />
      <Character {...c} pose={p} name="pengendara" build="slim" skin="brown" hairStyle="short" top="tee" topColor="yellow" bottom="pants" bottomColor="ink" headgear="helmet" headgearColor="burnt" />
    </g>
  );
};
export const Peta: React.FC<{ fr: number }> = ({ fr }) => {
  const m = MEDAN.krem;
  const fPin = tf("jadi_pin");
  const susut = move(fr, fPin, 14, "heavy");
  const tA = rakit(fr, tf("tokoA"), { dy: 160, s: 0.5 }, "lentur");
  const tB = rakit(fr, tf("tokoB"), { dy: 160, s: 0.5 }, "lentur");
  const pJalan = gambarGaris(fr, tf("jalan_gambar"), 18);
  const sek = pegas(fr, tf("sekolah"), "lentur");
  const fIncar = tf("incar");
  const pIncar = move(fr, fIncar, 20, "heavy");
  const tunggu = { A: { x: 190, y: JALAN_Y + 110 }, B: { x: 890, y: JALAN_Y + 110 } };
  const posPin = (a: { x: number; y: number }, tx: number) => {
    const lengkung = -Math.sin(pIncar * Math.PI) * 140;
    return { x: lerp(a.x, tx, move(fr, fIncar, 20, "land")), y: lerp(a.y, RAMAI[0].y + 60, pIncar) + lengkung };
  };
  const pinA = posPin(tunggu.A, RAMAI[0].x - 110), pinB = posPin(tunggu.B, RAMAI[0].x + 110);
  const sPin = (at: number) => Math.min(1.08, pegas(fr, at, "lentur"));
  const ramai = (i: number) => {
    const at = tf("titik_ramai") + react(i, 30);
    return { s: fr >= tf("titik_ramai") ? pegas(fr, at, "snappy") : 0, sepi: i > 0 ? move(fr, tf("sepi"), 14, "leave") : 0, denyut: 1 + 0.06 * napas(fr, i, 1.2) };
  };
  const fSk = tf("jalan_gambar"), pSk = move(fr, fSk, f(44.0) - fSk, "drift");
  const xSk = lerp(-520, 1600, pSk);
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <Svg id="peta" fr={fr}>
        <Lapis k={K.tokoh}>
        {/* cincin titik ramai DI BELAKANG bangunan; warna = campuran solid bakar->krem (bukan opacity/multiply) */}
        {RAMAI.map((r, i) => {
          const z = ramai(i);
          if (z.s <= 0) return null;
          return <circle key={i} cx={r.x} cy={r.y} r={170 * z.s * z.denyut} fill={mix(mix(TURUNAN.bakar, MEREK.krem, 0.72), MEREK.krem, z.sepi * 0.85)} />;
        })}
        {fr >= tf("jalan_gambar") - 6 ? (
          <g>
            <line x1={-20} y1={JALAN_Y} x2={1100} y2={JALAN_Y} stroke={mix(TURUNAN.kremGelap, MEREK.tinta, 0.1)} strokeWidth={290} strokeDasharray={1120} strokeDashoffset={1120 * (1 - pJalan)} />
            <line x1={-20} y1={JALAN_Y + 133} x2={1100} y2={JALAN_Y + 133} stroke={mix(TURUNAN.kremGelap, MEREK.tinta, 0.24)} strokeWidth={24} strokeDasharray={1120} strokeDashoffset={1120 * (1 - pJalan)} />
            {pJalan > 0.95 ? <line x1={-20} y1={JALAN_Y} x2={1100} y2={JALAN_Y} stroke={MEREK.teksTerang} strokeWidth={10} strokeDasharray="60 80" /> : null}
          </g>
        ) : null}
        {/* skuter berpengendara: bukti "jalan besar" ramai, melintas di lajur atas sampai sekolah muncul; pin tetap di depannya (hero) */}
        {fr >= fSk && pSk < 1 ? <Pengendara x={xSk} y={JALAN_Y + 40} L={760} fr={fr} /> : null}
        {fr >= tf("sekolah") ? <g transform={`translate(280 1270) scale(${sek}) translate(-280 -1270)`}><Sekolah x={280} y={1270} size={460} /></g> : null}
        {[0, 1].map((i) => {
          const at = duplikasi(i, 0, tf("rumah"));
          if (fr < at) return null;
          const s = pegas(fr, at, "lentur");
          const x = 690 + i * 275, y = 1270;
          return <g key={i} transform={`translate(${x} ${y}) scale(${s}) translate(${-x} ${-y})`}><Rumah x={x} y={y} size={240} atap={(["burnt", "blue"] as const)[i]} /></g>;
        })}
        {RAMAI.map((r, i) => {
          const z = ramai(i);
          if (z.s <= 0) return null;
          return <circle key={i} cx={r.x} cy={i === 0 ? r.y : r.y + 40} r={34 * z.s} fill={mix(TURUNAN.bakar, MEREK.krem, z.sepi * 0.75)} />;
        })}
        {/* dua toko besar (tampak depan) menyusut jadi pin di tepi jalan */}
        {fr >= tf("tokoA") && susut < 1 ? (
          <g>
            <g transform={`translate(${lerp(275, tunggu.A.x, susut)} ${lerp(1500, tunggu.A.y, susut) + tA.y}) scale(${(1 - susut) * tA.s})`}><Toko x={0} y={0} size={470} warna="pink" /></g>
            {fr >= tf("tokoB") ? <g transform={`translate(${lerp(805, tunggu.B.x, susut)} ${lerp(1500, tunggu.B.y, susut) + tB.y}) scale(${(1 - susut) * tB.s})`}><Toko x={0} y={0} size={470} warna="green" /></g> : null}
          </g>
        ) : null}
        {susut > 0.25 ? (
          <g>
            <g transform={`translate(${pinA.x} ${pinA.y}) scale(${sPin(fPin + 3)}) translate(${-pinA.x} ${-pinA.y})`}><PinToko x={pinA.x} y={pinA.y} size={240} warna="pink" /></g>
            <g transform={`translate(${pinB.x} ${pinB.y}) scale(${sPin(fPin + 4)}) translate(${-pinB.x} ${-pinB.y})`}><PinToko x={pinB.x} y={pinB.y} size={240} warna="green" /></g>
          </g>
        ) : null}
        </Lapis>
      </Svg>
    </AbsoluteFill>
  );
};

/* ---------- 11. rumahmu (krem): rumahmu di depan, dua toko muncul bersebelahan di seberang jalan, tanya ---------- */
export const Rumahmu: React.FC<{ fr: number }> = ({ fr }) => {
  const m = MEDAN.krem;
  const r = Math.min(1.05, pegas(fr, tf("rumahku"), "normal"));
  const sA = pegas(fr, tf("toko_A2"), "lentur"), sB = pegas(fr, tf("toko_B2"), "lentur");
  const loncat = (i: number) => { const t0 = tf("tanya") + react(i, 30); const t = fr - t0; return t >= 0 && t < 12 ? Math.sin((t / 12) * Math.PI) * 40 : 0; };
  const GT = 1060, GR = 1660;
  return (
    <AbsoluteFill style={{ backgroundColor: m.latar }}>
      <Svg id="rumahmu" fr={fr}>
        {/* lapis MID (k 0,85): seberang jalan + dua toko; rumahmu di depan (k 1) membesar lebih cepat saat dorong */}
        <Lapis k={K.mid}>
        {/* trotoar seberang + jalan */}
        <rect x={-300} y={GT - 6} width={1680} height={30} fill={C.cream.shade} />
        <rect x={-300} y={GT + 24} width={1680} height={200} fill={TURUNAN.kremGelap} />
        <line x1={-300} y1={GT + 124} x2={1380} y2={GT + 124} stroke={MEREK.teksTerang} strokeWidth={10} strokeDasharray="54 40" />
        {fr >= tf("toko_A2") ? <g transform={`translate(345 ${GT - loncat(0)}) scale(${sA}) translate(-345 ${-GT})`}><Toko x={345} y={GT} size={330} warna="pink" /></g> : null}
        {fr >= tf("toko_B2") ? <g transform={`translate(737 ${GT - loncat(1)}) scale(${sB}) translate(-737 ${-GT})`}><Toko x={737} y={GT} size={330} warna="green" /></g> : null}
        </Lapis>
        <Lapis k={K.tokoh}>
        {fr >= tf("rumahku") ? (
          <g transform={`translate(540 ${GR}) scale(${r}) translate(-540 ${-GR})`}>
            <ellipse cx={540} cy={GR + 4} rx={300} ry={18} fill={m.kontak} />
            <Rumah x={540} y={GR} size={430} />
          </g>
        ) : null}
        </Lapis>
      </Svg>
    </AbsoluteFill>
  );
};

export { T, Gerobak, RumahAtas };
