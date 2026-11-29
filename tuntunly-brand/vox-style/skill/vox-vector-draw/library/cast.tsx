// library/cast.tsx (2026-11-29): the fixed cast of the asset library. Each member is an IDENTITY (name, age, build, skin,
// hair, clothes, palette) that never changes between scenes, plus a pose vocabulary that solves the hands for you.
//   const p = person("rina", L.hero, { view: "side" });               // CharacterProps + name, sized for the slot
//   const a = act(p, "give", { prop: Parcel });                       // pose + placed prop + contacts (render --check)
//   <Cast people={[a.who]}>{a.item}</Cast>                            // layering: bodies → props → hands
//   <Cast.Rina x={540} y={1700} height={1200} pose="phone" view="3q" />   // one member standing alone
// Children (`dika`, `ayu`) use Character `kid` (head × 1.36, legs × 0.76) and are drawn at 0.72 × the slot height so
// they stand next to an adult at the right size; pass { fill: true } when the child is the only hero of a shot.
import React from "react";
import { Character, handPositions, type CharacterProps } from "../lib/Character";
import { POSES, walk, type Pose } from "../lib/poses";
import { pointAt, handAt } from "../lib/aim";
import { shoulderAt } from "../lib/grip";
import { touch, carryIt, pourIt, holdIt, withPose, type Contact } from "../lib/interact";
import { Cast as Group } from "../lib/shots";
import { Chair, chairSizeFor } from "../lib/objects";
import { Pencil } from "../lib/scene";
import type { PropPlace, PropSpec, PropProps } from "../lib/prop";
import { PITCHER } from "../lib/props";
import { Pitcher } from "../lib/props";
import { Bag } from "../lib/props2";
import { Clipboard, Parcel, Smartphone, CLIPBOARD, SMARTPHONE } from "./props";
import type { ClothName, SkinName, HairColor } from "../lib/theme";
import type { Build, Top, Bottom } from "../lib/Character";

export type CastId = "budi" | "rina" | "sari" | "joko" | "wati" | "andi" | "dika" | "ayu";
export type Age = "adult" | "elder" | "teen" | "child";
type Look = Pick<CharacterProps, "skin" | "hair" | "hairStyle" | "build" | "top" | "topColor" | "collarColor" | "bottom" | "bottomColor" | "shoeColor" | "headwearColor" | "glasses" | "smile" | "headgear" | "headgearColor">;
export type Identity = {
  id: CastId; name: string; age: Age; role: string;
  /** height relative to an adult slot (child 0.72: a 7-year-old next to a parent) */
  scale: number;
  look: Look & { build: Build; skin: SkinName; hair: HairColor; top: Top; topColor: ClothName; bottom: Bottom; bottomColor: ClothName };
  /** named costume changes for a story (doctor, market); only clothes change, never body/skin/hair */
  outfits?: Record<string, Partial<Look>>;
  /** the member's 3 colours (for captions/graphics next to them) */
  palette: ClothName[];
};

