// library/catalog.tsx: the prop catalogue as data (source of catalog.json / CATALOG.md / props sheets / thumbnails).
// status "ok" = reviewed at ±8/10 on its worksheet + in a scene, usable in easy mode; "draft" = do not use in easy mode.
import React from "react";
import type { PropSpec } from "../lib/prop";
import * as P from "./props";
import { BASKET, Basket, CUP, Cup, MUG, Mug, PITCHER, Pitcher } from "../lib/props";
import { BAG, Bag, BIKE, Bike, BOWL, Bowl, POT, Pot, UMBRELLA, Umbrella } from "../lib/props2";
import { Book, Phone, Laptop, Coins, Bulb, BarChart, Plant, Chair, Desk, DeskLamp } from "../lib/objects";
import { PiggyBank, Whiteboard } from "../lib/room";
import { WallClock, Counter } from "../lib/scene";
import { Scooter } from "../lib/outdoor";
import { Cart, CanShelf } from "../lib/sets";

export type Entry = {
  id: string; name: string; topic: string; from: string; status: "ok" | "draft";
  /** how a hand uses it: spec anchors, or the Character prop for the older components */
  grip: string; use: string; size: string; note?: string;
  spec?: PropSpec<any>;
  /** draw inside a cell: bottom-centre at (x, y), the cell is `c` px square */
  draw: (x: number, y: number, c: number) => React.ReactNode;
};

const specEntry = (C: React.FC<any>, spec: PropSpec<any>, e: Omit<Entry, "draw" | "grip" | "size" | "spec" | "name"> & { name?: string; grip?: string }): Entry => ({
  ...e, name: e.name ?? spec.name, spec,
  grip: e.grip ?? Object.keys(spec.anchors).filter((a) => a !== "base").join(", "),
  size: `${spec.sizeH[0]}–${spec.sizeH[1]} H (${spec.refNote}); sizeFor(${specName(spec)}, H)`,
  draw: (x, y, c) => <C x={x} y={y} size={(0.74 * c * spec.ref) / Math.max(...(spec.box ?? [spec.ref, spec.ref]))} />,
});
const specName = (s: PropSpec<any>) => s.name.replace(/([a-z])([A-Z])/g, "$1_$2").toUpperCase();

