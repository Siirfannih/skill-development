import React from 'react';
import { Composition } from 'remotion';
import { CANVAS } from './components';
import { CanvasFonts } from './lib/fonts';
import { StarterCheck } from './scenes/StarterCheck';
import { TuntunlyCanvasLaunch } from './TuntunlyCanvasLaunch';
import { TuntunlyCanvasV2 } from './v2/TuntunlyCanvasV2';

export const Root: React.FC = () => {
  return (
    <>
      <CanvasFonts />
      <Composition
        id="TuntunlyCanvasV2"
        component={TuntunlyCanvasV2}
        durationInFrames={CANVAS.v2TotalFrames}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
      />
      <Composition
        id="TuntunlyCanvasLaunch"
        component={TuntunlyCanvasLaunch}
        durationInFrames={CANVAS.totalFrames}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
      />
      <Composition
        id="StarterCheck"
        component={StarterCheck}
        durationInFrames={90}
        fps={CANVAS.fps}
        width={CANVAS.width}
        height={CANVAS.height}
      />
    </>
  );
};
