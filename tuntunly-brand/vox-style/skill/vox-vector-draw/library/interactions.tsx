// library/interactions.tsx: the interaction sheet (handover, pouring, carrying, pointing, parent + child, elder + child),
// each a real 9:16 shot assembled the easy-mode way, nested 560 px wide.
import React from "react";
import { shot, Shot, exchange, rest, withPose } from "../lib";
import { Cast, person, act, sizeFor } from "./cast";
import { holdHands, BodyAnchors } from "./interact";
import { Parcel, PARCEL, Calendar, Plate, PLATE } from "./props";
import { Basket } from "../lib/props";
import { Cup, CUP, PITCHER, Stream } from "../lib/props";
import { propPoint } from "../lib/prop";
import { Window } from "../lib/scene";
import { Tree, Facade } from "../lib/outdoor";
import { tuntunly as T } from "../lib/themes/tuntunly";

type N = { x: number; y: number; width: number };
const Handover: React.FC<{ n?: N }> = ({ n }) => {
  const L = shot("Exchange", { mood: "indoor", names: ["kurir", "penerima"], text: "none" });
  const a = person("budi", L.hero, { view: "side", outfit: "kurir", fill: true }), b = person("rina", L.partner!, { view: "side", fill: true });
  const ex = exchange(PARCEL, a, b, { from: "gripL", to: "gripR", size: sizeFor(PARCEL, a.height!) });
  return <Shot layout={L} nested={n} contacts={ex.contacts}><Cast people={[{ ...a, pose: ex.giver }, { ...b, pose: ex.receiver }]}><Parcel {...ex.place} hero /></Cast></Shot>;
};
const Pouring: React.FC<{ n?: N }> = ({ n }) => {
  const L = shot("HeroAtWork", { mood: "indoor", names: ["andi"], text: "none" });
  const p = person("andi", L.hero, { view: "side", fill: true });
  const top = L.surface!.y, cup = { x: L.prop.x + 0.03 * L.w, y: top + 4, size: sizeFor(CUP, p.height!) };
  const a = act(p, "pour", { target: { x: cup.x, y: top - 0.1 * p.height! } });
  const r = rest(withPose(p, a.who.pose), "L", p.x + 0.05 * p.height!, top + 4);
  return (
    <Shot layout={L} nested={n} contacts={[...a.contacts, ...r.contacts]}>
      <Cast people={[{ ...a.who, pose: r.pose }]}>
        <rect x={-20} y={top} width={L.w + 40} height={L.h} fill={T.cloth.sand.base} />
        <rect x={-20} y={top} width={L.w + 40} height={14} fill={T.cloth.sand.light} />
        <Cup {...cup} />{a.item}
        {a.place ? <Stream from={propPoint(PITCHER, a.place, "spout")} to={{ x: cup.x, y: top - 0.05 * p.height! }} width={9} color={T.cloth.cream.base} /> : null}
      </Cast>
    </Shot>
  );
};
const Carrying: React.FC<{ n?: N }> = ({ n }) => {
  const L = shot("OutdoorHero", { mood: "day", names: ["rina"], text: "none" });
  const a = act(person("rina", L.hero, { view: "side", fill: true }), "carry", { prop: Basket });
  return <Shot layout={L} nested={n} contacts={a.contacts} bg={<><Facade x={200} y={L.planes.far} size={600} depth={2} /><Tree x={950} y={L.planes.mid} size={520} depth={1} simple /></>}><Cast people={[a.who]}>{a.item}</Cast></Shot>;
};
const Pointing: React.FC<{ n?: N }> = ({ n }) => {
  // HeroFull, not HeroMedium: a pointing arm needs the width of the frame; the target hangs at shoulder height opposite
  const L = shot("HeroFull", { mood: "indoor", names: ["sari"], text: "none" });
  const p = person("sari", L.hero, { view: "3q", outfit: "guru", fill: true });
  const H = L.hero.height, cal = { x: 0.8 * L.w, y: L.hero.y - 0.62 * H, size: 0.24 * H };
  const a = act(p, "point", { target: { x: cal.x, y: cal.y - 0.06 * H } });
  return <Shot layout={L} nested={n} bg={<Calendar {...cal} />}><Cast people={[a.who]} /></Shot>;
};
const ParentChild: React.FC<{ n?: N }> = ({ n }) => {
  const L = shot("Pair", { mood: "day", names: ["ibu", "anak"], text: "none" });
  const ibu = { ...person("rina", L.hero, { view: "3q" }), allowTouch: true };
  const anak = { ...person("ayu", { ...L.partner!, x: L.hero.x + 0.3 * L.w, y: L.hero.y }, { view: "3q", flip: true }), allowTouch: true };
  const h = holdHands(ibu, anak);
  return <Shot layout={L} nested={n} contacts={h.contacts} bg={<Window x={0.75 * L.w} y={L.planes.far - 0.2 * L.hero.height} size={280} />}>
    <Cast people={[{ ...ibu, pose: h.a }, { ...anak, pose: { ...h.b, smile: true } }]} /><BodyAnchors list={[h.body]} /></Shot>;
};
const ElderChild: React.FC<{ n?: N }> = ({ n }) => {
  const L = shot("Pair", { mood: "indoor", names: ["mbah", "cucu"], text: "none" });
  const mbah = person("wati", L.hero, { view: "side" });
  const cucu = person("dika", { ...L.partner!, x: L.hero.x + 0.36 * L.w, y: L.hero.y + 10 }, { view: "side", flip: true });
  // a handover between an adult and a child = exchange(): the plate floats between their near hands
  const ex = exchange(PLATE, cucu, mbah, { from: "rimR", to: "rimL", size: 0.17 * mbah.height! });
  return <Shot layout={L} nested={n} contacts={ex.contacts}>
    <Cast people={[{ ...mbah, pose: { ...ex.receiver, smile: true } }, { ...cucu, pose: ex.giver }]}><Plate {...ex.place} hero /></Cast></Shot>;
};

export const Interactions: React.FC = () => {
  const W = 3 * 560 + 80, H = 2 * 1050 + 40;
  const at = (i: number): N => ({ x: 20 + (i % 3) * 580, y: 50 + Math.floor(i / 3) * 1050, width: 560 });
  const names = ["serah-terima (exchange)", "menuang (act pour + rest)", "membawa (act carry)", "menunjuk (act point target)", "ibu + anak (holdHands)", "cucu memberi piring ke mbah (exchange)"];
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={T.paper} />
      {names.map((s, i) => <text key={i} x={at(i).x + 10} y={at(i).y - 14} fontFamily="Helvetica" fontSize={24} fontWeight={700} fill={T.ink}>{s}</text>)}
      <Handover n={at(0)} /><Pouring n={at(1)} /><Carrying n={at(2)} /><Pointing n={at(3)} /><ParentChild n={at(4)} /><ElderChild n={at(5)} />
    </svg>
  );
};

/** the six panels as full 1080 × 1920 frames (render --check measures CONTACT only on un-nested frames) */
export const PANELS: [string, React.FC<{ n?: N }>][] = [["i-handover", Handover], ["i-pour", Pouring], ["i-carry", Carrying], ["i-point", Pointing], ["i-parent-child", ParentChild], ["i-elder-child", ElderChild]];
