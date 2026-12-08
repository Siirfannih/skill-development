// WhipArah · whip pan + motion blur ke 8 arah (C07/X06).
// - Arah kardinal + kurva "whip" (bawaan): membungkus WhipPanTransition toolkit apa adanya (pita satu kamera, regang,
//   geser RGB, cut tersembunyi di frame tercepat).
// - Arah diagonal atau kurva lain: dua lapis MotionBlurWrapper toolkit dengan pose dari kurva; blur searah dihitung dari
//   kecepatan (shutter 200°), jadi arah miring tetap tercoreng searah gerak. Diagonal: B menimpa dari sudut, A terdorong.
import React from "react";
import { WhipPanTransition, type WhipStyle } from "../../toolkit/inti/ae-primitives/transisi/WhipPanTransition";
import { MotionBlurWrapper } from "../../toolkit/inti/ae-primitives/kamera/MotionBlurWrapper";
import { WHIP, type WhipIntensity } from "../../toolkit/inti/ae-primitives/presets";
import { PENUH, diagonal, geserPenuh, keWhip, useWaktu, type TransisiProps } from "./waktu";

export type WhipArahProps = TransisiProps & {
  intensitas?: WhipIntensity;
  /** "strip" = A dan B satu pita; "tumpang" = B meluncur di atas A (hanya jalur kardinal toolkit) */
  gaya?: WhipStyle;
  /** matikan geser RGB */
  tanpaChroma?: boolean;
};

export const WhipArah: React.FC<WhipArahProps> = ({ a, b, arah = "kiri", intensitas = "normal", gaya = "strip", tanpaChroma = false, ...w }) => {
  const { cur, W, H, D, lf, eDi } = useWaktu(w, 8, "whip");
  const kardinal = keWhip(arah);
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;

  if (kardinal && (w.kurva ?? "whip") === "whip") {
    // frame internal WhipPan = useCurrentFrame() − at = lf
    return (
      <WhipPanTransition outgoing={a} incoming={b} at={cur - lf} durationInFrames={D} direction={kardinal}
        intensity={intensitas} gaya={gaya} noChroma={tanpaChroma} />
    );
  }

  const I = WHIP[intensitas];
  const g = geserPenuh(arah, W, H);
  // pose sebagai fungsi frame nyata; frame lokal = lf + (x − cur) supaya kecepatan tetap benar di mode `p`
  const u = (x: number) => eDi(lf + (x - cur));
  // diagonal: pita diagonal membuka dua kuadran kosong, jadi B menimpa dari sudut dan A hanya terdorong sedikit sambil
  // membesar 1 + 2·dorong (tepinya tetap menutup frame); kardinal: satu pita A–B
  const dorong = 0.12;
  const poseA = (x: number) => diagonal(arah)
    ? { x: g.x * dorong * u(x), y: g.y * dorong * u(x), scale: 1 + 2 * dorong * u(x) }
    : { x: g.x * u(x), y: g.y * u(x) };
  const poseB = (x: number) => ({ x: g.x * (u(x) - 1), y: g.y * (u(x) - 1) });
  const chroma = tanpaChroma ? 0 : 0.01;
  return (
    <div style={{ ...PENUH, overflow: "hidden" }}>
      <MotionBlurWrapper pose={poseA} fill opaque shutter={I.shutter} maxBlur={I.maxBlur} chromaRatio={chroma} maxChroma={I.maxChroma}>
        <div style={PENUH}>{a}</div>
      </MotionBlurWrapper>
      <MotionBlurWrapper pose={poseB} fill opaque shutter={I.shutter} maxBlur={I.maxBlur} chromaRatio={chroma} maxChroma={I.maxChroma}>
        <div style={PENUH}>{b}</div>
      </MotionBlurWrapper>
    </div>
  );
};