export const CATALOG: Entry[] = [
  // ---- money and paying
  specEntry(P.Banknote, P.BANKNOTE, { id: "banknote", topic: "uang", from: "library/props.tsx", status: "ok", use: 'act(p, "hold", { prop: Banknote }) · vars { count: 3, color: "pink" }' }),
  { id: "coins", name: "Coins", topic: "uang", from: "lib/objects.tsx", status: "ok", grip: "holdR={<Coin/>} for one coin; stacks lie on a surface", use: "<Coins x y size count/> on a counter; countCoins pose (SKILL §3.6)", size: "stack 0.05–0.06 H wide", draw: (x, y, c) => <Coins x={x} y={y} size={0.5 * c} /> },
  specEntry(P.Wallet, P.WALLET, { id: "wallet", topic: "uang", from: "library/props.tsx", status: "ok", use: 'act(p, "hold", { prop: Wallet }) · give/receive' }),
  { id: "piggybank", name: "PiggyBank", topic: "uang", from: "lib/room.tsx", status: "ok", grip: "slot: piggySlot(pig) + placeInto (coin drop)", use: "SKILL §3.6 row 'dropping a coin'", size: "≈ 0.18 H", draw: (x, y, c) => <PiggyBank x={x} y={y} size={0.62 * c} /> },
  specEntry(P.Calculator, P.CALCULATOR, { id: "calculator", topic: "uang", from: "library/props.tsx", status: "ok", use: 'act(p, "hold", { prop: Calculator }) · type: touch(..., "key", { hand: "point" })' }),
  specEntry(P.Card, P.CARD, { id: "card", topic: "uang", from: "library/props.tsx", status: "ok", use: 'act(p, "hold", { prop: Card }) · exchange(CARD, …, { from: "pinchL", to: "pinchR" })' }),
  specEntry(P.Qris, P.QRIS, { id: "qris", topic: "uang", from: "library/props.tsx", status: "ok", use: "stands on a counter: <Qris x y={top} size/>; a phone pointed at `code`" }),
  specEntry(P.Receipt, P.RECEIPT, { id: "receipt", topic: "uang", from: "library/props.tsx", status: "ok", use: 'act(p, "hold", { prop: Receipt }) (anchor pinch)' }),
  // ---- shopping and market
  specEntry(Basket, BASKET, { id: "basket", topic: "belanja", from: "lib/props.tsx", status: "ok", use: 'act(p, "carry", { prop: Basket })' }),
  specEntry(Bag, BAG, { id: "bag", topic: "belanja", from: "lib/props2.tsx", status: "ok", use: 'act(p, "carry", { prop: Bag }) (default carry prop)' }),
  specEntry(P.PlasticBag, P.PLASTIC_BAG, { id: "plasticbag", topic: "belanja", from: "library/props.tsx", status: "ok", use: 'exchange(PLASTIC_BAG, seller, buyer, { from: "ears", to: "under", giverHand: { hand: "fist", angle: 10 } }) · carry by "ears"' }),
  specEntry(P.Scale, P.SCALE, { id: "scale", topic: "belanja", from: "library/props.tsx", status: "ok", use: "stands on a counter/cart top; things lie at `pan`", note: "vars contents chili | none" }),
  { id: "cart", name: "Cart", topic: "belanja", from: "lib/sets.tsx", status: "ok", grip: "surface (rest hands on `top`)", use: "<Cart x0 x1 top bottom sign/> = counter of Exchange counter:true", size: "full frame width", draw: (x, y, c) => <Cart x0={x - 0.42 * c} x1={x + 0.42 * c} top={y - 0.55 * c} bottom={y} color="sky" /> },
  { id: "counter", name: "Counter", topic: "belanja", from: "lib/scene.tsx", status: "ok", grip: "surface; standingBehind() fits it", use: "warung etalase behind a seller (SKILL §3.6)", size: "top ≈ 0.47 H", draw: (x, y, c) => <Counter x={x} y={y} size={0.85 * c} tall={0.45 * c} /> },
  { id: "canshelf", name: "CanShelf", topic: "belanja", from: "lib/sets.tsx", status: "ok", grip: "none (background set piece, plane 1)", use: "shop wall behind people", size: "w in px", draw: (x, y, c) => <CanShelf x={x} y={y - 0.05 * c} w={0.62 * c} plane={0} /> },
  // ---- food and kitchen
  specEntry(Mug, MUG, { id: "mug", topic: "dapur", from: "lib/props.tsx", status: "ok", use: 'touch(p, MUG, place, "handle")' }),
  specEntry(Cup, CUP, { id: "cup", topic: "dapur", from: "lib/props.tsx", status: "ok", use: "pour target / exchange by saucerL-saucerR" }),
  specEntry(Pitcher, PITCHER, { id: "pitcher", topic: "dapur", from: "lib/props.tsx", status: "ok", use: 'act(p, "pour") (default pour prop, drawn 0.15 H)' }),
  specEntry(P.Plate, P.PLATE, { id: "plate", topic: "dapur", from: "library/props.tsx", status: "ok", use: 'act(p, "give", { prop: Plate }) · exchange rimL/rimR' }),
  specEntry(Bowl, BOWL, { id: "bowl", topic: "dapur", from: "lib/props2.tsx", status: "ok", use: "exchange(BOWL, …, { from: \"rimL\", to: \"rimR\" })" }),
  specEntry(Pot, POT, { id: "pot", topic: "dapur", from: "lib/props2.tsx", status: "ok", use: "on a counter + <Steam/>; carry by earL/earR" }),
  // ---- home, office, school
  { id: "book", name: "Book", topic: "belajar", from: "lib/objects.tsx", status: "ok", grip: "holdBoth (open) / holdR (closed)", use: "POSES.read + holdBoth={<Book open/>}", size: "open ≈ 0.22 H, closed 0.12 H", draw: (x, y, c) => <Book x={x} y={y - 0.2 * c} size={0.42 * c} open /> },
  specEntry(P.Smartphone, P.SMARTPHONE, { id: "smartphone", topic: "belajar", from: "library/props.tsx", status: "ok", use: 'act(p, "phone") / act(p, "type") (default)' }),
  { id: "phone", name: "Phone", topic: "belajar", from: "lib/objects.tsx", status: "ok", grip: "holdR (thumb on the bezel), hero offset", use: "Phone screen={…} hero (custom screen)", size: "0.16 H", draw: (x, y, c) => <Phone x={x} y={y - 0.06 * c} size={0.42 * c} /> },
  { id: "laptop", name: "Laptop / LaptopSide", topic: "belajar", from: "lib/objects.tsx", status: "ok", grip: "typeOn(keys)", use: "desk scenes: seatedSide()/seatedFront() (SKILL §3.5)", size: "0.3 H", draw: (x, y, c) => <Laptop x={x} y={y} size={0.75 * c} /> },
  specEntry(P.Clipboard, P.CLIPBOARD, { id: "clipboard", topic: "belajar", from: "library/props.tsx", status: "ok", use: 'act(p, "write") / act(p, "hold") (default hold prop)' }),
  specEntry(P.Calendar, P.CALENDAR, { id: "calendar", topic: "belajar", from: "library/props.tsx", status: "ok", use: "on a wall (bg) or held by pinch; vars circle = day index" }),
  { id: "whiteboard", name: "Whiteboard", topic: "belajar", from: "lib/room.tsx", status: "ok", grip: "whiteboardSlot(board).point(i) for pointAt", use: "pairAtBoard (SKILL §10.1)", size: "≈ 0.75 H wide", draw: (x, y, c) => <Whiteboard x={x} y={y} size={0.62 * c} tall={0.62 * c} points={[0.3, 0.6, 0.45, 0.8]} hero={3} /> },
  { id: "barchart", name: "BarChart", topic: "belajar", from: "lib/objects.tsx", status: "ok", grip: "none (on a board/screen)", use: "inside Whiteboard children or as a graphic", size: "free", draw: (x, y, c) => <BarChart x={x} y={y} size={0.7 * c} /> },
  { id: "bulb", name: "Bulb", topic: "belajar", from: "lib/objects.tsx", status: "ok", grip: "none (idea symbol above a head)", use: "beat 'idea': pops above the thinker", size: "0.2 H", draw: (x, y, c) => <Bulb x={x} y={y - 0.1 * c} size={0.6 * c} /> },
  { id: "wallclock", name: "WallClock", topic: "rumah", from: "lib/scene.tsx", status: "ok", grip: "none (wall)", use: "time of day: time={23.75}", size: "≈ 0.15 H", draw: (x, y, c) => <WallClock x={x} y={y - 0.06 * c} size={0.5 * c} time={7.25} /> },
  specEntry(P.Parcel, P.PARCEL, { id: "parcel", topic: "rumah", from: "library/props.tsx", status: "ok", use: 'act(p, "give") (default give prop) · exchange gripL/gripR' }),
  { id: "desk-chair", name: "Desk + Chair", topic: "rumah", from: "lib/objects.tsx", status: "ok", grip: "fitted by seatedSide()/seatedFront()", use: "never placed by eye (SKILL §3.5)", size: "from the fit helper", draw: (x, y, c) => <><Chair x={x - 0.22 * c} y={y} size={0.32 * c} /><Desk x={x + 0.12 * c} y={y} size={0.55 * c} /></> },
  { id: "desklamp", name: "DeskLamp", topic: "rumah", from: "lib/objects.tsx", status: "ok", grip: "none", use: "night desk: part=light → book → part=lamp", size: "0.25–0.3 H", draw: (x, y, c) => <DeskLamp x={x} y={y} size={0.7 * c} /> },
  specEntry(Umbrella, UMBRELLA, { id: "umbrella", topic: "luar", from: "lib/props2.tsx", status: "ok", use: 'holdIt(p, "R", UMBRELLA, handPt, { anchor: "handle" }) + mood rain' }),
  // ---- health and garden
  specEntry(P.Stethoscope, P.STETHOSCOPE, { id: "stethoscope", topic: "kesehatan", from: "library/props.tsx", status: "ok", use: 'touch(doc, STETHOSCOPE, { …chestOf(patient), at: "face" }, "grip", { hand: "pinch" }) + <StethoscopeTube neck={neckOf(doc)} …/>' }),
  specEntry(P.FirstAid, P.FIRST_AID, { id: "firstaid", topic: "kesehatan", from: "library/props.tsx", status: "ok", use: 'act(p, "carry", { prop: FirstAid }) (anchor handle) · on a shelf' }),
  specEntry(P.WateringCan, P.WATERING_CAN, { id: "wateringcan", topic: "kebun", from: "library/props.tsx", status: "ok", use: 'act(p, "pour", { prop: WateringCan, target }) + touch(..., "back") for the second hand' }),
  { id: "plant", name: "Plant", topic: "kebun", from: "lib/objects.tsx", status: "ok", grip: "pour target = pot top (size/300 × 130 above y)", use: "<Plant x y size/> on the ground or a table", size: "0.3–0.35 H", draw: (x, y, c) => <Plant x={x} y={y} size={0.72 * c} /> },
  // ---- vehicles
  specEntry(Bike, BIKE, { id: "bike", topic: "kendaraan", from: "lib/props2.tsx", status: "ok", use: "HeroFull prop slot; hands on saddle/rim with touch()" }),
  { id: "scooter", name: "Scooter", topic: "kendaraan", from: "lib/outdoor.tsx", status: "draft", grip: "none (parked; rider pose not solved)", use: "HeroFull prop slot / background (depth)", size: "≈ 0.9 H long", note: "riding pose not in the library: request it", draw: (x, y, c) => <Scooter x={x} y={y} size={0.85 * c} /> },
];