export const CAST: Record<CastId, Identity> = {
  budi: {
    id: "budi", name: "Budi", age: "adult", role: "pria dewasa, karyawan / ayah", scale: 1,
    look: { build: "regular", skin: "tan", hair: "black", hairStyle: "short", top: "shirt", topColor: "blue", collarColor: "cream", bottom: "pants", bottomColor: "ink", shoeColor: "ink" },
    outfits: { santai: { top: "tee", topColor: "sky" }, kurir: { top: "tee", topColor: "orange", headgear: "helmet", headgearColor: "yellow" } },
    palette: ["blue", "cream", "ink"],
  },
  rina: {
    id: "rina", name: "Rina", age: "adult", role: "wanita dewasa berhijab, ibu / pembeli", scale: 0.97,
    look: { build: "slim", skin: "light", hair: "black", hairStyle: "hijab", headwearColor: "pink", top: "sweater", topColor: "sky", bottom: "longSkirt", bottomColor: "forest", shoeColor: "ink" },
    outfits: { kerja: { top: "shirt", topColor: "cream", collarColor: "pink", headwearColor: "forest", bottomColor: "ink" } },
    palette: ["pink", "sky", "forest"],
  },
  sari: {
    id: "sari", name: "Sari", age: "adult", role: "wanita dewasa, dokter / guru", scale: 0.98,
    look: { build: "regular", skin: "brown", hair: "black", hairStyle: "bun", top: "sweater", topColor: "orange", bottom: "pants", bottomColor: "blue", shoeColor: "ink", glasses: true },
    outfits: { dokter: { top: "shirt", topColor: "cream", collarColor: "sky", bottomColor: "ink" }, guru: { top: "shirt", topColor: "sand", collarColor: "burnt", bottomColor: "ink" } },
    palette: ["orange", "blue", "cream"],
  },
  joko: {
    id: "joko", name: "Pak Joko", age: "adult", role: "pedagang / pekerja (pasar, warung)", scale: 1,
    look: { build: "broad", skin: "deep", hair: "black", hairStyle: "buzz", top: "tee", topColor: "green", bottom: "pants", bottomColor: "ink", shoeColor: "ink" },
    outfits: { petani: { headgear: "caping", headgearColor: "sand", topColor: "forest" }, kemeja: { top: "shirt", topColor: "burnt", collarColor: "cream" } },
    palette: ["green", "sand", "ink"],
  },
  wati: {
    id: "wati", name: "Mbah Wati", age: "elder", role: "lansia (nenek)", scale: 0.92,
    look: { build: "slim", skin: "tan", hair: "grey", hairStyle: "bun", top: "sweater", topColor: "cream", bottom: "longSkirt", bottomColor: "burnt", shoeColor: "ink", glasses: true },
    palette: ["cream", "burnt", "sand"],
  },
  andi: {
    id: "andi", name: "Andi", age: "teen", role: "pelajar / mahasiswa", scale: 0.97,
    look: { build: "slim", skin: "light", hair: "brown", hairStyle: "wavy", top: "hoodie", topColor: "yellow", bottom: "pants", bottomColor: "blue", shoeColor: "cream" },
    outfits: { sekolah: { top: "shirt", topColor: "cream", collarColor: "ink", bottomColor: "ink" } },
    palette: ["yellow", "blue", "cream"],
  },
  dika: {
    id: "dika", name: "Dika", age: "child", role: "anak laki-laki ±7 tahun", scale: 0.72,
    look: { build: "slim", skin: "brown", hair: "black", hairStyle: "curly", top: "tee", topColor: "yellow", bottom: "pants", bottomColor: "blue", shoeColor: "burnt", smile: true },
    outfits: { sekolah: { top: "shirt", topColor: "cream", collarColor: "ink", bottomColor: "burnt" } },
    palette: ["yellow", "blue", "burnt"],
  },
  ayu: {
    id: "ayu", name: "Ayu", age: "child", role: "anak perempuan ±6 tahun", scale: 0.7,
    look: { build: "slim", skin: "tan", hair: "black", hairStyle: "long", top: "tee", topColor: "pink", bottom: "skirt", bottomColor: "forest", shoeColor: "ink", smile: true },
    palette: ["pink", "forest", "yellow"],
  },
};
export const CAST_IDS = Object.keys(CAST) as CastId[];

export type View = "front" | "3q" | "side";
export type PoseKey =
  | "stand" | "hold" | "carry" | "point" | "give" | "receive" | "pour" | "type" | "write" | "phone" | "wave" | "think"
  | "sit" | "crouch" | "walk";
export const POSE_KEYS: PoseKey[] = ["stand", "hold", "carry", "point", "give", "receive", "pour", "type", "write", "phone", "wave", "think", "sit", "crouch", "walk"];
/** poses that only exist in one view (the solver forces it) */
const VIEW_OF: Partial<Record<PoseKey, View>> = { walk: "side", crouch: "side", sit: "side", give: "side", receive: "side", pour: "side", carry: "side", wave: "3q", think: "3q", write: "3q", type: "3q" };

type Slot = { x: number; y: number; height: number; flip?: boolean; name?: string };
export type Person = CharacterProps & { name: string; castId: CastId; view: View };

/** A cast member placed in a slot (a template slot from shot() or any {x, y, height}). Height = ADULT size for the slot;
 *  the member's own `scale` is applied unless `fill`. */
