import React from 'react';
import { BuddyFigure, TONES, type ConceptProps, type EyeStyle, type Role, type RoleShape } from './shared';

/**
 * C · Ubin Tunas — a soft squircle (app-icon calm) with a two-leaf sprout:
 * a plan is a seed that's about to grow. Family = geometric tiles, each a different tile.
 */
const EYES: EyeStyle = { w: 20, h: 34, tilt: 0, mode: 'same' };

/** Squarer superellipse tile from x0..x1, top..190. */
const TILE = (top: number, x0 = 22, x1 = 178) => {
  const cx = (x0 + x1) / 2;
  const mid = (top + 190) / 2;
  const r = (x1 - x0) * 0.14;
  return `M ${cx} ${top} C ${x1 - r} ${top} ${x1} ${top + 3} ${x1} ${mid} C ${x1} 187 ${x1 - r} 190 ${cx} 190 C ${x0 + r} 190 ${x0} 187 ${x0} ${mid} C ${x0} ${top + 3} ${x0 + r} ${top} ${cx} ${top} Z`;
};

const SHAPES: Record<Role, RoleShape> = {
  plan: {
    shapes: [
      TILE(70),
      // seedling: short stem + two leaves opening up
      'M 86 74 C 93 72 95 68 95 61 L 105 61 C 105 68 107 72 114 74 Z',
      'M 103 59 C 94 46 80 40 64 42 C 66 56 80 64 103 64 Z',
      'M 97 62 C 104 42 120 30 142 28 C 142 50 128 62 97 66 Z',
    ],
    eyes: [
      [78, 130],
      [122, 130],
    ],
  },
  research: {
    // round lens
    shapes: ['M 100 58 C 140 58 168 88 168 125 C 168 164 140 190 100 190 C 60 190 32 164 32 125 C 32 88 60 58 100 58 Z'],
    eyes: [
      [81, 122],
      [119, 122],
    ],
    eyeScale: 0.9,
  },
  build: {
    // a puzzle tile: knob on the side, fits into the work
    shapes: [TILE(80, 18, 162), 'M 156 118 L 166 118 C 166 110 172 106 180 106 C 190 106 197 116 197 128 C 197 140 190 150 180 150 C 172 150 166 146 166 138 L 156 138 Z'],
    eyes: [
      [72, 134],
      [110, 134],
    ],
    eyeScale: 0.9,
  },
  review: {
    // soft shield: the quality gate
    shapes: [
      'M 100 54 C 136 54 166 58 174 66 C 180 112 168 158 112 188 C 104 192 96 192 88 188 C 32 158 20 112 26 66 C 34 58 64 54 100 54 Z',
    ],
    eyes: [
      [81, 112],
      [119, 112],
    ],
    eyeScale: 0.9,
  },
};

export const ConceptC: React.FC<ConceptProps> = ({ role = 'plan', ...p }) => (
  <BuddyFigure shape={SHAPES[role]} tone={TONES[role]} eyeStyle={EYES} light={[60, 86]} {...p} />
);

export const META_C = {
  key: 'C' as const,
  name: 'C · Ubin Tunas',
  line: 'Ubin lembut serapi ikon aplikasi; tunas dua daun = rencana yang tumbuh.',
  Comp: ConceptC,
  macro: { top: 28, eyeY: 130, cx: 100 },
};
