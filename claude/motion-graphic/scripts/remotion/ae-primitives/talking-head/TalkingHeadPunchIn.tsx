// TalkingHeadPunchIn.tsx — punch-in halus pada beat, dikunci ke frame yang DIBERIKAN lewat props (mis. frame transien/penekanan
// dari peta_beat). Komponen ini TIDAK mendengarkan audio dan tidak memutuskan beat sendiri.
// DEFAULT, bukan aturan: puncak 1,07 (rentang yang masuk akal 1,05–1,10), naik 4 f (snappyOut), turun 16 f (drift).
// Beat yang berdekatan tidak menumpuk: diambil nilai terbesar, jadi skala selalu di [1, puncak].
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { speedMove } from "../inti/SpeedGraphEase";
import { CURVE } from "../presets";

export type PunchOpsi = {
  /** frame beat (relatif komposisi/Sequence) */
  beat: number[];
  puncak?: number;
  naik?: number;
  turun?: number;
};
export const PUNCH_BAWAAN = { puncak: 1.07, naik: 4, turun: 16 } as const;

/** Skala pada `frame`. Murni. */
export const skalaPunch = (frame: number, o: PunchOpsi) => {
  const puncak = o.puncak ?? PUNCH_BAWAAN.puncak, naik = o.naik ?? PUNCH_BAWAAN.naik, turun = o.turun ?? PUNCH_BAWAAN.turun;
  let e = 0;
  for (const b of o.beat) {
    const k = frame - b;
    if (k < 0 || k > naik + turun) continue;
    const v = k <= naik ? speedMove(k, 0, naik, "snappyOut")
      : 1 - interpolate(k, [naik, naik + turun], [0, 1], { easing: CURVE.drift, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    e = Math.max(e, v);
  }
  return 1 + (puncak - 1) * e;
};

export type TalkingHeadPunchInProps = PunchOpsi & {
  /** titik tumpu zoom, 0..1 dari frame (mis. pusat wajah); bawaan 50 % × 40 % */
  tumpu?: { x: number; y: number };
  children: React.ReactNode;
};

export const TalkingHeadPunchIn: React.FC<TalkingHeadPunchInProps> = ({ tumpu = { x: 0.5, y: 0.4 }, children, ...o }) => {
  const frame = useCurrentFrame();
  const s = skalaPunch(frame, o);
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: `${tumpu.x * 100}% ${tumpu.y * 100}%`, transform: `scale(${s})`, willChange: "transform" }}>{children}</div>
    </div>
  );
};
