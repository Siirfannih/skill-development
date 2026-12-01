import React from 'react';
import { Sequence } from 'remotion';
import { S01OpeningHandoffs } from './scenes/S01OpeningHandoffs';
import { S02StaticStops } from './scenes/S02StaticStops';
import { S03EndToEndFlow } from './scenes/S03EndToEndFlow';
import { S04ByoAiMcp } from './scenes/S04ByoAiMcp';
import { S05TasteGatesAndProcess } from './scenes/S05TasteGatesAndProcess';
import { S06PersonaCrescendo } from './scenes/S06PersonaCrescendo';

/**
 * Authoritative 71.0s (2,130 frames @ 30fps) timeline from SCRIPT.md & beats-r1.json:
 *   S01: f0    .. f342  (342f)
 *   S02: f342  .. f636  (294f)
 *   S03: f636  .. f957  (321f)
 *   S04: f957  .. f1410 (453f)
 *   S05: f1410 .. f1719 (309f)
 *   S06: f1719 .. f2130 (411f)
 */
export const TuntunlyCanvasLaunch: React.FC = () => {
  return (
    <>
      <Sequence from={0} durationInFrames={342} name="S01-OpeningHandoffs">
        <S01OpeningHandoffs />
      </Sequence>
      <Sequence from={342} durationInFrames={294} name="S02-StaticStops">
        <S02StaticStops />
      </Sequence>
      <Sequence from={636} durationInFrames={321} name="S03-EndToEndFlow">
        <S03EndToEndFlow />
      </Sequence>
      <Sequence from={957} durationInFrames={453} name="S04-ByoAiMcp">
        <S04ByoAiMcp />
      </Sequence>
      <Sequence from={1410} durationInFrames={309} name="S05-TasteGatesAndProcess">
        <S05TasteGatesAndProcess />
      </Sequence>
      <Sequence from={1719} durationInFrames={411} name="S06-PersonaCrescendo">
        <S06PersonaCrescendo />
      </Sequence>
    </>
  );
};
