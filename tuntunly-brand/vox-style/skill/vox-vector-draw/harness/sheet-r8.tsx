// sheet-r8.tsx: the r8 review sheet (new parts + aim helpers + light layering + sky + sleeve cap). Rendered as "new-parts-r8".
import React from "react";
import {
  Character, POSES, Grain, useTheme, Backdrop, Window, Sun, Book, Coins, Coin, DeskLamp, DeskFront,
  Whiteboard, whiteboardSlot, PiggyBank, piggySlot, KitchenCounter, standingBehind, Fitted,
  handAt, pointAt, placeInto, handPositions, type Pose,
} from "../lib";

const Label: React.FC<{ x: number; y: number; children: string }> = ({ x, y, children }) => {
  const t = useTheme();
  return <text x={x} y={y} textAnchor="middle" fontFamily="JetBrains Mono, DejaVu Sans Mono, monospace" fontSize={22} fill={t.ink} opacity={0.6}>{children}</text>;
};
const Target: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const t = useTheme();
  return <g stroke={t.accent.burnt} strokeWidth={3} fill="none"><circle cx={x} cy={y} r={14} /><path d={`M ${x - 22} ${y} L ${x + 22} ${y} M ${x} ${y - 22} L ${x} ${y + 22}`} /></g>;
};

export const NewPartsR8 = () => {
  const t = useTheme();
  // row 1: whiteboard + pointAt, handAt to three marked targets
  const board = { x: 640, y: 560, size: 900, tall: 470 };
  const P = [0.15, 0.3, 0.24, 0.6, 0.72, 0.9];
  const tgt = whiteboardSlot(board).point(P, 3);
  const pres = { x: 170, y: 900, height: 600, pose: POSES.stand as Pose };
  const reachers = [[1420, -200, 120], [1680, -240, 90], [1940, 160, 40]] as const; // figure x, target dx, dy (rel. to shoulder area)
  // row 2: placeInto at a kitchen counter + piggy banks
  const pre = standingBehind({ x: 330, floor: 1640, height: 640, pose: POSES.countCoins, rest: "L" });
  const pig = { x: 470, y: pre.surface + 6, size: 120 };
  const fit = { ...pre, character: { ...pre.character, pose: placeInto(pre.character, piggySlot(pig), "R", { fore: 0.9, angle: 40 }) } };
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={2160} height={2700} viewBox="0 0 2160 2700">
      <rect width={2160} height={2700} fill={t.paper} />
      {/* ---- row 1 */}
      <Whiteboard {...board} points={P} hero={3} />
      <Character {...pres} pose={pointAt(pres, tgt.x, tgt.y)} top="shirt" topColor="blue" hairStyle="bun" skin="deep" build="slim" />
      <Label x={560} y={950}>Whiteboard points hero + pointAt(slot.point(...))</Label>
      {reachers.map(([fx, dx, dy], i) => {
        const c = { x: fx, y: 900, height: 560, pose: POSES.stand as Pose };
        const X = fx + 60 + dx * 0.5, Y = 900 - 560 * 0.62 + dy;
        const pose = handAt(c, "R", X, Y, { hand: "pinch" });
        const g = handPositions({ ...c, pose }).R.grip;
        return <g key={i}><Character {...c} pose={pose} top="tee" topColor={(["green", "pink", "yellow"] as const)[i]} hairStyle={(["short", "wavy", "curly"] as const)[i]} skin={(["tan", "light", "brown"] as const)[i]} build={(["regular", "slim", "broad"] as const)[i]} holdR={<Coin size={44} />} /><Target x={X} y={Y} />
          <Label x={fx} y={950}>{`handAt err ${Math.round(Math.hypot(g.x - X, g.y - Y))} px`}</Label></g>;
      })}
      {/* ---- row 2 */}
      <Fitted fit={fit} layer="body" top="sweater" topColor="orange" hairStyle="hijab" headwearColor="forest" bottom="longSkirt" bottomColor="burnt" holdR={<Coin size={30} />} />
      <KitchenCounter x={400} y={1640} size={560} tall={fit.tall} />
      <PiggyBank {...pig} />
      <Fitted fit={fit} layer="hands" top="sweater" topColor="orange" hairStyle="hijab" headwearColor="forest" bottom="longSkirt" bottomColor="burnt" holdR={<Coin size={30} />} />
      <Label x={400} y={1690}>KitchenCounter shelf + placeInto(piggySlot)</Label>
      <PiggyBank x={980} y={1500} size={240} />
      <PiggyBank x={1300} y={1500} size={160} facing={-1} color="sky" />
      <Label x={1130} y={1550}>PiggyBank size = body length, facing</Label>
      <KitchenCounter x={1800} y={1500} size={560} tall={380} shelf={false} color="green" />
      <Label x={1800} y={1550}>shelf=false</Label>
      {/* ---- row 3: Coins + lamp layering */}
      {[[1, true], [3, false], [6, false], [4, true]].map(([n, loose], i) => (
        <g key={i}><Coins x={140 + i * 230} y={1900} size={90} count={n as number} loose={loose as boolean} /><Label x={160 + i * 230} y={1950}>{`count ${n}${loose ? " loose" : ""}`}</Label></g>
      ))}
      <Label x={470} y={1990}>Coins size = coin diameter (90 here)</Label>
      <svg x={1000} y={1640} width={1160} height={420} viewBox="0 0 1160 420">
        <Backdrop width={1160} height={420} ground={400} mode="night" />
        <DeskFront x={290} y={420} size={540} tall={140} />
        <Book x={250} y={280} size={240} open lying color="burnt" />
        <DeskLamp x={460} y={280} size={240} on mode="night" facing={-1} />
        <DeskFront x={870} y={420} size={540} tall={140} />
        <DeskLamp x={1040} y={280} size={240} on mode="night" facing={-1} part="light" />
        <Book x={830} y={280} size={240} open lying color="burnt" />
        <DeskLamp x={1040} y={280} size={240} on mode="night" facing={-1} part="lamp" />
      </svg>
      <Label x={1290} y={2100}>r7: cone over the book</Label>
      <Label x={1870} y={2100}>r8: part light → book → lamp</Label>
      {/* ---- row 4: sky + sleeve cap */}
      <svg x={0} y={2160} width={1000} height={520} viewBox="0 0 1000 520">
        <rect width={1000} height={520} fill={t.paper} />
        <Window x={170} y={470} size={260} tall={380} mode="day"><rect x={-200} y={-400} width={400} height={400} fill="#b3b5cf" /><Sun x={30} y={-220} size={90} halo={false} /></Window>
        <Window x={500} y={470} size={260} tall={380} mode="day"><Sun x={30} y={-220} size={90} halo={false} /></Window>
        <Window x={830} y={470} size={260} tall={380} mode="day" dawn><Sun x={-30} y={-110} size={90} halo={false} /></Window>
      </svg>
      <Label x={170} y={2690}>r7 day sky (lilac)</Label><Label x={500} y={2690}>r8 day sky</Label><Label x={830} y={2690}>r8 dawn</Label>
      {[0, 30, 60, 90, 150].map((a, i) => (
        <Character key={i} x={1060 + i * 240} y={2640} height={320} top="sweater" topColor="orange"
          pose={{ ...POSES.stand, shoulderR: a, elbowR: -10 } as Pose} />
      ))}
      <Label x={1590} y={2690}>sleeve cap clipped on the shaded arm (r8)</Label>
      <Grain width={2160} height={2700} />
    </svg>
  );
};