export const person = (id: CastId, slot: Slot, o: { view?: View; outfit?: string; flip?: boolean; name?: string; fill?: boolean; pose?: Pose } = {}): Person => {
  const c = CAST[id], view = o.view ?? "3q";
  const look = { ...c.look, ...(o.outfit ? c.outfits?.[o.outfit] ?? {} : {}) };
  const height = slot.height * (o.fill ? (c.age === "child" ? 1.02 : 1) : c.scale);
  return {
    ...look, x: slot.x, y: slot.y, height, anchor: "feet", flip: o.flip ?? slot.flip,
    name: o.name ?? slot.name ?? c.id, castId: id, view, kid: c.age === "child",
    // a child next to adults is small ON PURPOSE (fixed scale): exempt from --check SCALE (a hijab drape inflates the
    // adult head the check measures). A child that fills the shot keeps the check.
    extra: c.age === "child" && !o.fill ? true : undefined,
    pose: o.pose ?? basePose(view, c.age),
  };
};

/** Standing pose for a view, with the age posture (elder: a slight stoop, head forward). */
export const basePose = (view: View, age: Age = "adult"): Pose => {
  const p: Pose = view === "side" ? { ...POSES.stand, view: "side", look: 1 } : { ...POSES.stand, turn: view === "front" ? 0 : 1 };
  return age === "elder" ? { ...p, torso: p.torso + (view === "side" ? 5 : 0), head: p.head + 6 } : p;
};

type PropC = React.FC<PropProps<any>> & { spec: PropSpec<any> };
export type ActOpts = {
  /** the prop component (buildProp result: Parcel, PlasticBag, Basket, WateringCan…) */
  prop?: PropC; vars?: Record<string, unknown>;
  /** prop size in px (default: middle of spec.sizeH × the person's height) */
  size?: number;
  /** pour / point target in scene px */
  target?: { x: number; y: number };
  /** walk phase 0..1 */
  phase?: number;
  /** anchors for give / receive (default: the spec's left/right grip pair) */
  anchors?: [string, string];
  hero?: boolean;
};
export type Acted = { who: Person; item?: React.ReactNode; place?: PropPlace; contacts: Contact[]; back?: React.ReactNode };

export const sizeFor = (spec: PropSpec<any>, H: number) => ((spec.sizeH[0] + spec.sizeH[1]) / 2) * H;
const PAIRS: [string, string][] = [["gripL", "gripR"], ["pinchL", "pinchR"], ["rimL", "rimR"], ["left", "right"], ["earL", "earR"], ["panL", "panR"]];
const ONE = ["grip", "handle", "ears", "pinch", "center", "hang", "rim"];
const firstAnchor = (s: PropSpec<any>) => ONE.find((a) => s.anchors[a]) ?? Object.keys(s.anchors)[1] ?? "base";
const facing = (p: Person) => (p.flip ? -1 : 1);
const legLen = (p: Pick<Person, "kid">) => (p.kid ? 0.76 : 1);
/** scene y of the pelvis of a side-view figure anchored at the feet (same formula as Character rootOffset) */
const pelvisY = (p: Person) => {
  const k = p.height! / 930, lk = legLen(p), P = p.pose, c = (a: number) => Math.cos((a * Math.PI) / 180);
  const low = (h: number, kn: number) => 10 + 206 * lk * c(h) + 200 * lk * c(h + kn) + 34;
  return p.y - Math.max(low(P.hipL, P.kneeL), low(P.hipR, P.kneeR)) * k;
};
/** scene px of a knee top (side view) */
export const kneeAt = (p: Person, side: "L" | "R") => {
  const k = p.height! / 930, lk = legLen(p), P = p.pose, h = side === "L" ? P.hipL : P.hipR, r = (h * Math.PI) / 180;
  const hx = side === "L" ? -12 : 12;
  return { x: p.x + facing(p) * (hx + 206 * lk * Math.sin(r)) * k, y: pelvisY(p) + (10 + 206 * lk * Math.cos(r) - 50) * k };
};

