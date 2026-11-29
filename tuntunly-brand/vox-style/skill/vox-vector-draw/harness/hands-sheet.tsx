// hands-sheet: the grip library (lib/grip.tsx) with real props (lib/props.tsx). One panel per verb.
import React from "react";
import { POSES, KitchenCounter, LaptopSide, useTheme, handPositions, type Pose } from "../lib";
import { Held, restOn, gripOn, carry, pour, pull, point, give, typeOn } from "../lib/grip";
import { propPoint, type PropPlace } from "../lib/prop";
import { Mug, MUG, Cup, CUP, Pitcher, PITCHER, Basket, BASKET, Net, Rope, Stream } from "../lib/props";

const PW = 550, PH = 760, FH = 560, FLOOR = 720;
const lab = (t: ReturnType<typeof useTheme>, s: string, sub: string) => (
  <>
    <text x={24} y={44} fontFamily="Helvetica, Arial, sans-serif" fontSize={30} fontWeight={800} fill={t.ink}>{s}</text>
    <text x={24} y={74} fontFamily="Helvetica, Arial, sans-serif" fontSize={18} fill={t.ink}>{sub}</text>
  </>
);
const Panel: React.FC<{ i: number; children: React.ReactNode }> = ({ i, children }) => {
  const t = useTheme();
  const x = 20 + (i % 4) * PW, y = 20 + Math.floor(i / 4) * PH;
  return (
    <g transform={`translate(${x} ${y})`}>
      <clipPath id={`hp${i}`}><rect width={PW - 16} height={PH - 16} rx={16} /></clipPath>
      <g clipPath={`url(#hp${i})`}>
        <rect width={PW - 16} height={PH - 16} fill={t.paper} />
        <rect y={FLOOR - 20} width={PW} height={200} fill={t.paperShade} />
        {children}
      </g>
    </g>
  );
};

