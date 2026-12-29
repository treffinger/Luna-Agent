const REST = {
  eyesOpen: 0,
  eyesClosed: 0,
  mouthSmall: 0,
  mouthSkewed: 0,
  mouthRound: 0,
  mouthOpen: 0,
  yaw: 0,
  pitch: 0,
  roll: 0,
};

function mood(pose, { headset = false, laptop = false, talking = false, bobPeriod = 900 } = {}) {
  return { pose: { ...REST, ...pose }, headset, laptop, talking, bobPeriod };
}

export const MOODS = {
  neutral: mood({ eyesOpen: 1, mouthSmall: 1 }),
  happy: mood({}),
  thinking: mood({ eyesOpen: 1, mouthSkewed: 1, yaw: 0.09, pitch: -0.13, roll: 0.12 }),
  sleeping: mood({ eyesClosed: 1, mouthRound: 1, pitch: 0.13, roll: -0.08 }, { bobPeriod: 1500 }),
  working: mood({ eyesOpen: 1, mouthSmall: 1, yaw: 0.2, pitch: 0.17, roll: -0.222 }, { laptop: true }),
  phone: mood({ eyesOpen: 1, mouthSmall: 1 }, { headset: true, talking: true }),
};
