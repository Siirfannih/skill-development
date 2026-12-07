import React from "react";
import { Composition, registerRoot } from "remotion";
import { BlurDemo, DriftDemo, FotoDiam, FotoDrift, KursorDemo, MosaikDemo, TalkingHeadDemo } from "./Demo";

const p = { width: 1920, height: 1080, fps: 30, durationInFrames: 150 } as const;
const Root: React.FC = () => (
  <>
    <Composition id="KursorDemo" component={KursorDemo} {...p} />
    <Composition id="DriftDemo" component={DriftDemo} {...p} />
    <Composition id="MosaikDemo" component={MosaikDemo} {...p} />
    <Composition id="BlurDemo" component={BlurDemo} {...p} />
    <Composition id="TalkingHeadDemo" component={TalkingHeadDemo} {...p} />
    <Composition id="FotoPush" component={FotoDrift} {...p} defaultProps={{ mode: "pushIn" as const }} />
    <Composition id="FotoParallax" component={FotoDrift} {...p} defaultProps={{ mode: "parallax" as const }} />
    <Composition id="FotoPushKuat" component={FotoDrift} {...p} defaultProps={{ mode: "pushIn" as const, ke: 1.1 }} />
    <Composition id="FotoDiam" component={FotoDiam} {...p} />
  </>
);
registerRoot(Root);
