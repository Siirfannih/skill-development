import React from 'react';
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';

// R8 · C19 drift: tahan > 1 dtk tetap hidup (dorong pelan), kembali ke 1 saat kamera adegan menarik mundur
const SeqDrift: React.FC<{ keys: number[]; scales: number[]; children: React.ReactNode }> = ({ keys, scales, children }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, keys, scales, { easing: Easing.bezier(0.45, 0, 0.55, 1), extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: '50% 47%' }}>{children}</AbsoluteFill>;
};
import { V2_TIMELINE, VO_START } from './shared';
import { TimeMap, type TimeAnchor } from './TimeMap';
import { DotMaskIn } from './dotMask';
import { SeqWhipIn, SeqWhipOut } from './whip';
import { V01ToolsOpener } from './V01ToolsOpener';
import { V02StartMessy } from './V02StartMessy';
import { V03EmptySurfaces } from './V03EmptySurfaces';
import { V04BounceAndChaos } from './V04BounceAndChaos';
import { V05StaticAndClaudeDeadEnd } from './V05StaticAndClaudeDeadEnd';
import { V06NotWeakAndChain } from './V06NotWeakAndChain';
import { V07MeetTuntunly } from './V07MeetTuntunly';
import { V08RealCanvasSimulation } from './V08RealCanvasSimulation';
import { V09InteractiveProcess } from './V09InteractiveProcess';
import { V10ClosingTypographyAndCta } from './V10ClosingTypographyAndCta';

export const TuntunlyCanvasV2: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* R7b: VO v5 (naskah disetujui Irfan), suara asli utuh, mulai f45 */}
      <Sequence from={VO_START}>
        <Audio src={staticFile('vo/tuntunly_canvas_vo_megan_v5.mp3')} />
      </Sequence>
      <Sequence from={V2_TIMELINE.V01.from} durationInFrames={V2_TIMELINE.V01.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V01.duration, V2_TIMELINE.V01.src]]}>
          <V01ToolsOpener />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V02.from} durationInFrames={V2_TIMELINE.V02.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V02.duration, V2_TIMELINE.V02.src]]}>
          <V02StartMessy />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V03.from} durationInFrames={V2_TIMELINE.V03.duration}>
        <DotMaskIn>
          <TimeMap anchors={[[0, 0], [V2_TIMELINE.V03.duration, V2_TIMELINE.V03.src]]}>
            <V03EmptySurfaces />
          </TimeMap>
        </DotMaskIn>
      </Sequence>
      <Sequence from={V2_TIMELINE.V04.from} durationInFrames={V2_TIMELINE.V04.duration}>
        <TimeMap anchors={V2_TIMELINE.V04.anchors as unknown as TimeAnchor[]}>
          <V04BounceAndChaos />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V05.from} durationInFrames={V2_TIMELINE.V05.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V05.duration, V2_TIMELINE.V05.src]]}>
          <V05StaticAndClaudeDeadEnd />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V06.from} durationInFrames={V2_TIMELINE.V06.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V06.duration, V2_TIMELINE.V06.src]]}>
          <V06NotWeakAndChain />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V07.from} durationInFrames={V2_TIMELINE.V07.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V07.duration, V2_TIMELINE.V07.src]]}>
          <V07MeetTuntunly />
        </TimeMap>
      </Sequence>
      <Sequence from={V2_TIMELINE.V08.from} durationInFrames={V2_TIMELINE.V08.duration}>
        <SeqWhipOut start={V2_TIMELINE.V08.duration - 7} bg="#F9F7F3">
          <TimeMap anchors={[[0, 0], [V2_TIMELINE.V08.duration, V2_TIMELINE.V08.src]]}>
            <V08RealCanvasSimulation />
          </TimeMap>
        </SeqWhipOut>
      </Sequence>
      <Sequence from={V2_TIMELINE.V09.from} durationInFrames={V2_TIMELINE.V09.duration}>
        <SeqWhipIn bg="#F9F7F3">
          <SeqDrift keys={[0, 124, 158]} scales={[1, 1.07, 1]}>
            <TimeMap anchors={[[0, 0], [V2_TIMELINE.V09.duration, V2_TIMELINE.V09.src]]}>
              <V09InteractiveProcess />
            </TimeMap>
          </SeqDrift>
        </SeqWhipIn>
      </Sequence>
      <Sequence from={V2_TIMELINE.V10.from} durationInFrames={V2_TIMELINE.V10.duration}>
        <TimeMap anchors={[[0, 0], [V2_TIMELINE.V10.duration, V2_TIMELINE.V10.src]]}>
          <V10ClosingTypographyAndCta />
        </TimeMap>
      </Sequence>
    </AbsoluteFill>
  );
};
