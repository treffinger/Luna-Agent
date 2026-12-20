const SEGMENTS = 14;
const EYE_DISTANCE = 191;

const fixed = (value) => value.toFixed(1);
const point = ([x, y]) => `${fixed(x)} ${fixed(y)}`;
const round = (value) => +value.toFixed(2);
const clamp = (value) => Math.max(0, Math.min(1, value));

function curve(points) {
  let path = "";
  for (let i = 0; i < points.length - 1; i++) {
    const before = points[i - 1] || points[i];
    const from = points[i];
    const to = points[i + 1];
    const after = points[i + 2] || to;
    const first = [from[0] + (to[0] - before[0]) / 6, from[1] + (to[1] - before[1]) / 6];
    const second = [to[0] - (after[0] - from[0]) / 6, to[1] - (after[1] - from[1]) / 6];
    path += `C${point(first)} ${point(second)} ${point(to)}`;
  }
  return path;
}

export function shape({ L, m, e, k }) {
  const upper = [];
  const lower = [];
  const bend = Math.abs(k) < 0.5 ? (k < 0 ? -0.5 : 0.5) : k;
  const radius = (L * L + bend * bend) / (2 * bend);
  for (let i = 0; i <= SEGMENTS; i++) {
    const t = Math.sin((i / SEGMENTS - 0.5) * Math.PI);
    const angle = 2 * Math.atan(bend / L) * t;
    const x = radius * Math.sin(angle);
    const y = radius * (1 - Math.cos(angle)) - bend / 2;
    const nx = Math.sin(angle);
    const ny = -Math.cos(angle);
    const width = e + (m - e) * Math.pow(Math.max(0, 1 - t * t), 0.5 + 0.5 * Math.min(1, (3 * e) / m));
    upper.push([x + nx * width, y + ny * width]);
    lower.push([x - nx * width, y - ny * width]);
  }
  lower.reverse();
  const cap = fixed(Math.max(0.1, e));
  const arc = `A${cap} ${cap} 0 0 1 `;
  return `M${point(upper[0])}${curve(upper)}${arc}${point(lower[0])}${curve(lower)}${arc}${point(upper[0])}Z`;
}

function eyeAttributes(id, eye, x, gazeX, gazeY) {
  const d = shape(eye);
  const arch = clamp(eye.k / 62);
  const glow = { L: eye.L * 0.8, m: 3 + 18 * arch, e: 2, k: eye.k * 0.74 };
  return {
    [id]: { transform: `translate(${x} ${round(eye.y)}) rotate(${round(eye.r)})` },
    [`${id}-shape`]: { d },
    [`${id}-edge`]: { d },
    [`${id}-halo`]: { d, opacity: round(eye.glow) },
    [`${id}-glow`]: {
      d: shape(glow),
      opacity: round(eye.glow * (0.25 + 0.75 * arch)),
      transform: `translate(0 ${round(eye.m - eye.k / 2 + glow.k / 2)})`,
    },
    [`${id}-hi`]: {
      opacity: round(clamp(eye.hi)),
      transform: `translate(${round(gazeX * 8)} ${round(gazeY * 4)}) scale(${round(eye.L / 39)} ${round(Math.max(0.05, eye.m / 53))})`,
    },
  };
}

export function faceAttributes({ l, r, m: mouth, rot, gx, gy }) {
  const d = shape(mouth);
  return {
    face: { transform: `translate(${round(651 + gx * 16)} ${round(548 + gy * 13)}) rotate(${round(-13.3 + rot)})` },
    ...eyeAttributes("eye-l", l, -EYE_DISTANCE, gx, gy),
    ...eyeAttributes("eye-r", r, EYE_DISTANCE, gx, gy),
    mouth: { transform: `translate(${round(mouth.x)} ${round(mouth.y)}) rotate(${round(mouth.r)})` },
    "mouth-shape": { d },
    "mouth-edge": { d },
    "mouth-clip-path": { d },
    tongue: {
      opacity: round(clamp(mouth.tg)),
      cy: round(-mouth.k * 0.5 + mouth.m * 0.95),
      rx: round(mouth.L * 0.62),
      ry: round(Math.max(1, mouth.m * 0.72)),
    },
  };
}