/** Pose `p` for `key`: solves hands on the prop, returns the posed person, the placed prop node and the contacts. */
export const act = (p0: Person, key: PoseKey, o: ActOpts = {}): Acted => {
  const view = VIEW_OF[key] ?? p0.view, age = CAST[p0.castId].age;
  const p: Person = { ...p0, view, pose: basePose(view, age) };
  const H = p.height!, dir = facing(p), smile = age === "child" || p0.smile;
  const with_ = (pose: Pose): Person => ({ ...p, pose: { ...pose, smile } });
  const node = (C: PropC, place: PropPlace) => <C {...place} vars={o.vars} hero={o.hero} />;
  switch (key) {
    case "stand": return { who: p, contacts: [] };
    case "wave": return { who: with_({ ...POSES.wave, turn: 1 }), contacts: [] };
    case "think": return { who: with_({ ...POSES.think, turn: 1 }), contacts: [] };
    case "walk": return { who: with_({ ...walk(o.phase ?? 0.15), torso: 3 + (age === "elder" ? 5 : 0) }), contacts: [] };
    case "point": {
      if (view !== "side" && !o.target) return { who: with_({ ...POSES.point, turn: view === "front" ? 0 : 1 }), contacts: [] };
      const sh = shoulderAt(p, "R");
      const t = o.target ?? { x: sh.x + dir * 0.6 * H, y: sh.y - 0.05 * H };
      return { who: with_(pointAt(p, t.x, t.y)), contacts: [] };
    }
    case "sit": case "crouch": {
      const pose: Pose = key === "sit" ? { ...p.pose, view: "side", torso: 2, head: 6, hipL: 86, kneeL: -84, hipR: 90, kneeR: -90 }
        : { ...POSES.crouch, head: 4, eyes: "dots", torso: 20 };
      const posed = { ...p, pose };
      const knee = kneeAt(posed, "R");
      let q = handAt(posed, "R", knee.x - dir * 0.02 * H, knee.y - 0.012 * H, { hand: "relaxed", angle: dir * 70, fore: 0.9 });
      q = handAt({ ...posed, pose: q }, "L", knee.x - dir * 0.07 * H, knee.y - 0.008 * H, { hand: "relaxed", angle: dir * 70, fore: 0.9 });
      if (key === "crouch") return { who: with_(q), contacts: [] };
      const hipY = pelvisY(posed), seatTop = p.y - hipY - (58 * H) / 930 * 0.5 + 0.02 * H;
      return { who: with_(q), contacts: [], back: <Chair x={p.x - dir * 0.04 * H} y={p.y} size={chairSizeFor(seatTop)} /> };
    }
    case "hold": case "phone": {
      const C = o.prop ?? (key === "phone" ? Smartphone : Clipboard) as PropC, spec = C.spec;
      const sh = shoulderAt(p, "R");
      const hp = { x: sh.x + (view === "side" ? dir * 0.12 * H : 0.02 * H), y: sh.y + (key === "phone" ? 0.2 : 0.24) * H };
      const r = holdIt(p, "R", spec, hp, { anchor: firstAnchor(spec), size: o.size ?? sizeFor(spec, H), hand: "hold", fore: view === "side" ? 0.8 : 0.6 });
      const pose: Pose = key === "phone" ? { ...r.pose, eyes: "down", head: r.pose.head + 8 } : r.pose;
      return { who: with_(pose), item: node(C, r.place), place: r.place, contacts: r.contacts };
    }
    case "type": {
      const C = (o.prop ?? Smartphone) as PropC, spec = C.spec ?? SMARTPHONE;
      const sh = shoulderAt(p, "R");
      const r = holdIt(p, "R", spec, { x: sh.x - 0.02 * H, y: sh.y + 0.22 * H }, { anchor: "grip", size: o.size ?? sizeFor(spec, H), hand: "hold", fore: 0.6 });
      const t2 = touch(withPose(p, r.pose), spec, r.place, spec.anchors.screen ? "screen" : firstAnchor(spec), { side: "L", hand: "point", fore: 0.6 });
      return { who: with_({ ...t2.pose, eyes: "down", head: t2.pose.head + 8 }), item: node(C, r.place), place: r.place, contacts: [...r.contacts, ...t2.contacts] };
    }
    case "write": {
      const C = (o.prop ?? Clipboard) as PropC, spec = C.spec ?? CLIPBOARD;
      const sh = shoulderAt(p, "L");
      const r = holdIt(p, "L", spec, { x: sh.x + 0.06 * H, y: sh.y + 0.24 * H }, { anchor: "grip", size: o.size ?? sizeFor(spec, H), hand: "hold", fore: 0.6 });
      const t2 = touch(withPose(p, r.pose), spec, r.place, spec.anchors.pen ? "pen" : "center", { side: "R", hand: "pinch", fore: 0.6 });
      return { who: { ...with_({ ...t2.pose, eyes: "down", head: t2.pose.head + 8 }), holdR: <Pencil size={0.1 * 930} rotate={30} /> }, item: node(C, r.place), place: r.place, contacts: [...r.contacts, ...t2.contacts] };
    }
    case "carry": {
      const C = (o.prop ?? Bag) as PropC, spec = C.spec;
      const anchor = ["grip", "ears", "handle"].find((a) => spec.anchors[a]) ?? firstAnchor(spec);
      // the NEAR hand carries (side view: R), so the bag hangs in front of the leg and the fist is visible
      const r = carryIt(p, "R", spec, { size: o.size ?? sizeFor(spec, H), anchor, out: 0.06 });
      return { who: with_(r.pose), item: node(C, r.place), place: r.place, contacts: r.contacts };
    }
    case "give": case "receive": {
      const C = (o.prop ?? Parcel) as PropC, spec = C.spec;
      const [A, B] = o.anchors ?? PAIRS.find(([a, b]) => spec.anchors[a] && spec.anchors[b]) ?? [firstAnchor(spec), firstAnchor(spec)];
      const size = o.size ?? sizeFor(spec, H), s = size / spec.ref;
      const sh = shoulderAt(p, "R");
      const at = { x: sh.x + dir * (key === "give" ? 0.27 : 0.22) * H, y: sh.y + (key === "give" ? 0.24 : 0.3) * H };
      const a = spec.anchors[A], b = spec.anchors[B];
      const place: PropPlace = { x: at.x - ((a[0] + b[0]) / 2) * s, y: at.y - ((a[1] + b[1]) / 2) * s, size };
      // near hand on the FAR-side anchor (front of the object), far hand on the near-side one
      const nearA = dir > 0 ? B : A, farA = dir > 0 ? A : B;
      const h = key === "give" ? "hold" : "cup";
      const t1 = touch(p, spec, place, nearA, { side: "R", hand: "hold", fore: 0.8 });
      const t2 = touch(withPose(p, t1.pose), spec, place, farA, { side: "L", hand: h as "hold", fore: 0.8 });
      return { who: with_({ ...t2.pose, eyes: key === "receive" ? "dots" : "down" }), item: node(C, place), place, contacts: [...t1.contacts, ...t2.contacts] };
    }
    case "pour": {
      const C = (o.prop ?? Pitcher) as PropC, spec = C.spec ?? PITCHER;
      const target = o.target ?? { x: p.x + dir * 0.36 * H, y: p.y - 0.5 * H };
      const r = pourIt(p, "R", spec, { target, size: o.size ?? (spec === PITCHER ? 0.15 * H : sizeFor(spec, H)), flip: dir < 0, gap: 0.05 * H, tilt: 34 });
      return { who: with_({ ...r.pose, eyes: "down" }), item: node(C, r.place), place: r.place, contacts: r.contacts };
    }
  }
};

