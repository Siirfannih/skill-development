import { shot, Shot, Cast, person, exchange, rest, touch, withPose, sizeFor, Receipt, RECEIPT, Bag, BAG, CanShelf, Cart } from "../library";
export default function Scene() {
  const L = shot("Exchange", { mood: "indoor", counter: true, names: ["kasir", "pembeli"] });
  const cashier = person("sari", { ...L.hero, x: L.hero.x + 0.04 * L.w }, { view: "side", fill: true });
  const buyer = person("budi", L.partner!, { view: "side", fill: true });
  const H = cashier.height!, top = L.surface!.y;
  const ex = exchange(RECEIPT, cashier, buyer, { from: "pinch", to: "base", size: sizeFor(RECEIPT, H) * 1.15, at: { x: L.prop.x + 0.035 * L.w, y: top - 0.22 * H },
    giverHand: { hand: "pinch" }, receiverHand: { hand: "pinch" } });
  const r1 = rest(withPose(cashier, ex.giver), "L", cashier.x + 0.07 * H, top + 4);
  const bagPlace = { x: buyer.x + 0.07 * H, y: top + 4, size: sizeFor(BAG, buyer.height!) };
  const bagT = touch(withPose(buyer, ex.receiver), BAG, bagPlace, "grip", { side: "L", hand: "hold" });
  return (
    <Shot layout={L} caption="Struknya, Pak" contacts={[...ex.contacts, ...r1.contacts, ...bagT.contacts]}
      bg={<CanShelf x={L.w / 2} y={L.planes.far} w={900} plane={2} />}>
      <Cast people={[{ ...cashier, pose: r1.pose }, { ...buyer, pose: bagT.pose }]}>
        <Cart x0={-40} x1={L.w + 40} top={top} bottom={L.h + 120} color="sand" />
        <Bag {...bagPlace} />
        <Receipt {...ex.place} hero />
      </Cast>
    </Shot>
  );
}
