import React from "react";
import { Composition, registerRoot } from "remotion";
import { KartuDemo, PanggungDemo, SplitDemo, SplitDemo2, SwapDemo } from "./Demo";

const p = { width: 1920, height: 1080, fps: 30, durationInFrames: 150 } as const;
const Root: React.FC = () => (
  <>
    <Composition id="SplitDemo" component={SplitDemo} {...p} />
    <Composition id="SplitDemo2" component={SplitDemo2} {...p} />
    <Composition id="KartuDemo" component={KartuDemo} {...p} />
    <Composition id="PanggungDemo" component={PanggungDemo} {...p} />
    <Composition id="SwapDemo" component={SwapDemo} {...p} />
  </>
);
registerRoot(Root);
