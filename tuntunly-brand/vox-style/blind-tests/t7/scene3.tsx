import { shot, Shot, Cast, person, holdIt, typeOn, seatedSide, POSES, Desk, Chair, LaptopSide, Mug, MUG, sizeFor, Window, WallClock, withPose } from "../library";
import { Character } from "../lib/Character";
export default function Scene() {
  const L = shot("HeroAtWork", { mood: "indoorNight", names: ["mahasiswa"] });
  const floor = 1810, H = 1360;
  const p0 = person("andi", { ...L.hero, x: 0.2 * L.w, y: floor, height: H }, { view: "side", fill: true });
  const fit = seatedSide({ x: p0.x, floor, height: H, pose: POSES.sitType, build: p0.build });
  const k = H / 930, lapS = 0.3 * H;
  const lapX = Math.max(fit.hands.R.x + 50 * k, fit.desk.x - (350 * fit.desk.size) / 700 + lapS * 0.55);
  const seated = { ...p0, ...fit.character, name: p0.name };
  const typed = typeOn(seated, { x: lapX + lapS * 0.1, y: fit.surface - 0.02 * H, w: lapS * 0.6 });
  const who = withPose(seated, typed);
  const mugHand = { x: p0.x + 0.31 * H, y: fit.surface - 0.25 * H };
  const m = holdIt(who, "R", MUG, mugHand, { anchor: "handle", size: sizeFor(MUG, H), hand: "fist" });
  const final = { ...who, pose: { ...m.pose, smile: false } };
  return (
    <Shot layout={L} caption="Begadang lagi" contacts={m.contacts}
      bg={<><rect x={730} y={560} width={190} height={74} rx={10} fill="#E8B04A" /><text x={825} y={612} fontSize={46} fontWeight={800} textAnchor="middle" fontFamily="Helvetica, Arial" fill="#2B2230">KOPI</text><WallClock x={0.5 * L.w} y={700} size={150} time={23.5} /><Window x={0.78 * L.w} y={floor - 0.5 * H} size={300} mode="night" panes={2} /></>}>
      <Cast people={[final]} back={<Chair {...fit.chair} />}>
        <Desk {...fit.desk} />
        <LaptopSide x={lapX} y={fit.surface} size={lapS} />
        <Mug {...m.place} />
      </Cast>
    </Shot>
  );
}
