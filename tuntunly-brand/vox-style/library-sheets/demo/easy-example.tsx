// library/demo/easy-example.tsx: the EASY.md example, extracted verbatim (import path adjusted). Rendered as proof.
import { shot, Shot, Cast, person, exchange, rest, withPose, sizeFor, PlasticBag, PLASTIC_BAG, Scale, Cart, Tree } from "..";
export default function Scene() {
  const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual", "pembeli"] });
  const seller = person("joko", L.hero, { view: "side", fill: true });
  const buyer = person("sari", L.partner!, { view: "side", fill: true });
  const H = seller.height!, top = L.surface!.y;
  // the bag hangs by its ears above the counter; a fist lifting it (not the default edge grip) reads as handing over
  const ex = exchange(PLASTIC_BAG, seller, buyer, { from: "ears", to: "under", size: sizeFor(PLASTIC_BAG, H),
    at: { x: L.prop.x, y: top - 0.15 * H }, giverHand: { hand: "fist", angle: 10 } });
  const r1 = rest(withPose(seller, ex.giver), "L", seller.x + 0.07 * H, top + 4);
  const r2 = rest(withPose(buyer, ex.receiver), "L", buyer.x - 0.04 * H, top + 4);
  return (
    <Shot layout={L} caption="Seperempat kilo" contacts={[...ex.contacts, ...r1.contacts, ...r2.contacts]}
      bg={<Tree x={L.w / 2} y={L.planes.far} size={620} depth={2} simple />}>
      <Cast people={[{ ...seller, pose: r1.pose }, { ...buyer, pose: r2.pose }]}>
        <Cart x0={-40} x1={L.w + 40} top={top} bottom={L.h + 120} color="sand" sign="CABAI" signX={L.w / 2} />
        <Scale x={0.11 * L.w} y={top + 4} size={0.13 * H} />
        <PlasticBag {...ex.place} hero />
      </Cast>
    </Shot>
  );
}
