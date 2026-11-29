import { shot, Shot, Cast, person, withPose, placeInto, handAt, piggySlot, PiggyBank, Coin, Window, handPositions } from "../library";
import { tuntunly as T } from "../lib/themes/tuntunly";
export default function Scene() {
  const L = shot("Pair", { mood: "indoor", names: ["kakek", "cucu"] });
  const kakek0 = person("joko", L.hero, { view: "side" });
  const kakek = { ...kakek0, hair: "grey" as const, glasses: true };
  const cucu0 = person("dika", { ...L.partner!, x: L.partner!.x - 0.03 * L.w, y: L.hero.y }, { view: "side", flip: true });
  const Hc = cucu0.height!, Ha = kakek.height!;
  const tableTop = cucu0.y - 0.5 * Hc, pigSize = 0.2 * Ha;
  const pig = { x: cucu0.x - 0.36 * Hc, y: tableTop, size: pigSize, facing: 1 as const };
  const slot = piggySlot(pig);
  // child drops a coin into the piggy bank
  const cp = placeInto(cucu0, slot, "R", { above: 0.04 * Hc });
  const cucu = { ...cucu0, pose: { ...cp, smile: true }, holdR: <Coin size={0.055 * Hc / 0.93} /> };
  // grandpa hands over the next coin: pinch held out toward the child
  const gp = handAt(kakek, "R", kakek.x + 0.27 * Ha, kakek.y - 0.7 * Ha, { hand: "pinch", angle: 80, fore: 0.9 });
  const gr = { ...kakek, pose: { ...gp, smile: true }, holdR: <Coin size={0.04 * Ha / 0.93} /> };
  return (
    <Shot layout={L} caption="Mulai dari satu koin"
      bg={<Window x={0.5 * L.w} y={L.planes.far - 0.1 * Ha} size={300} mode="day" />}>
      <Cast people={[gr, cucu]} back={<>
        <rect x={pig.x - 0.14 * Ha} y={tableTop} width={0.28 * Ha} height={cucu0.y - tableTop} fill={T.cloth.sand.shade} />
        <rect x={pig.x - 0.16 * Ha} y={tableTop - 4} width={0.32 * Ha} height={24} rx={8} fill={T.cloth.sand.base} />
        <PiggyBank {...pig} />
      </>} />
    </Shot>
  );
}
