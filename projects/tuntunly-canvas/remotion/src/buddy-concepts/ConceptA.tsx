import React from 'react';
import { BuddyFigure, TONES, type ConceptProps, type EyeStyle, type Role, type RoleShape } from './shared';

/**
 * A · Mochi Ikal — a wide, squishy mochi that sits low and steady.
 * Plan wears one fat curl on top (an idea "twisting" into shape).
 * Family = low, soft, wider-than-tall bodies.
 */
const EYES: EyeStyle = { w: 21, h: 38, tilt: 8, mode: 'outward' };

const SHAPES: Record<Role, RoleShape> = {
  plan: {
    shapes: [
      // body pulls up into one kiss-curl: a single continuous silhouette
      'M 34 190 C 16 190 12 176 13 160 C 15 116 44 88 72 77 C 90 70 97 58 99 42 C 101 26 112 16 126 18 C 138 20 142 32 136 40 C 133 44 128 44 127 40 C 126 34 122 30 117 32 C 112 34 112 44 114 56 C 116 76 187 96 187 160 C 188 176 184 190 166 190 Z',
    ],
    eyes: [
      [78, 130],
      [122, 130],
    ],
  },
  research: {
    // leaf-tip pulled up to the right: "picking something up"
    shapes: [
      'M 34 190 C 16 190 14 176 15 160 C 18 112 50 82 96 78 C 124 76 146 66 168 46 C 168 70 170 86 177 104 C 184 122 187 140 187 160 C 188 176 184 190 166 190 Z',
    ],
    eyes: [
      [82, 136],
      [124, 136],
    ],
  },
  build: {
    // sturdy brick-mochi
    shapes: [
      'M 38 190 C 18 190 13 180 13 160 L 13 104 C 13 82 22 74 44 72 C 76 68 124 68 156 72 C 178 74 187 82 187 104 L 187 160 C 187 180 182 190 162 190 Z',
    ],
    eyes: [
      [78, 130],
      [122, 130],
    ],
  },
  review: {
    // a calm round ball
    shapes: ['M 100 56 C 140 56 168 86 168 124 C 168 166 142 190 100 190 C 58 190 32 166 32 124 C 32 86 60 56 100 56 Z'],
    eyes: [
      [80, 120],
      [120, 120],
    ],
    eyeScale: 0.9,
  },
};

export const ConceptA: React.FC<ConceptProps> = ({ role = 'plan', ...p }) => (
  <BuddyFigure shape={SHAPES[role]} tone={TONES[role]} eyeStyle={EYES} light={[62, 92]} {...p} />
);

export const META_A = {
  key: 'A' as const,
  name: 'A · Mochi Ikal',
  line: 'Mochi lebar yang tenang; puncaknya memilin jadi ikal. Empuk & ramah.',
  Comp: ConceptA,
  macro: { top: 17, eyeY: 130, cx: 100 },
};
