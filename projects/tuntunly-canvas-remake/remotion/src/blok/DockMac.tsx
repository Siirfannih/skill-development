// DockMac · desktop macOS (D4, D10): foto meadow.jpg sebagai pelat diam (drift ≤ 2 %), dock kaca buram (satu-satunya kaca,
// REF-SPEC §4) naik dari bawah, ikon pop satu per satu (±4 f), magnifikasi ±1,4× mengikuti kursor, klik Pr = pantul sekali,
// lalu enam panel Premiere digambar (bukan tangkapan layar) bertumpuk cepat tiap 4–5 f, miring ±3°, makin dekat kamera.
// DesktopMinimize (K9): jendela app mengecil (genie) ke dock autohide yang naik, desktop tersingkap.
// Atribusi foto: Stummeralm_02.jpg, Manfred Brandner, CC BY-SA 4.0 (wajib di caption/credit; public/dock/ASAL.md).
import React from "react";
import { Img, staticFile, useVideoConfig } from "remotion";
import { drift, move } from "../toolkit/gerak/curves";
import { stagger } from "../toolkit/gerak/timing";
import { acakIndeks } from "../toolkit/inti/ae-primitives/inti/acak";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, Mini, lerp, pop, useF } from "./dasar";
import { denyut } from "./mikro/dasar";
import { KursorKolab, posKursor, type TitikKursor } from "./KursorKolab";

type AppDock = { id: string; nama: string; src: string; penuh: boolean; ubin?: string };
export const APP_DOCK: AppDock[] = [
  { id: "finder", nama: "Finder", src: "dock/finder.png", penuh: false },
  { id: "mail", nama: "Mail", src: "dock/mail.png", penuh: true },
  { id: "whatsapp", nama: "WhatsApp", src: "dock/whatsapp.png", penuh: true, ubin: "#28D146" },
  { id: "premiere", nama: "Adobe Premiere Pro", src: "dock/premiere.png", penuh: true },
  { id: "aftereffects", nama: "Adobe After Effects", src: "dock/aftereffects.png", penuh: true },
  { id: "things", nama: "Things", src: "dock/things.png", penuh: false },
];
export const IKON = 104;
const PAD = 14, GAP = 14, BAWAH = 16;

