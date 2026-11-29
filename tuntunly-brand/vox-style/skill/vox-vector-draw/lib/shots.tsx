// shots.tsx (r11): SHOT TEMPLATES, the scene layer. A template is a 9:16 layout whose composition is already right
// (one big subject in the middle, medium/close crops, figure size from the frame, calm caption zone, muted backdrop);
// the model only fills its slots: who (hero/partner), the object (prop slot), the set pieces (bg), the mood.
//   const L = shot("Exchange", { mood: "day" });        // positions, sizes, ground, backing, text zones
//   const ex = exchange(BOWL, L.hero, L.partner!, …);   // lib/interact.tsx: object + hands + contacts
//   <Shot layout={L} bg={…} contacts={ex.contacts}><Cast people={[…]}>{<Bowl {...ex.place}/>}</Cast></Shot>
// Kinds (measured on rendered r11 scenes; reference: one subject ≥ 60 % of the frame height, crops at the frame edge):
//   HeroMedium  1 person, waist up, 0.6–0.7 of the frame height, object at the chest     (talk, show, hold, phone)
//   HeroFull    1 person head to toe + 1 big object on the ground beside them           (stand by a boat/scooter/cart)
//   Exchange    2 people cropped at the thigh facing each other, the object between them held by both (serah-terima)
//   HeroAtWork  1 person + tool + work surface close: standing at a bench, or crouched at floor work (crouch: true)
//   CloseProp   hands + one big object filling the middle; the person is cropped (head out of frame)
//   OutdoorHero 1 person walking/standing outside + 2 muted background planes + consistent weather (mood)
//   Pair        2 people talking/pointing, front one larger, back one 0.92 × and higher (further away)
import React from "react";
import { Character, type CharacterProps } from "./Character";
import { Grain } from "./Grain";
import { useTheme } from "./theme";
import { MoodProvider, MoodBackdrop, Rain, useMood, type MoodName } from "./mood";
import { Contacts, type Contact } from "./interact";

export type ShotKind = "HeroMedium" | "HeroFull" | "Exchange" | "HeroAtWork" | "CloseProp" | "OutdoorHero" | "Pair";
export type Slot = { x: number; y: number; height: number; anchor: "feet"; flip?: boolean; name: string; cropOk?: boolean };
type Box = [number, number, number, number];
export type ShotLayout = {
  kind: ShotKind; w: number; h: number; mood: MoodName;
  /** min share of the frame height the hero's visible body must fill (render --check FILL) */
  fill: number;
  /** caption zones in px: keep them one flat value (sky/wall/backing) */
  text: { top?: [number, number]; bottom?: [number, number] };
  /** wall/floor or sky/street line; far + middle background planes stand on these lines */
  ground: number; planes: { far: number; mid: number };
  hero: Slot; partner?: Slot;
  /** where the object of the action goes (centre x, base or centre y) and its size in px */
  prop: { x: number; y: number; size: number };
  /** counter / cart / bench top under the action (Exchange with counter, HeroAtWork standing) */
  surface?: { y: number; x0: number; x1: number };
  /** flat disc behind the subject (indoor templates): fills the empty wall and frames the head + action */
  backing?: { x: number; y: number; r: number };
  /** keep this box calm: no rain streak, no busy set piece (hero face + action) */
  quiet: Box;
};
export type ShotOpts = {
  mood?: MoodName; text?: "top" | "bottom" | "none"; side?: "L" | "R"; counter?: boolean; crouch?: boolean;
  backing?: boolean; w?: number; h?: number; names?: [string, string?];
};

