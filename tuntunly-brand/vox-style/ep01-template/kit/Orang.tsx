// Orang.tsx — tokoh Tuntunly Vox = `Character` pustaka vox-vector-draw + pose tambahan + pemeran tetap.
// Menggantikan Puppet.tsx (usang sejak v2). Asal (x, y) = telapak kaki (anchor "feet"): tokoh selalu menapak.
// Aturan pustaka berlaku: gerak = rotasi di sendi, pose berpindah lewat blendPose + spring, idle() di setiap tokoh di layar,
// seed idle berbeda per orang, jangan ganti view front<->side tanpa gerak cepat yang menutupinya (SKILL.md §7).
import React from "react";
import { Character, POSES, blendPose, spring, idle, walk, reach, RIG, handPositions, type Pose, type CharacterProps } from "./vox";
import { KANVAS } from "./tokens";

const armR = (tx: number, ty: number, bend: 1 | -1) => { const r = reach(RIG.shoulderX, RIG.shoulderY, tx, ty, bend); return { shoulderR: r.shoulder, elbowR: r.elbow }; };
const armL = (tx: number, ty: number, bend: 1 | -1) => { const r = reach(-RIG.shoulderX, RIG.shoulderY, tx, ty, bend); return { shoulderL: r.shoulder, elbowL: r.elbow }; };

/** Pose pustaka + pose cerita Tuntunly (data, bukan kode gambar). L/R = kiri/kanan LAYAR. */
export const POSE = {
  ...POSES,
  /** kaget/"loh": dua tangan terbuka setinggi dada, kepala sedikit mundur */
  kaget: { ...POSES.stand, head: -6, look: 0.8, ...armL(-250, -190, -1), wristL: -14, handL: "open" as const, ...armR(250, -190, 1), wristR: 14, handR: "open" as const },
  /** lesu: bahu jatuh, kepala menunduk ke kanan layar */
  lesu: { ...POSES.stand, torso: 2, head: 12, look: 0.7, shoulderL: -3, elbowL: 2, shoulderR: 3, elbowR: -2 },
  /** dorong (tampak depan): dua tangan ke depan-kanan layar, badan condong */
  dorongDepan: { ...POSES.stand, torso: 6, head: 2, look: 1, ...armL(150, -150, -1), handL: "fist" as const, ...armR(260, -150, -1), handR: "fist" as const },
  /** menulis/menunjuk papan ke atas-kanan layar (pakai flip untuk ke kiri) */
  menulis: { ...POSES.stand, torso: -2, head: -6, look: 1, ...armR(300, -420, -1), wristR: -10, handR: "point" as const },
  /** sorak kecil: satu tangan naik */
  sorak: { ...POSES.wave, smile: true },
} satisfies Record<string, Pose>;
export type NamaPose = keyof typeof POSE;

/** Siklus dorong (tampak samping, menghadap kanan layar; flip untuk ke kiri): kaki jalan + dua tangan lurus ke pegangan. */
export const dorong = (fase: number, kuat = 1): Pose => {
  const w = walk(fase, kuat);
  return { ...w, torso: 10, head: -4, shoulderL: 58, elbowL: 14, shoulderR: 62, elbowR: 12, handL: "fist", handR: "fist" };
};
/** Berdiri tampak samping memegang pegangan (gerobak diam). */
export const pegang: Pose = { ...dorong(0, 0), torso: 4, head: 0 };

/** Pose di frame dari kunci {at, pose}: pindah dengan spring pustaka (overshoot kecil), lalu idle. */
export const poseDi = (frame: number, kunci: { at: number; pose: Pose }[]): Pose => {
  let p = kunci[0].pose;
  for (let i = 1; i < kunci.length; i++) {
    if (frame < kunci[i].at) break;
    p = blendPose(p, kunci[i].pose, Math.min(1.06, spring(frame - kunci[i].at, KANVAS.fps)));
  }
  return p;
};

/** Pemeran tetap ep (lintas adegan: penjual A selalu baju pink, B hijau, ekonom kacamata). */
export const PEMERAN = {
  penjualA: { build: "regular", skin: "tan", hairStyle: "short", top: "tee", topColor: "pink", bottom: "pants", bottomColor: "ink" },
  penjualB: { build: "broad", skin: "brown", hairStyle: "curly", top: "tee", topColor: "green", bottom: "pants", bottomColor: "blue" },
  ekonom: { build: "regular", skin: "light", hair: "grey", hairStyle: "buzz", glasses: true, top: "shirt", topColor: "sky", collarColor: "ink", bottom: "pants", bottomColor: "sand" },
  /** pembeli: variasi build/kulit/rambut/baju (VX11: >= 2 build di grup 3+) */
  pembeli: [
    { build: "slim", skin: "light", hairStyle: "hijab", headwearColor: "orange", top: "sweater", topColor: "sky", bottom: "longSkirt", bottomColor: "forest" },
    { build: "regular", skin: "brown", hairStyle: "short", top: "tee", topColor: "yellow", bottom: "pants", bottomColor: "ink" },
    { build: "broad", skin: "tan", hairStyle: "buzz", top: "hoodie", topColor: "blue", bottom: "pants", bottomColor: "ink" },
    { build: "slim", skin: "deep", hairStyle: "long", top: "tee", topColor: "burnt", bottom: "pants", bottomColor: "sky" },
    { build: "regular", skin: "tan", hairStyle: "wavy", top: "sweater", topColor: "orange", bottom: "skirt", bottomColor: "ink" },
    { build: "slim", skin: "brown", hairStyle: "curly", top: "shirt", topColor: "cream", collarColor: "ink", bottom: "pants", bottomColor: "blue" },
    { build: "broad", skin: "light", hairStyle: "bun", top: "tee", topColor: "forest", bottom: "pants", bottomColor: "sand" },
  ],
} satisfies Record<string, Partial<CharacterProps> | Partial<CharacterProps>[]>;

/** Tokoh di layar: Character + idle (napas/ayun, seed per orang). `diam` mematikan idle (mis. di frame potong-zoom yang sama). */
export const Orang: React.FC<Omit<CharacterProps, "pose"> & { pose: Pose; frame: number; seed?: number; diam?: boolean }> = ({ pose, frame, seed = 0, diam, ...p }) => (
  <Character {...p} pose={diam ? pose : idle(pose, frame, KANVAS.fps, seed)} />
);

export { handPositions, RIG, walk, blendPose, spring };
export type { Pose };
