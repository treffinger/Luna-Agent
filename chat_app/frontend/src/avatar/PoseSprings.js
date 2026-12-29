const SUBSTEPS = 4;
const TALKING_SPRING = { stiffness: 900, damping: 50 };
const ACCESSORY_SPRING = { stiffness: 130, damping: 19 };
const FACE_SPRING = { stiffness: 210, damping: 24 };

function loudness(time) {
  const syllables = Math.max(0, Math.sin(time / 73) * 0.5 + Math.sin(time / 41) * 0.3 + 0.35);
  return Math.min(1, syllables * (Math.sin(time / 620) > -0.75 ? 1 : 0));
}

function goalOf({ pose, headset, laptop, talking }, now) {
  const goal = { ...pose, headset: headset ? 1 : 0, laptop: laptop ? 1 : 0, talking: talking ? 1 : 0 };
  if (talking) {
    goal.mouthOpen = loudness(now);
    goal.mouthSmall = 1 - goal.mouthOpen;
  }
  return goal;
}

const blend = (from, to, share) => from + (to - from) * share;

function springOf(key, talking) {
  if (key === "headset" || key === "laptop" || key === "talking") return ACCESSORY_SPRING;
  if (!key.startsWith("mouth")) return FACE_SPRING;
  const share = Math.max(0, Math.min(1, talking));
  return {
    stiffness: blend(FACE_SPRING.stiffness, TALKING_SPRING.stiffness, share),
    damping: blend(FACE_SPRING.damping, TALKING_SPRING.damping, share),
  };
}

export class PoseSprings {
  #calm;
  #values;
  #velocities;

  constructor(mood, now, { calm = false } = {}) {
    this.#calm = calm;
    this.#values = goalOf(mood, now);
    this.#velocities = Object.fromEntries(Object.keys(this.#values).map((key) => [key, 0]));
  }

  get values() {
    return this.#values;
  }

  move(mood, now, seconds) {
    const goal = goalOf(mood, now);
    const step = seconds / SUBSTEPS;
    for (const key in this.#values) {
      const { stiffness, damping } = springOf(key, mood.talking ? this.#values.talking : 0);
      for (let i = 0; i < SUBSTEPS; i++) {
        this.#velocities[key] += ((goal[key] - this.#values[key]) * stiffness - this.#velocities[key] * damping) * step;
        this.#values[key] += this.#velocities[key] * step;
      }
    }
    if (this.#calm) Object.assign(this.#values, { headset: goal.headset, laptop: goal.laptop });
  }
}
