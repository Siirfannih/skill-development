// Negative test for --check CONTACT: the solver poses the hand on the cup, then the cup is drawn 0.12 H to the right
// (what happens when someone nudges a prop by eye after solving). Expected: CONTACT GAGAL.
//   node harness/render.mjs /tmp/k --entry rounds/r11/cek-kontak-gagal.tsx --check
import { shot, Shot, Cast, touch, Cup, CUP, POSES } from "../../lib";

export default function KontakGagal() {
  const L = shot("HeroMedium", { mood: "indoor", names: ["uji"] });
  const who = { ...L.hero, pose: POSES.stand };
  const cupP = { x: L.prop.x, y: L.prop.y, size: 0.12 * who.height };
  const t = touch(who, CUP, cupP, "saucerR", { side: "R", hand: "hold" });
  return (
    <Shot layout={L} contacts={t.contacts}>
      <Cast people={[{ ...who, pose: t.pose }]}><Cup {...cupP} x={cupP.x + 0.12 * who.height} focus /></Cast>
    </Shot>
  );
}
