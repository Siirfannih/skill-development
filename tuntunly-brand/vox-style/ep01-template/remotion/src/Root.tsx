import React from "react";
import { Composition } from "remotion";
import { Video } from "./ep01/Video";
import { ADEGAN, DURASI_F } from "./ep01/data";
import { KANVAS } from "../../kit/tokens";

// Ep01 = video penuh. Ep01-<adegan> = satu adegan (+ ekor transisi) untuk revisi per adegan.
export const Root: React.FC = () => (
  <>
    <Composition id="Ep01" component={Video} durationInFrames={DURASI_F} fps={KANVAS.fps} width={KANVAS.w} height={KANVAS.h} defaultProps={{ mulaiF: 0, tanpaTeks: false }} />
    <Composition id="Ep01TanpaTeks" component={Video} durationInFrames={DURASI_F} fps={KANVAS.fps} width={KANVAS.w} height={KANVAS.h} defaultProps={{ mulaiF: 0, tanpaTeks: true }} />
    {ADEGAN.map((a, i) => {
      const akhir = i + 1 < ADEGAN.length ? ADEGAN[i + 1].mulaiF + 18 : DURASI_F;
      return (
        <Composition key={a.id} id={`Ep01-${a.id}`} component={Video} durationInFrames={akhir - a.mulaiF} fps={KANVAS.fps} width={KANVAS.w} height={KANVAS.h} defaultProps={{ mulaiF: a.mulaiF, tanpaTeks: false }} />
      );
    })}
  </>
);
