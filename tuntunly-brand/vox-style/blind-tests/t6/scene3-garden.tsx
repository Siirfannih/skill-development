// Adegan 3: anak menyiram tanaman dengan gembor di halaman rumah, sore hari. Templat OutdoorHero (mood dusk) + pourIt.
import React from "react";
import { shot, Shot, Cast, pourIt, rest, withPose, Plant, Stream, Facade, Tree, POSES, type Pose } from "../lib";
import { CAN, Can } from "./props";

const Scene: React.FC = () => {
  const L = shot("OutdoorHero", { mood: "dusk", names: ["anak"] });
  const H = L.hero.height;
  const kid = { ...L.hero, build: "slim" as const, pose: { ...POSES.stand, head: 8, look: 0.9, eyes: "down" as const, smile: true } as Pose };
  const plantX = kid.x + 0.34 * H, plantSize = 0.27 * H;
  const target = { x: plantX, y: kid.y - 0.25 * H };
  const p = pourIt(kid, "R", CAN, { target, size: 0.16 * H, tilt: 36 });
  const r = rest(withPose(kid, p.pose), "L", kid.x - 0.09 * H, kid.y - 0.42 * H);
  return (
    <Shot layout={L} contacts={[...p.contacts, ...r.contacts]} caption="Sore di halaman"
      bg={<>
        <Facade x={190} y={L.planes.far} size={640} floors={2} depth={2} color="cream" />
        <Tree x={960} y={L.planes.mid} size={560} depth={1} simple />
      </>}>
      <Cast people={[{ ...kid, pose: r.pose, top: "tee", topColor: "orange", bottom: "pants", bottomColor: "forest", skin: "brown", hairStyle: "short", shadow: true }]}>
        <Plant x={plantX} y={kid.y} size={plantSize} color="burnt" />
        <Stream from={p.stream.from} to={p.stream.to} width={14} />
        <Can {...p.place} />
      </Cast>
    </Shot>
  );
};
export const SHEETS = [{ name: "scene3-garden", w: 1080, h: 1920, render: () => <Scene /> }];