export const HandsSheet: React.FC = () => {
  const t = useTheme();
  const cx = 230;
  const fig = { x: cx, y: FLOOR, height: FH, anchor: "feet" as const };
  const k = FH / 930;

  // 1 HOLD: mug placed at chest height, the fist goes to its handle
  const mugP: PropPlace = { x: cx + 120, y: FLOOR - 0.5 * FH, size: 0.09 * FH };
  const hold1 = gripOn({ ...fig, pose: { ...POSES.stand, head: 6, eyes: "down" } }, "R", MUG, mugP, "handle", { angle: 70, fore: 0.8 });

  // 2 CARRY: basket hanging from the R fist
  const car = carry({ ...fig, pose: POSES.stand }, "R", BASKET, { size: 0.26 * FH });

  // 3 POUR: pitcher spout above the cup on the counter
  const top = FLOOR - 0.47 * FH;
  const cupP: PropPlace = { x: cx + 150, y: top, size: 0.12 * FH };
  const rim = propPoint(CUP, cupP, "rim");
  const pr = pour({ ...fig, pose: { ...POSES.stand, head: 10, eyes: "down", look: 1 } }, "R", PITCHER, { target: rim, size: 0.1 * FH, tilt: 40, angle: 120, fore: 0.8 });

  const prR = restOn({ ...fig, pose: pr.pose }, "L", cx - 110, top - 0.01 * FH);
  // 4 PULL: side view, rope from the net up to both fists
  const netTop = { x: cx + 250, y: FLOOR - 0.3 * FH };
  const pl = pull({ x: cx - 40, y: FLOOR, height: FH, anchor: "feet", pose: POSES.walk }, netTop);

  // 5 POINT
  const tag = { x: cx + 230, y: FLOOR - 0.86 * FH };
  const pt = point({ ...fig, pose: POSES.stand }, tag.x, tag.y);

  // 6 TYPE: laptop on a counter
  const lap = { x: cx + 170, y: top, size: 0.3 * FH };
  const keys = { x: lap.x - 0.12 * FH, y: top - 0.02 * FH, w: 0.2 * FH };
  const sideFig = { ...fig, x: cx - 30, pose: { ...POSES.walk, torso: 8, head: 10, hipL: -2, hipR: 2 } as Pose };
  const ty = typeOn(sideFig, keys);

  // 7 GIVE / RECEIVE: a cup on its saucer passes between two people
  const gA = { x: 130, y: FLOOR, height: 0.92 * FH, anchor: "feet" as const, pose: { ...POSES.stand, look: 1 } as Pose, side: "R" as const };
  const gB = { x: 410, y: FLOOR, height: 0.86 * FH, anchor: "feet" as const, pose: { ...POSES.stand, look: 1, head: 6 } as Pose, flip: true, side: "R" as const };
  const giveP: PropPlace = { x: 272, y: FLOOR - 0.5 * FH, size: 0.15 * FH };
  const gv = give(gA, gB, CUP, giveP, { from: "saucerL", to: "saucerR", giverHand: { angle: 60, fore: 0.75 }, receiverHand: { angle: 70, fore: 0.75 } });
  void k; void handPositions;

  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={2200} height={1560} viewBox="0 0 2200 1560">
      <rect width={2200} height={1560} fill={t.paperShade} />
      <Panel i={0}>{lab(t, "hold", "gripOn(c, \"R\", MUG, place, \"handle\")")}
        <Held {...fig} pose={hold1} top="sweater" topColor="sky" skin="tan"><Mug {...mugP} /></Held></Panel>
      <Panel i={1}>{lab(t, "carry", "carry(c, \"R\", BASKET) → pose + place")}
        <Held {...fig} pose={car.pose} top="hoodie" topColor="sky" skin="light" hairStyle="curly" build="slim"><Basket {...car.place} /></Held></Panel>
      <Panel i={2}>{lab(t, "pour", "pour(c, \"R\", PITCHER, {target: rim})")}
        <Held {...fig} pose={prR} top="shirt" topColor="forest" skin="brown" collarColor="cream">
          <KitchenCounter x={cx + 60} y={FLOOR} size={460} tall={0.47 * FH} color="burnt" top="sand" shelf={false} />
          <Cup {...cupP} />
          <Stream from={pr.stream.from} to={{ x: rim.x, y: rim.y + 2 }} width={8} />
          <Pitcher {...pr.place} />
        </Held></Panel>
      <Panel i={3}>{lab(t, "pull", "pull(c, load) → pose + rope")}
        <Held x={cx - 40} y={FLOOR} height={FH} anchor="feet" pose={pl.pose} top="tee" topColor="cream" skin="deep" headgear="caping" build="broad">
          <Net x={netTop.x} y={netTop.y} at="rope" size={0.34 * FH} />
          <Rope points={pl.rope} width={7} />
        </Held></Panel>
      <Panel i={4}>{lab(t, "point", "point(c, X, Y)")}
        <rect x={tag.x - 10} y={tag.y - 40} width={110} height={80} rx={10} fill={t.accent.yellow} />
        <Held {...fig} pose={pt} top="tee" topColor="orange" skin="tan" hairStyle="hijab" headwearColor="pink" /></Panel>
      <Panel i={5}>{lab(t, "type", "typeOn(c, {x, y, w})")}
        <Held {...sideFig} pose={ty} top="hoodie" topColor="blue" skin="light" hairStyle="bun" hair="brown">
          <KitchenCounter x={cx + 160} y={FLOOR} size={360} tall={0.47 * FH} color="sand" top="cream" shelf={false} />
          <LaptopSide {...lap} />
        </Held></Panel>
      <Panel i={6}>{lab(t, "give / receive", "give(giver, receiver, CUP, place)")}
        <Held {...gA} pose={gv.giver} top="shirt" topColor="forest" skin="brown" collarColor="cream">
          <Held {...gB} pose={gv.receiver} top="sweater" topColor="yellow" skin="light" hairStyle="wavy" hair="brown" build="slim">
            <Cup {...giveP} />
          </Held>
        </Held></Panel>
      <Panel i={7}>{lab(t, "aturan", "prop memberi anchor, tangan mengikuti")}
        {["1 tempatkan prop (PropPlace)", "2 tangan ke anchor: gripOn / carry", "   / pour / pull / give / typeOn", "3 gambar: <Held> body → prop → tangan", "4 cek: jari menutup gagang/tali,", "   prop tidak miring sendiri", "5 crop 100 % di lembar kritik"].map((s, i) => (
          <text key={i} x={24} y={150 + i * 44} fontFamily="Helvetica, Arial, sans-serif" fontSize={22} fill={t.ink}>{s}</text>
        ))}</Panel>
    </svg>
  );
};
