import { faceAttributes } from "./faceShapes.js";
import { LID, MOODS } from "./moods.js";

const FRAME_MS = 1000 / 30;
const FRAME_TOLERANCE_MS = 4;
const MAX_STEP_SECONDS = 0.05;
const SUBSTEPS = 4;
const BLINK_MS = 190;

const STARS = [
  [993, 237, 1012, 184],
  [1089, 361, 1130, 290],
  [170, 847, 122, 886],
  [255, 947, 226, 962],
];

const clamp = (value) => Math.max(0, Math.min(1, value));


function flatten(object) {
  const flat = {};
  for (const [key, value] of Object.entries(object)) {
    if (typeof value !== "object") flat[key] = value;
    else for (const [inner, number] of Object.entries(value)) flat[`${key}.${inner}`] = number;
  }
  return flat;
}

function nest(flat) {
  const object = {};
  for (const [path, value] of Object.entries(flat)) {
    const [key, inner] = path.split(".");
    if (inner) (object[key] ??= {})[inner] = value;
    else object[key] = value;
  }
  return object;
}

function loudness(time) {
  const syllables = Math.max(0, Math.sin(time / 73) * 0.5 + Math.sin(time / 41) * 0.3 + 0.35);
  return Math.min(1, syllables * (Math.sin(time / 620) > -0.75 ? 1 : 0));
}

export class AvatarAnimator {
  #svg;
  #elements = new Map();
  #written = new Map();
  #calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  #mood;
  #values;
  #velocities;
  #headset;
  #headsetVelocity = 0;
  #blinkStart = -Infinity;
  #nextBlink = performance.now() + 2500;
  #lastFrame = performance.now();
  #request;

  constructor(svg, mood) {
    this.#svg = svg;
    this.#mood = MOODS[mood];
    this.#values = flatten(this.#mood.face);
    this.#velocities = Object.fromEntries(Object.keys(this.#values).map((key) => [key, 0]));
    this.#headset = this.#mood.headset ? 1 : 0;
    this.#render(this.#lastFrame);
    this.#request = requestAnimationFrame(this.#frame);
  }

  setMood(name) {
    this.#mood = MOODS[name];
  }

  destroy() {
    cancelAnimationFrame(this.#request);
  }

  #frame = (now) => {
    this.#request = requestAnimationFrame(this.#frame);
    const elapsed = now - this.#lastFrame;
    if (elapsed < FRAME_MS - FRAME_TOLERANCE_MS) return;

    this.#lastFrame = now;
    this.#move(now, Math.min(MAX_STEP_SECONDS, elapsed / 1000));
    this.#render(now);
  };

  #move(now, seconds) {
    const goal = flatten(this.#mood.face);
    if (this.#mood.talking) {
      const volume = loudness(now);
      goal["m.m"] = 9 + volume * 27;
      goal["m.e"] = 8 - volume * 4;
      goal["m.L"] = 44 - volume * 6;
      goal["m.tg"] = volume * 1.4;
    }

    const headsetGoal = this.#mood.headset ? 1 : 0;
    const step = seconds / SUBSTEPS;
    for (let i = 0; i < SUBSTEPS; i++) {
      for (const key in this.#values) {
        const fast = this.#mood.talking && key.startsWith("m.");
        const stiffness = fast ? 900 : 210;
        const damping = fast ? 50 : 24;
        this.#velocities[key] += ((goal[key] - this.#values[key]) * stiffness - this.#velocities[key] * damping) * step;
        this.#values[key] += this.#velocities[key] * step;
      }
      this.#headsetVelocity += ((headsetGoal - this.#headset) * 130 - this.#headsetVelocity * 19) * step;
      this.#headset += this.#headsetVelocity * step;
    }
    if (this.#calm) this.#headset = headsetGoal;
  }

  #render(now) {
    this.#drawFace(now);
    this.#drawHeadset();
    this.#drawMotion(now);
  }

  #drawFace(now) {
    if (now > this.#nextBlink) {
      this.#blinkStart = now;
      this.#nextBlink = now + 2200 + Math.random() * 3500;
    }
    const blink = Math.sin(clamp((now - this.#blinkStart) / BLINK_MS) * Math.PI);
    const face = nest(this.#values);
    for (const eye of [face.l, face.r]) {
      const closing = blink * clamp(eye.hi);
      for (const key of ["L", "m", "e", "k", "y", "hi"]) eye[key] += (LID[key] - eye[key]) * closing;
      eye.m = Math.max(eye.m, 1);
      eye.e = Math.max(eye.e, 0);
    }
    face.m.m = Math.max(face.m.m, 1);
    face.m.e = Math.max(0, Math.min(face.m.e, face.m.m));

    for (const [id, attributes] of Object.entries(faceAttributes(face))) {
      for (const [name, value] of Object.entries(attributes)) this.#set(id, name, value);
    }
  }

  #drawHeadset() {
    const progress = this.#headset;
    const visible = this.#mood.headset || progress > 0.02;
    const opacity = clamp(progress * 1.6 - 0.2).toFixed(3);
    const offset = `translate(0 ${(-190 * (1 - progress)).toFixed(2)})`;

    this.#write(this.#svg, "svg", "data-headset", visible ? "on" : "off");
    for (const id of ["headset-back", "headset-front"]) {
      this.#set(id, "transform", offset);
      this.#set(id, "opacity", opacity);
    }
    this.#set("headset-shadow", "opacity", clamp(progress * 2 - 1).toFixed(3));

    STARS.forEach(([x, y, headsetX, headsetY], i) => {
      const position = `translate(${(x + (headsetX - x) * progress).toFixed(1)} ${(y + (headsetY - y) * progress).toFixed(1)})`;
      this.#write(this.#element(`star-${i}`).parentNode, `star-${i}-position`, "transform", position);
    });
  }

  #drawMotion(now) {
    const y = this.#calm ? 0 : Math.sin(now / this.#mood.bobPeriod) * 7;
    const tilt = this.#calm ? 0 : Math.sin(now / 1700) * 1.2;
    this.#set("moon", "transform", `translate(630 ${(615 + y).toFixed(2)}) rotate(${tilt.toFixed(2)}) translate(-630 -615)`);
    for (let i = 0; i < STARS.length; i++) {
      const size = this.#calm ? 1 : 0.9 + Math.sin(now / 520 + i * 1.9) * 0.14;
      this.#set(`star-${i}`, "transform", `scale(${size.toFixed(3)})`);
    }
  }

  #element(id) {
    let element = this.#elements.get(id);
    if (!element) {
      element = this.#svg.querySelector(`#${id}`);
      this.#elements.set(id, element);
    }
    return element;
  }

  #set(id, attribute, value) {
    this.#write(this.#element(id), id, attribute, value);
  }

  #write(element, id, attribute, value) {
    const key = `${id}.${attribute}`;
    if (this.#written.get(key) === value) return;
    this.#written.set(key, value);
    element.setAttribute(attribute, value);
  }
}
