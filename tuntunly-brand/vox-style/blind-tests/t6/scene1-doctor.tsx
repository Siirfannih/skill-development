// Adegan 1: dokter memeriksa anak dengan stetoskop, ibu duduk di samping memegang tangan anak.
// Templat Pair (tata letak) + use() untuk stetoskop. Tiga orang: tidak ada templat 3 orang, ibu ditambah manual.
import React from "react";
import {
  shot, Shot, Cast, use, withPose, handAt, handPositions, shoulderAt, POSES, Chair, seatedHipY, seatHeightFor,
  rrect, useTheme, Window, type Pose, type Contact,
} from "../lib";
import { STETH, Steth } from "./props";

const Scene: React.FC = () => {
  const t = useTheme();
  const L = shot("Pair", { mood: "indoor", backing: false, names: ["dokter", "anak"] });
  const floor = L.hero.y, benchTop = floor - 380;
  const dH = L.hero.height;
  // anak: duduk di dipan periksa, tampak depan
  const kH = 800, kx = 590;
  const kid = { x: kx, y: seatedHipY(benchTop, kH), height: kH, anchor: "hip" as const, build: "slim" as const, name: "anak",
    pose: { ...POSES.stand, legs: "seated", head: 4, look: -0.5, turn: -1, eyes: "dots" } as Pose };
  const sl = shoulderAt(kid, "L"), sr = shoulderAt(kid, "R");
  const chest = { x: (sl.x + sr.x) / 2 - 20, y: (sl.y + sr.y) / 2 + 0.1 * kH };
  // dokter: samping, menghadap kanan
  const doc = { x: 215, y: floor, height: dH, anchor: "feet" as const, build: "regular" as const, name: "dokter",
    pose: { ...POSES.stand, view: "side", torso: 6, head: 6, look: 1, eyes: "down" } as Pose };
  const st = use(doc, STETH, chest, { tip: "tip", handle: "handle", size: 0.13 * dH });
  // ibu: duduk di kursi sisi kanan, menghadap kiri (flip), menggenggam tangan anak
  const mH = 1050, mSeat = seatHeightFor(mH), mx = 850;
  const mom = { x: mx, y: seatedHipY(floor - mSeat, mH), height: mH, anchor: "hip" as const, flip: true, build: "regular" as const, name: "ibu",
    pose: { ...POSES.sitType, head: 8, look: 1 } as Pose };
  const kidHand = handPositions(kid).R.grip; // tangan anak sisi kanan layar
  const grabPt = { x: kidHand.x + 20, y: kidHand.y + 60 };
  const kidPose = handAt(withPose(kid, kid.pose), "R", grabPt.x, grabPt.y, { hand: "relaxed" });
  const kid2 = withPose(kid, kidPose);
  const gp = handPositions(kid2).R.grip;
  const momPose = handAt(mom, "R", gp.x + 18, gp.y, { hand: "hold" });
  const mom2 = withPose(mom, momPose);
  const mg = handPositions(mom2).R.grip, miss = Math.round(Math.hypot(mg.x - gp.x - 18, mg.y - gp.y));
  const contacts: Contact[] = [...st.contacts]; void miss;;
  const bench = (
    <g>
      <path d={rrect(300, benchTop, 640, 36, 12)} fill={t.cloth.sky.base} />
      <path d={rrect(340, benchTop + 36, 30, floor - benchTop - 36, 8)} fill={t.cloth.sky.shade} />
      <path d={rrect(870, benchTop + 36, 30, floor - benchTop - 36, 8)} fill={t.cloth.sky.shade} />
      <path d={rrect(300, benchTop, 640, 12, 6)} fill={t.cloth.sky.light} />
    </g>
  );
  const chairX = mx + 10, chairSize = (mSeat * 250) / 266;
  return (
    <Shot layout={L} contacts={contacts} caption="Periksa dulu ya" bg={<Window x={860} y={1000} size={300} panes={2} />}>
      <Cast people={[
        { ...mom2, top: "sweater", topColor: "forest", bottom: "longSkirt", bottomColor: "ink", skin: "tan", hairStyle: "bun", hair: "black", allowTouch: true },
      ]} back={<g transform={`translate(${2 * chairX} 0) scale(-1 1)`}><Chair x={chairX} y={floor} size={chairSize} color="sand" /></g>} />
      {bench}
      <Cast people={[
        { ...doc, pose: st.pose, top: "shirt", topColor: "cream", collarColor: "sky", skin: "deep", hairStyle: "buzz", glasses: true, shadow: true, allowTouch: true },
        { ...kid2, top: "tee", topColor: "yellow", bottom: "pants", bottomColor: "blue", skin: "brown", hairStyle: "curly", allowTouch: true, extra: true },
      ]}>
        <Steth {...st.place} />
      </Cast>
    </Shot>
  );
};
export const SHEETS = [{ name: "scene1-doctor", w: 1080, h: 1920, render: () => <Scene /> }];