/** Foto alam penuh layar, drift pelan (C19) supaya hold tidak mati. */
export const DesktopFoto: React.FC<{ f: number; blur?: number }> = ({ f, blur = 0 }) => {
  const { fps } = useVideoConfig();
  const d = drift(f, fps, 10, 5);
  return (
    <div style={{ position: "absolute", inset: -24, transform: `translate(${d.x}px, ${d.y}px) scale(1.02)`, filter: blur ? `blur(${blur}px)` : undefined }}>
      <Img src={staticFile("dock/meadow.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </div>
  );
};

const UbinApp: React.FC<{ app: AppDock; s: number }> = ({ app, s }) => {
  if (app.ubin)
    return (
      <div style={{ width: s * 0.82, height: s * 0.82, margin: s * 0.09, borderRadius: s * 0.19, background: `linear-gradient(180deg, #5FE37A 0%, ${app.ubin} 100%)`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 4px 10px rgba(0,0,0,0.18)" }}>
        <Img src={staticFile(app.src)} style={{ width: s * 0.6, height: s * 0.6 }} />
      </div>
    );
  if (app.penuh)
    return <Img src={staticFile(app.src)} style={{ width: s * 0.82, height: s * 0.82, margin: s * 0.09, borderRadius: s * 0.19, boxShadow: "0 4px 10px rgba(0,0,0,0.18)" }} />;
  return <Img src={staticFile(app.src)} style={{ width: s, height: s }} />;
};

/** Pusat ikon ke-i (dasar, tanpa magnifikasi) di layar 1920×1080. */
export const pusatIkonDock = (i: number, n = APP_DOCK.length, adaJendela = false) => {
  const slot = n + (adaJendela ? 1 : 0);
  const lebar = slot * IKON + (slot - 1) * GAP + (adaJendela ? 22 : 0) + 2 * PAD;
  const x0 = 960 - lebar / 2 + PAD;
  const ekstra = adaJendela && i >= n ? 22 : 0;
  return { x: x0 + i * (IKON + GAP) + IKON / 2 + ekstra, y: 1080 - BAWAH - PAD - IKON / 2 }; // motion-ok: tata letak slot dock, bukan waktu
};

export type DockProps = {
  f: number;
  /** frame dock naik dari bawah (autohide) */
  naik?: number;
  /** frame ikon mulai pop satu per satu; undefined = semua sudah ada */
  popMulai?: number;
  /** posisi kursor (layar) untuk magnifikasi; null = tanpa magnifikasi */
  kursor?: { x: number; y: number } | null;
  /** frame klik Premiere (pantul sekali + titik aktif) */
  klikPr?: number;
  /** jendela yang di-minimize (thumbnail di slot kanan) dan frame munculnya */
  jendelaMin?: { node: React.ReactNode; di: number };
  /** opsional (OVERHAUL-v2 C01): frame kursor mendarat di ikon ke-i → ikon memantul 1 → 1,12, tooltip pop, titik running
   *  menyala. Kosong (bawaan) = perilaku lama. */
  mendarat?: number[];
  /** opsional: pantul kecil ikon i di frame `at` (mis. roll 1/8 di ketukan). Kosong (bawaan) = perilaku lama. */
  pantul?: { i: number; at: number; amp?: number }[];
};

export const Dock: React.FC<DockProps> = ({ f, naik = -100, popMulai, kursor = null, klikPr, jendelaMin, mendarat, pantul = [] }) => {
  const n = APP_DOCK.length;
  const ada = jendelaMin !== undefined;
  const y = (1 - move(f, naik, 10, "land")) * (IKON + 60);
  // magnifikasi: gauss terhadap jarak kursor ke pusat dasar, hanya bila kursor di pita dock
  const pita = kursor ? Math.max(0, 1 - Math.max(0, 1080 - BAWAH - PAD - IKON - 40 - kursor.y) / 120) : 0;
  const skala = APP_DOCK.map((_, i) => {
    if (!kursor) return 1;
    const c = pusatIkonDock(i, n, ada);
    const d = (kursor.x - c.x) / (IKON * 1.15);
    return 1 + 0.4 * Math.exp(-d * d) * pita;
  });
  const tip = skala.reduce((b, s, i) => (s > skala[b] ? i : b), 0);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: BAWAH, display: "flex", justifyContent: "center", transform: `translateY(${y}px)` }}>
      <div
        style={{
          position: "relative",
          display: "flex",
          alignItems: "flex-end",
          gap: GAP,
          padding: PAD,
          height: IKON,
          borderRadius: 30,
          background: "rgba(255,255,255,0.24)",
          backdropFilter: "blur(30px) saturate(1.5)",
          border: "1px solid rgba(255,255,255,0.45)",
          boxShadow: "0 18px 40px rgba(0,0,0,0.22)",
        }}
      >
        {APP_DOCK.map((app, i) => {
          const at = popMulai === undefined ? -100 : stagger(i, n, { gap: 4, jitter: 1, seed: 11, start: popMulai });
          const p = popMulai === undefined ? 1 : Math.max(0, pop(f, at, 8, 1.15));
          const s = skala[i];
          const klik = app.id === "premiere" && klikPr !== undefined ? move(f, klikPr, 7, "land") - move(f, klikPr + 7, 9, "heavy") : 0;
          const tiba = mendarat?.[i];
          // opsional: pantul besar saat didarati + pantul kecil per ketukan (0 bila prop kosong = perilaku lama)
          let naikP = tiba !== undefined ? denyut(f, tiba, 3, 7) : 0;
          let besar = 0.12 * naikP;
          for (const q of pantul) if (q.i === i && f >= q.at && f < q.at + 12) {
            const d = denyut(f, q.at, 3, 7);
            naikP += 0.7 * d;
            besar += (q.amp ?? 0.08) * d;
          }
          const aktif = app.id === "finder" || (app.id === "premiere" && klikPr !== undefined && f >= klikPr + 4) || (tiba !== undefined && f >= tiba);
          const nyala = tiba !== undefined && app.id !== "finder" && f >= tiba ? Math.max(0, pop(f, tiba, 8, 1.6)) : 1;
          const tPop = mendarat !== undefined && tiba !== undefined && f >= tiba ? 0.88 + 0.12 * Math.max(0, pop(f, tiba, 8, 1.12)) : 1;
          return (
            <div key={app.id} style={{ position: "relative", width: IKON * s, height: IKON, flexShrink: 0 }}>
              <div style={{ position: "absolute", left: 0, bottom: 0, width: IKON * s, height: IKON * s, transform: `translateY(${-(klik * 0.45 + naikP * 0.22) * IKON}px) scale(${p * (1 + besar)})`, transformOrigin: "50% 100%", opacity: f >= at ? 1 : 0 }}>
                <UbinApp app={app} s={IKON * s} />
              </div>
              {aktif && <div style={{ position: "absolute", left: "50%", bottom: -10, width: 6, height: 6, marginLeft: -3, borderRadius: 3, background: "rgba(20,20,20,0.75)", transform: nyala !== 1 ? `scale(${nyala})` : undefined }} />}
              {kursor && i === tip && s > 1.3 && (
                <div style={{ position: "absolute", left: "50%", bottom: IKON * s + 18, transform: tPop !== 1 ? `translateX(-50%) scale(${tPop})` : "translateX(-50%)", transformOrigin: "50% 100%", padding: "6px 14px", borderRadius: 10, background: "rgba(246,246,246,0.94)", color: "#1D1D1F", fontFamily: TOKENS.fonts.sans, fontSize: 22, fontWeight: 500, whiteSpace: "nowrap", boxShadow: "0 4px 14px rgba(0,0,0,0.2)" }}>
                  {app.nama}
                </div>
              )}
            </div>
          );
        })}
        {ada && (
          <>
            <div style={{ width: 1, height: IKON * 0.9, margin: "0 4px", background: "rgba(255,255,255,0.55)" }} />
            <div style={{ width: IKON, height: IKON, display: "flex", alignItems: "center", justifyContent: "center", opacity: f >= jendelaMin!.di ? 1 : 0 }}>
              <div style={{ borderRadius: 6, overflow: "hidden", boxShadow: "0 3px 8px rgba(0,0,0,0.25)" }}>
                <Mini w={IKON}>{jendelaMin!.node}</Mini>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

// ---------- Panel Premiere digambar ----------
type Baris = [string, string?];
const PANEL_PR: { nama: string; tab: string[]; baris: Baris[]; jenis?: "meter" | "scope" | "tombol" }[] = [
  { nama: "Effect Controls", tab: ["Source", "Lumetri Scopes"], baris: [["fx  Motion"], ["Position", "960.0   540.0"], ["Scale", "100.0"], ["Rotation", "0.0°"], ["Anchor Point", "960.0   540.0"], ["fx  Opacity", "100.0 %"]] },
  { nama: "Lumetri Color", tab: ["Audio Clip Mixer"], baris: [["Basic Correction"], ["Temperature", "0.0"], ["Tint", "0.0"], ["Exposure", "0.0"], ["Contrast", "0.0"], ["Highlights", "0.0"]] },
  { nama: "Essential Graphics", tab: ["Libraries"], baris: [["Browse   Edit"], ["Title 01", "Text"], ["Shape 02", "Shape"], ["Align and Transform"], ["Myriad Pro", "Bold  100"]] },
  { nama: "Audio Track Mixer", tab: ["Metadata"], baris: [], jenis: "meter" },
  { nama: "Lumetri Scopes", tab: ["Effects"], baris: [], jenis: "scope" },
  { nama: "Essential Sound", tab: ["History"], baris: [["Dialogue"], ["Music"], ["SFX"], ["Ambience"]], jenis: "tombol" },
];
const LETAK = [
  { x: 360, y: 170 },
  { x: 1010, y: 120 },
  { x: 600, y: 330 },
  { x: 1180, y: 380 },
  { x: 300, y: 470 },
  { x: 820, y: 520 },
];

const PanelPr: React.FC<{ i: number; f: number }> = ({ i, f }) => {
  const p = PANEL_PR[i];
  const biru = "#4D8EF7";
  return (
    <div style={{ width: 560, height: 340, background: "#232323", borderRadius: 8, overflow: "hidden", fontFamily: TOKENS.fonts.sans, color: "#D6D6D6", boxShadow: "0 24px 60px rgba(0,0,0,0.45)", border: "1px solid #111" }}>
      <div style={{ height: 44, background: "#1B1B1B", display: "flex", alignItems: "flex-end", gap: 22, padding: "0 18px", fontSize: 19 }}>
        <span style={{ paddingBottom: 10, color: "#FFFFFF", borderBottom: `2px solid ${biru}` }}>{p.nama}  ≡</span>
        {p.tab.map((t) => (
          <span key={t} style={{ paddingBottom: 12, color: "#8E8E8E" }}>{t}</span>
        ))}
      </div>
      <div style={{ padding: "14px 20px", fontSize: 20 }}>
        {p.jenis === "meter" ? (
          <div style={{ display: "flex", gap: 34, alignItems: "flex-end", height: 260 }}>
            {["A1", "A2", "A3", "Mix"].map((c, k) => {
              const h = [0.62, 0.48, 0.3, 0.7][k];
              return (
                <div key={c} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
                  <span style={{ fontFamily: TOKENS.fonts.mono, fontSize: 16, color: biru }}>{["-6.0", "-3.2", "-∞", "0.0"][k]}</span>
                  <div style={{ width: 22, height: 170, background: "#111", borderRadius: 3, display: "flex", alignItems: "flex-end" }}>
                    <div style={{ width: "100%", height: `${h * 100}%`, background: "linear-gradient(0deg, #2FB34A 0%, #2FB34A 70%, #E8C32A 88%, #E4483B 100%)", borderRadius: 3 }} />
                  </div>
                  <span style={{ fontSize: 17 }}>{c}</span>
                </div>
              );
            })}
          </div>
        ) : p.jenis === "scope" ? (
          <svg width="520" height="260" viewBox="0 0 520 260">
            <rect width="520" height="260" fill="#111" />
            {[52, 104, 156, 208].map((y) => (
              <line key={y} x1="0" x2="520" y1={y} y2={y} stroke="#333" />
            ))}
            {Array.from({ length: 260 }, (_, k) => {
              const x = k * 2; // motion-ok: sumbu x waveform, bukan waktu
              const y = 130 + 70 * Math.sin(k * 0.07) * acakIndeks(3, k) + 40 * (acakIndeks(5, k) - 0.5);
              return <circle key={k} cx={x} cy={y} r="1.4" fill={["#5BE37D", "#5B9BFF", "#FF6A5B"][k % 3]} opacity="0.7" />;
            })}
          </svg>
        ) : (
          p.baris.map(([k, v], j) => (
            <div key={j} style={{ display: "flex", justifyContent: "space-between", height: 42, alignItems: "center", borderBottom: "1px solid #2E2E2E" }}>
              <span style={{ fontWeight: v ? 400 : 600, color: v ? "#D6D6D6" : "#FFFFFF" }}>{k}</span>
              {v && (
                <span style={{ display: "inline-flex", alignItems: "center", gap: 14 }}>
                  <span style={{ fontFamily: TOKENS.fonts.mono, color: biru, fontSize: 18 }}>{v}</span>
                  {i === 0 && <span style={{ width: 11, height: 11, background: "#C8C8C8", transform: "rotate(45deg)" }} />}
                </span>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};

/** Tumpukan panel Premiere mulai `mulai`, tiap 4–5 f; panel berikut lebih besar (lebih dekat kamera). */
export const TumpukanPremiere: React.FC<{ f: number; mulai: number; jumlah?: number }> = ({ f, mulai, jumlah = PANEL_PR.length }) => (
  <>
    {Array.from({ length: jumlah }, (_, i) => {
      const at = stagger(i, jumlah, { gap: 4.5, jitter: 0.6, seed: 4, start: mulai });
      const m = move(f, at, 6, "land");
      if (f < at) return null;
      const rot = (acakIndeks(9, i) * 2 - 1) * 3;
      const s = 0.92 + 0.07 * i; // motion-ok: skala kedalaman per lapis, bukan jeda waktu
      return (
        <div key={i} style={{ position: "absolute", left: LETAK[i].x, top: LETAK[i].y, transform: `translateY(${(1 - m) * 70}px) rotate(${rot}deg) scale(${s * (0.9 + 0.1 * m)})`, transformOrigin: "50% 50%" }}>
          <PanelPr i={i} f={f} />
        </div>
      );
    })}
  </>
);

export type DockMacProps = {
  /** frame dock naik */
  naik?: number;
  /** frame ikon mulai pop; undefined = ikon sudah ada (dock datang dari minimize) */
  popMulai?: number;
  /** jalur kursor You (layar); default menyapu dari kiri ke Pr */
  jalur?: TitikKursor[];
  /** frame klik Pr */
  klikPr?: number;
  /** frame panel Premiere mulai bertumpuk */
  panelMulai?: number;
  jendelaMin?: { node: React.ReactNode; di: number };
  f?: number;
};

export const DockMac: React.FC<DockMacProps> = ({ naik = 0, popMulai = 6, jalur, klikPr = 60, panelMulai, jendelaMin, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const pr = pusatIkonDock(3, APP_DOCK.length, jendelaMin !== undefined);
  const j = jalur ?? [
    { x: 220, y: 620, at: 0 },
    { x: pusatIkonDock(0).x - 40, y: pr.y - 24, at: 20, dur: 14 },
    { x: pr.x + 6, y: pr.y - 24, at: 36, dur: 20 },
  ];
  const kp = posKursor(j, f, fps);
  return (
    <BlokAkar latar="#6E9BD1">
      <DesktopFoto f={f} />
      {panelMulai !== undefined && <TumpukanPremiere f={f} mulai={panelMulai} />}
      <Dock f={f} naik={naik} popMulai={popMulai} kursor={kp} klikPr={klikPr} jendelaMin={jendelaMin} />
      <KursorKolab akar={false} f={f} nama="You" jalur={j} klik={[klikPr]} skala={2.2} />
    </BlokAkar>
  );
};

export type DesktopMinimizeProps = {
  /** jendela app (node 1920×1080) yang di-minimize */
  jendela: React.ReactNode;
  /** frame mulai minimize */
  mulai?: number;
  /** durasi genie (f, accelerate) */
  durasi?: number;
  f?: number;
};

/** Genie sederhana: jendela menyempit di bawah lebih dulu (clip trapesium) sambil mengecil dan meluncur ke slot dock. */
export const DesktopMinimize: React.FC<DesktopMinimizeProps> = ({ jendela, mulai = 6, durasi = 10, f: fProp }) => {
  const f = useF(fProp);
  const p = move(f, mulai, durasi, "leave");
  const slot = pusatIkonDock(APP_DOCK.length, APP_DOCK.length, true);
  const s = lerp(1, IKON / 1920, p);
  const cx = lerp(960, slot.x, Math.min(1, p * 1.15));
  const cy = lerp(540, slot.y, p);
  const sempit = Math.min(1, p * 1.6) * 38; // % sisi bawah yang menyempit
  return (
    <BlokAkar latar="#6E9BD1">
      <DesktopFoto f={f} />
      <Dock f={f} naik={mulai - 4} jendelaMin={{ node: jendela, di: mulai + durasi }} />
      {p < 1 && (
        <div
          style={{
            position: "absolute",
            left: cx - 960 * s,
            top: cy - 540 * s,
            width: 1920,
            height: 1080,
            transformOrigin: "0 0",
            transform: `scale(${s})`,
            clipPath: `polygon(0 0, 100% 0, ${100 - sempit}% 100%, ${sempit}% 100%)`,
            borderRadius: 12,
            overflow: "hidden",
            boxShadow: "0 30px 80px rgba(0,0,0,0.35)",
          }}
        >
          {jendela}
        </div>
      )}
    </BlokAkar>
  );
};
