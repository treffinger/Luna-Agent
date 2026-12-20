const ARC = { L: 79, m: 27, e: 12.5, k: 62, r: 0, y: 0, hi: 0, glow: 1 };
const OPEN = { L: 56, m: 73, e: 0, k: 0, r: 0, y: 2, hi: 1, glow: 0.75 };
export const LID = { L: 55, m: 9, e: 8, k: -18, r: 0, y: 12, hi: 0, glow: 0.5 };
const CLOSED = { ...LID, L: 77, m: 17, e: 11, k: -48 };
const SMILE = { L: 50, m: 14, e: 12, k: -23, r: 0, x: -4, y: 63, tg: 0 };

function face(l, r, mouth, pose) {
  return { l, r, m: { ...SMILE, ...mouth }, rot: 0, gx: 0, gy: 0, ...pose };
}

function mood(expression, { headset = false, talking = false, bobPeriod = 900 } = {}) {
  return { face: expression, headset, talking, bobPeriod };
}

export const MOODS = {
  neutral: mood(face(OPEN, OPEN, { L: 40, m: 11, e: 9, k: -20 })),
  happy: mood(face(ARC, ARC, {})),
  thinking: mood(
    face(
      OPEN,
      OPEN,
      { L: 29, m: 11, e: 10, k: -11, r: -13, x: 30, y: 60 },
      { gx: 1.8, gy: -2.4, rot: -7 },
    ),
  ),
  sleeping: mood(face(CLOSED, CLOSED, { L: 14, m: 15, e: 0, k: 0, y: 76 }, { gy: 0.3 }), { bobPeriod: 1500 }),
  phone: mood(face(OPEN, OPEN, { L: 44, m: 24, e: 5, k: -16, y: 66, tg: 1 }), { headset: true, talking: true }),
};