/** Build a template layout. All numbers scale with the frame (tuned on 1080 × 1920). */
export const shot = (kind: ShotKind, o: ShotOpts = {}): ShotLayout => {
  const w = o.w ?? 1080, h = o.h ?? 1920, k = h / 1920, sd = o.side === "R" ? -1 : 1;
  const top = o.text !== "none" && o.text !== "bottom" ? 380 * k : 0;
  const text = o.text === "none" ? {} : o.text === "bottom" ? { bottom: [h - 340 * k, h] as [number, number] } : { top: [0, 380 * k] as [number, number] };
  const n1 = o.names?.[0] ?? "hero", n2 = o.names?.[1] ?? "partner";
  const indoorDefault = (m: MoodName) => m === "indoor" || m === "indoorNight";
  const mood: MoodName = o.mood ?? (kind === "OutdoorHero" ? "day" : "indoor");
  const backingOn = o.backing ?? indoorDefault(mood);
  const cx = w / 2;
  switch (kind) {
    case "HeroMedium": {
      const H = 2000 * k, head = top + 90 * k, feet = head + H;
      return {
        kind, w, h, mood, fill: 0.6, text, ground: h + 10, planes: { far: feet - 0.5 * H, mid: feet - 0.42 * H },
        hero: { x: cx - sd * 30 * k, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        prop: { x: cx + sd * 0.1 * H, y: feet - 0.66 * H, size: 0.16 * H },
        backing: backingOn ? { x: cx, y: head + 0.17 * H, r: 0.23 * H } : undefined,
        quiet: [cx - 0.22 * H, head - 20 * k, cx + 0.22 * H, feet - 0.45 * H],
      };
    }
    case "HeroFull": {
      const H = 1250 * k, feet = 1770 * k, hx = sd > 0 ? 0.36 * w : 0.64 * w;
      return {
        kind, w, h, mood, fill: 0.6, text, ground: 1500 * k, planes: { far: 1500 * k, mid: 1540 * k },
        hero: { x: hx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        prop: { x: hx + sd * 0.42 * w, y: feet + 10 * k, size: 0.5 * H },
        backing: backingOn ? { x: hx + sd * 0.1 * w, y: feet - 0.72 * H, r: 0.36 * H } : undefined,
        quiet: [hx - 0.25 * H, feet - H - 20 * k, hx + 0.25 * H, feet - 0.4 * H],
      };
    }
    case "Exchange": {
      // two people in SIDE view facing each other (a side figure is ≈ 0.22 H wide, a front one 0.36 H: only side views
      // leave room for a big medium crop). With a counter: cropped at the hip by the counter, counter top at 0.5 H.
      const H = (o.counter ? 1820 : 1650) * k, feet = top + 90 * k + H, gx = 0.235 * w, rx = 0.755 * w;
      const surf = o.counter ? feet - 0.5 * H : undefined;
      return {
        kind, w, h, mood, fill: 0.5, text, ground: o.counter ? (surf! - 0.1 * H) : 1600 * k, planes: { far: (surf ?? 1600 * k) - 0.06 * H, mid: (surf ?? 1600 * k) - 0.03 * H },
        hero: { x: sd > 0 ? gx : rx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        partner: { x: sd > 0 ? rx : gx, y: feet + 30 * k, height: H * 0.95, anchor: "feet", name: n2, flip: sd > 0 },
        prop: { x: cx, y: surf !== undefined ? surf - 0.08 * H : feet - 0.62 * H, size: 0.18 * H },
        surface: surf !== undefined ? { y: surf, x0: -20, x1: w + 20 } : undefined,
        backing: backingOn ? { x: cx, y: feet - 0.8 * H, r: 0.3 * H } : undefined,
        quiet: [gx - 0.1 * H, feet - H - 20 * k, rx + 0.1 * H, feet - 0.55 * H],
      };
    }
    case "HeroAtWork": {
      if (o.crouch) {
        const H = 1650 * k, feet = 1800 * k, hx = sd > 0 ? 0.27 * w : 0.73 * w;
        return {
          kind, w, h, mood, fill: 0.45, text, ground: 1660 * k, planes: { far: 1660 * k, mid: 1660 * k },
          hero: { x: hx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
          prop: { x: hx + sd * 0.45 * w, y: feet - 0.22 * H, size: 0.44 * H },
          backing: backingOn ? { x: hx + sd * 0.18 * w, y: feet - 0.5 * H, r: 0.38 * H } : undefined,
          quiet: [hx - 0.2 * H, feet - 0.72 * H, hx + sd * 0.6 * w, feet - 0.1 * H],
        };
      }
      const H = 1750 * k, feet = top + 100 * k + H, hx = sd > 0 ? 0.36 * w : 0.64 * w, surf = feet - 0.5 * H;
      return {
        kind, w, h, mood, fill: 0.55, text, ground: surf - 0.1 * H, planes: { far: surf - 0.1 * H, mid: surf },
        hero: { x: hx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        prop: { x: hx + sd * 0.3 * w, y: surf, size: 0.14 * H },
        surface: { y: surf, x0: -20, x1: w + 20 },
        backing: backingOn ? { x: hx + sd * 0.12 * w, y: feet - 0.78 * H, r: 0.26 * H } : undefined,
        quiet: [hx - 0.2 * H, feet - H, hx + sd * 0.45 * w, surf],
      };
    }
    case "CloseProp": {
      // feet at 0.8 H: the chin sits just above the frame top; a table top at 0.68 of the frame hides the legs.
      // The object stands ON the table (prop.y = its base), both hands on it: hands + object + shirt only.
      const H = 3300 * k, feet = 0.8 * H, surf = 0.68 * h;
      return {
        kind, w, h, mood, fill: 0, text: o.text ? text : {}, ground: surf - 0.06 * h, planes: { far: h, mid: h },
        hero: { x: cx, y: feet, height: H, anchor: "feet", name: n1, cropOk: true },
        prop: { x: cx, y: surf + 6 * k, size: 0.17 * H },
        surface: { y: surf, x0: -20, x1: w + 20 },
        backing: backingOn ? { x: cx, y: 0.45 * h, r: 0.42 * w } : undefined,
        quiet: [0.1 * w, 0.3 * h, 0.9 * w, 0.75 * h],
      };
    }
    case "OutdoorHero": {
      const H = 1300 * k, feet = 1790 * k, hx = sd > 0 ? 0.44 * w : 0.56 * w;
      return {
        kind, w, h, mood, fill: 0.6, text, ground: 1520 * k, planes: { far: 1520 * k, mid: 1540 * k },
        hero: { x: hx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        prop: { x: hx, y: feet - 0.5 * H, size: 0.2 * H },
        backing: backingOn ? { x: hx, y: feet - 0.7 * H, r: 0.4 * H } : undefined,
        quiet: [hx - 0.3 * H, feet - 1.15 * H, hx + 0.3 * H, feet - 0.2 * H],
      };
    }
    case "Pair":
    default: {
      const H = 1260 * k, feet = top + 150 * k + H, fx = 0.24 * w, bx = 0.78 * w;
      return {
        kind: "Pair", w, h, mood, fill: 0.5, text, ground: feet - 0.42 * H, planes: { far: feet - 0.45 * H, mid: feet - 0.42 * H },
        hero: { x: sd > 0 ? fx : w - fx, y: feet, height: H, anchor: "feet", name: n1, flip: sd < 0 },
        partner: { x: sd > 0 ? bx : w - bx, y: feet - 40 * k, height: H * 0.92, anchor: "feet", name: n2, flip: sd > 0 },
        prop: { x: cx, y: feet - 0.66 * H, size: 0.14 * H },
        backing: backingOn ? { x: cx, y: feet - 0.8 * H, r: 0.3 * H } : undefined,
        quiet: [fx - 0.1 * H, feet - H, bx + 0.1 * H, feet - 0.5 * H],
      };
    }
  }
};

/** Every Character in a group: all bodies → children (props in scene px) → all hands, so every hand closes over the
 *  object even when two people hold it. `back` = props behind every body (a bag in a far hand: pass farHand="body"). */
export const Cast: React.FC<{ people: CharacterProps[]; back?: React.ReactNode; children?: React.ReactNode }> = ({ people, back, children }) => (
  <>
    {back}
    {people.map((p, i) => <Character key={"b" + i} {...p} layer="body" />)}
    {children}
    {people.map((p, i) => <Character key={"h" + i} {...p} layer="hands" />)}
  </>
);

/** Backing disc in the mood's backing colour (Vox: a big flat circle behind the subject). */
const Backing: React.FC<{ b: NonNullable<ShotLayout["backing"]>; color?: string }> = ({ b, color }) => {
  const m = useMood();
  return <circle cx={b.x} cy={b.y} r={b.r} fill={color ?? m.backing} data-vox-backing="1" />;
};

const Caption: React.FC<{ text: string; zone: [number, number]; w: number }> = ({ text, zone, w }) => {
  const t = useTheme(), m = useMood();
  const dark = m.name === "night" || m.name === "indoorNight";
  return <text x={w / 2} y={(zone[0] + zone[1]) / 2 + 34} textAnchor="middle" fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={92} fill={dark ? t.paper : t.ink}>{text}</text>;
};

/** Render a filled template: backdrop of the mood → backing disc → bg (set pieces; use depth 1/2 or useBgTone) →
 *  weather behind → children (Cast + props) → sparse weather in front (outside `quiet`) → fg → contacts → caption → grain.
 *  `nested` places the whole frame inside a bigger sheet (x, y, display width). */
export const Shot: React.FC<{
  layout: ShotLayout; bg?: React.ReactNode; fg?: React.ReactNode; children?: React.ReactNode; contacts?: Contact[];
  caption?: string; backingColor?: string; nested?: { x: number; y: number; width: number }; grain?: boolean; rainAvoid?: Box[];
}> = ({ layout: L, bg, fg, children, contacts, caption, backingColor, nested, grain = true, rainAvoid = [] }) => {
  const inner = (
    <MoodProvider mood={L.mood}>
      <g data-vox-shot={L.kind} data-vox-shot-hero={L.hero.name} data-vox-shot-fill={L.fill}>
        <MoodBackdrop w={L.w} h={L.h} ground={L.ground} calm={L.text.top?.[1] ?? 0} />
        {L.backing ? <Backing b={L.backing} color={backingColor} /> : null}
        {bg}
        <WeatherBack L={L} avoid={rainAvoid} />
        {children}
        <WeatherFront L={L} avoid={rainAvoid} />
        {fg}
        {contacts ? <Contacts list={contacts} /> : null}
        {caption && (L.text.top || L.text.bottom) ? <Caption text={caption} zone={(L.text.top ?? L.text.bottom)!} w={L.w} /> : null}
        {grain ? <Grain width={L.w} height={L.h} /> : null}
      </g>
    </MoodProvider>
  );
  if (nested) return <svg x={nested.x} y={nested.y} width={nested.width} height={(nested.width * L.h) / L.w} viewBox={`0 0 ${L.w} ${L.h}`}>{inner}</svg>;
  return <svg xmlns="http://www.w3.org/2000/svg" width={L.w} height={L.h} viewBox={`0 0 ${L.w} ${L.h}`}>{inner}</svg>;
};

const WeatherBack: React.FC<{ L: ShotLayout; avoid: Box[] }> = ({ L, avoid }) => {
  const m = useMood();
  if (m.weather !== "rain") return null;
  return <Rain w={L.w} y0={(L.text.top?.[1] ?? 0) + 30} y1={L.h - 60} avoid={avoid} count={110} />;
};
const WeatherFront: React.FC<{ L: ShotLayout; avoid: Box[] }> = ({ L, avoid }) => {
  const m = useMood();
  if (m.weather !== "rain") return null;
  return <Rain w={L.w} y0={(L.text.top?.[1] ?? 0) + 60} y1={L.h - 40} avoid={[L.quiet, ...avoid]} count={26} seed={97} front />;
};

