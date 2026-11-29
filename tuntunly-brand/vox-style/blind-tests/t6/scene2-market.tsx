// Adegan 2: pedagang pasar menimbang cabai lalu memberikannya ke pembeli dalam kantong plastik. Templat Exchange + counter (Cart).
import React from "react";
import { shot, Shot, Cast, exchange, rest, withPose, POSES, type Pose } from "../lib";
import { PBAG, PBag, Scale, Chili } from "./props";

const side = (o: Partial<Pose> = {}): Pose => ({ ...POSES.stand, view: "side", look: 1, ...o });
import { Cart } from "../lib";

const Scene: React.FC = () => {
  const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual", "pembeli"] });
  const H = L.hero.height, top = L.surface!.y;
  const g = { ...L.hero, build: "broad" as const, pose: side({ head: 6, eyes: "down" }) };
  const r = { ...L.partner!, build: "slim" as const, pose: side({ smile: true }) };
  const ex = exchange(PBAG, g, r, { from: "grip", to: "belly", size: 0.1 * H, at: { x: L.prop.x - 25, y: top - 0.27 * H } });
  const a = rest(withPose(g, ex.giver), "L", g.x + 0.03 * H, top + 4);
  const b = rest(withPose(r, ex.receiver), "L", r.x - 0.03 * r.height, top + 4);
  const sc = { x: 330, y: top + 4, size: 0.11 * H };
  return (
    <Shot layout={L} contacts={[...ex.contacts, ...a.contacts, ...b.contacts]} caption="Seperempat kilo">
      <Cast people={[
        { ...g, pose: a.pose, top: "shirt", topColor: "forest", collarColor: "cream", skin: "tan", hairStyle: "buzz", name: "penjual" },
        { ...r, pose: b.pose, top: "sweater", topColor: "pink", skin: "light", hairStyle: "bun", hair: "brown", name: "pembeli" },
      ]}>
        <Cart x0={-40} x1={1120} top={top} bottom={1960} color="sky" />
        <Scale {...sc} />
        <Chili x={sc.x} y={sc.y - 1.04 * sc.size} size={0.075 * H} />
        <PBag {...ex.place} hero />
      </Cast>
    </Shot>
  );
};
export const SHEETS = [{ name: "scene2-market", w: 1080, h: 1920, render: () => <Scene /> }];
