import React from 'react';
import { BuddyFigure, TONES, type ConceptProps, type EyeStyle, type Role, type RoleShape } from './shared';

/**
 * B · Kacang Melaju — a tall bean leaning forward, quiff swept back by its own speed.
 * The guide who is already a step ahead ("tuntun"). Family = tall, leaning, directional.
 */
const EYES: EyeStyle = { w: 18, h: 40, tilt: 12, mode: 'same' };

const SHAPES: Record<Role, RoleShape> = {
  plan: {
    shapes: [
      'M 62 190 C 40 190 33 172 35 150 C 38 116 44 90 58 72 C 64 64 70 56 70 50 C 70 44 64 42 58 42 C 50 42 42 38 42 30 C 42 22 50 18 60 18 C 92 16 128 26 148 50 C 162 68 166 96 166 128 C 166 168 152 190 124 190 Z',
    ],
    eyes: [
      [101, 100],
      [135, 100],
    ],
  },
  research: {
    // big forward forehead: peering into the material
    shapes: [
      'M 58 190 C 36 190 30 172 32 150 C 34 112 46 80 74 58 C 98 40 134 34 156 46 C 176 58 177 84 172 110 C 166 150 156 190 124 190 Z',
    ],
    eyes: [
      [112, 96],
      [147, 96],
    ],
  },
  build: {
    // short, wide, flat-topped: planted and ready to work
    shapes: [
      'M 52 190 C 30 190 24 176 25 154 C 26 128 30 108 44 96 C 56 86 82 80 112 78 C 140 76 160 82 168 98 C 178 118 178 140 176 160 C 174 182 162 190 140 190 Z',
    ],
    eyes: [
      [100, 128],
      [136, 128],
    ],
    eyeScale: 0.9,
  },
  review: {
    // upright capsule: no lean, stands still and checks
    shapes: ['M 100 26 C 126 26 142 44 142 72 L 142 160 C 142 180 132 190 112 190 L 88 190 C 68 190 58 180 58 160 L 58 72 C 58 44 74 26 100 26 Z'],
    eyes: [
      [84, 84],
      [116, 84],
    ],
    eyeScale: 0.78,
  },
};

export const ConceptB: React.FC<ConceptProps> = ({ role = 'plan', ...p }) => (
  <BuddyFigure
    shape={SHAPES[role]}
    tone={TONES[role]}
    eyeStyle={role === 'review' ? { ...EYES, tilt: 0 } : EYES}
    light={[72, 70]}
    {...p}
  />
);

export const META_B = {
  key: 'B' as const,
  name: 'B · Kacang Melaju',
  line: 'Kacang tegak yang condong ke depan; jambul tersibak kecepatan.',
  Comp: ConceptB,
  macro: { top: 18, eyeY: 100, cx: 104 },
};
