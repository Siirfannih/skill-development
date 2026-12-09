// Kamera.tsx — adaptor Remotion tipis untuk rig kamera 3D ala After Effects. Membaca spec yang SAMA dengan HyperFrames
// (spec/kamera-preset.json + spec/kurva.json) dan matematika yang sama (adaptor/inti/kamera_inti.js): kamera dua simpul
// (posisi + Point of Interest), lensa mm, depth of field, lapis 3D. Gerak C.. / L.. di Remotion = di HyperFrames.
// Keadaan = fungsi murni frame/fps (aman untuk render paralel).
//
//   <Kamera lensa={35} awal={{ rotY: -12, bukaan: 45 }}
//           gerak={[{ kode: "L01", mulai: 0.2, durasi: 5.6, param: { sudut: 24 } }, { kode: "L02", mulai: 1.6, param: { fokus: 1867 } }]}>
//     <Lapis z={2600} penuh={1.5}><Latar /></Lapis>          // z + = menjauh (koordinat AE, px)
//     <Lapis z={0}><Subjek /></Lapis>                        // POI bawaan
//     <Lapis z={-450} kompensasi ry={-8}><TeksDunia /></Lapis>
//   </Kamera>
//
// Events untuk audio: jalurKamera(gerak, awal, { lebar, tinggi }).events(fps) = event kamera netral yang sama dengan
// adaptor/hyperframes/events_export.js.
import React, { createContext, useContext, useMemo } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import presetSpec from "../../spec/kamera-preset.json";
import kurvaSpec from "../../spec/kurva.json";
// eslint-disable-next-line @typescript-eslint/no-var-requires
const I = require("../inti/kamera_inti.js");

export type Keadaan = {
  x: number; y: number; z: number; zoom: number; rotX: number; rotY: number; roll: number; pan: number; tilt: number;
  lensa: number; fokus: number; bukaan: number; blur: number;
};
export type KunciManual = Partial<Keadaan> & { t: number; ease?: string; lompat?: boolean; potong?: boolean };
export type GerakKamera =
  | { kode: string; mulai: number; durasi?: number; param?: Record<string, number>; bebas?: boolean }
  | { kunci: KunciManual[]; kelas?: string };
export type OpsiJalur = { lebar?: number; tinggi?: number; drift?: { amp: number; seed?: number } };

export const jalurKamera = (gerak: GerakKamera[], awal?: Partial<Keadaan>, opsi?: OpsiJalur) => {
  const j = I.buatJalur(presetSpec, kurvaSpec, awal, opsi);
  for (const g of gerak) {
    if ("kode" in g) j.preset(g.kode, g.mulai, { durasi: g.durasi, param: g.param, bebas: g.bebas });
    else j.kunciManual(g.kunci, g.kelas);
  }
  return j;
};

type Ctx = { jalur: any; cam: any; s: Keadaan };
const KameraCtx = createContext<Ctx | null>(null);

export const Kamera: React.FC<{
  gerak: GerakKamera[]; lensa?: number; awal?: Partial<Keadaan>; drift?: { amp: number; seed?: number }; children: React.ReactNode;
}> = ({ gerak, lensa, awal, drift, children }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const jalur = useMemo(
    () => jalurKamera(gerak, { ...(awal || {}), ...(lensa != null ? { lensa } : {}) }, { lebar: width, tinggi: height, drift }),
    [gerak, awal, lensa, width, height, drift],
  );
  const s: Keadaan = jalur.keadaan(frame / fps);
  const cam = I.kamera(s, width, height, jalur);
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", perspective: cam.Z, perspectiveOrigin: "50% 50%" }}>
      <div style={{ position: "absolute", inset: 0, transformStyle: "preserve-3d", transformOrigin: "50% 50%", transform: I.cssDunia(cam) }}>
        <KameraCtx.Provider value={{ jalur, cam, s }}>{children}</KameraCtx.Provider>
      </div>
    </div>
  );
};

/**
 * Lapis 3D (layer AE). z/x/y px koordinat AE berpusat (z + = menjauh); rx/ry/rz derajat; jangkar = anchor point
 * (CSS transform-origin); kompensasi = tampil 100 % di kamera bawaan; penuh = latar penutup frame (kompensasi + overscan);
 * dof false = selalu tajam (footage: pakai false bila tidak ingin CSS filter pada video).
 */
export const Lapis: React.FC<{
  z: number; x?: number; y?: number; rx?: number; ry?: number; rz?: number; skala?: number; jangkar?: string;
  kompensasi?: boolean; penuh?: boolean | number; dof?: boolean; children: React.ReactNode;
}> = ({ z, x = 0, y = 0, rx = 0, ry = 0, rz = 0, skala = 1, jangkar = "50% 50%", kompensasi, penuh, dof = true, children }) => {
  const ctx = useContext(KameraCtx);
  if (!ctx) throw new Error("Lapis harus berada di dalam <Kamera>");
  const L = {
    x, y, z, rx, ry, rz, skala, kompensasi: !!penuh || !!kompensasi,
    overscan: penuh === true ? I.OVERSCAN_PENUH : typeof penuh === "number" ? penuh : 1,
  };
  const info = I.infoLapis(L, ctx.cam, ctx.s, ctx.jalur);
  return (
    <div style={{ position: "absolute", inset: 0, transformOrigin: jangkar, transform: I.cssLapis(L, ctx.jalur),
      visibility: info.terlihat ? "visible" : "hidden", filter: dof && info.blur_lokal > 0 ? `blur(${info.blur_lokal}px)` : "none" }}>
      {children}
    </div>
  );
};
