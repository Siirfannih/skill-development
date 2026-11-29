// library/index.ts: ONE import for easy mode = the whole r11 lib + the asset library (cast, props, person contacts).
//   import { shot, Shot, Cast, person, act, exchange, PlasticBag, PLASTIC_BAG, … } from "<path>/library";
// `Cast` here is the library Cast: the lib layering group (<Cast people={…}>) plus <Cast.Rina …/> members.
export * from "../lib";
export { Cast, CAST, CAST_IDS, POSE_KEYS, person, act, basePose, sizeFor, kneeAt } from "./cast";
export type { CastId, Identity, Person, PoseKey, View, Acted, ActOpts, Age } from "./cast";
export * from "./props";
export { handOnShoulder, holdHands, BodyAnchors, shoulderTop, chestOf, neckOf } from "./interact";
export type { BodyPoint } from "./interact";
