import { CATALOG } from "./catalog";
import { CAST, POSE_KEYS } from "./cast";
const props = CATALOG.map(({ draw, spec, ...e }) => ({ ...e, anchors: spec ? spec.anchors : undefined, keyDetails: spec?.keyDetails, thumb: `library/thumbs/${e.id}.png` }));
const cast = Object.values(CAST).map((c) => ({ ...c, views: ["front", "3q", "side"], poses: POSE_KEYS }));
console.log(JSON.stringify({ generated: "2026-11-29", sheets: ["library/sheets/cast-front-3q-side.png", "library/sheets/cast-poses.png", "library/sheets/props-1.png", "library/sheets/props-2.png", "library/sheets/interactions.png"], cast, props }, null, 1));