/** One member drawn alone, posed by name. Body → prop → hands (the fist closes over the handle). */
type MemberProps = { x: number; y: number; height?: number; pose?: PoseKey; view?: View; outfit?: string; flip?: boolean; name?: string; fill?: boolean } & ActOpts;
const member = (id: CastId): React.FC<MemberProps> => {
  const M: React.FC<MemberProps> = ({ x, y, height = 1000, pose = "stand", view, outfit, flip, name, fill, ...o }) => {
    const a = act(person(id, { x, y, height }, { view, outfit, flip, name, fill }), pose, o);
    return (
      <>
        {a.back}
        <Character {...a.who} layer="body" />
        {a.item}
        <Character {...a.who} layer="hands" />
      </>
    );
  };
  M.displayName = CAST[id].name;
  return M;
};

/** `<Cast people={[…]}>` (layering group, same as lib/shots Cast) + one component per member: `<Cast.Rina … />`. */
export const Cast = Object.assign((props: React.ComponentProps<typeof Group>) => <Group {...props} />, {
  Budi: member("budi"), Rina: member("rina"), Sari: member("sari"), Joko: member("joko"),
  Wati: member("wati"), Andi: member("andi"), Dika: member("dika"), Ayu: member("ayu"),
});

/** Re-export so scenes can check a hand: handPositions(a.who).R.grip */
export { handPositions };
