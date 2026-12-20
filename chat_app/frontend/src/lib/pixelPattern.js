const CELL = 8;

const BAYER = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
];

const HEIGHT = [[0, 0.3], [0.15, 0.3], [0.4, 0.15], [0.65, 0.16], [1, 0.54]];

const LIGHT = {
  bottom: [[0, [255, 176, 56]], [0.45, [122, 108, 255]], [1, [255, 102, 153]]],
  top: [[0, [170, 130, 185]], [0.45, [122, 108, 255]], [0.8, [200, 105, 205]], [1, [52, 160, 200]]],
};
const DARK = {
  bottom: [[0, [150, 105, 58]], [0.45, [70, 64, 140]], [1, [138, 62, 100]]],
  top: [[0, [94, 76, 112]], [0.45, [70, 64, 140]], [0.8, [108, 64, 122]], [1, [38, 92, 122]]],
};

const darkScheme = window.matchMedia("(prefers-color-scheme: dark)");

const arms = (distance, alpha) =>
  [[distance, 0], [-distance, 0], [0, distance], [0, -distance]].map(([dx, dy]) => [dx, dy, alpha]);

const DOT = [[0, 0, 0.75]];
const CROSS = [[0, 0, 0.95], ...arms(1, 0.4)];
const SPARKLE = [
  [0, 0, 1],
  ...arms(1, 0.65),
  ...arms(2, 0.35),
  ...arms(3, 0.15),
  ...[[1, 1], [-1, 1], [1, -1], [-1, -1]].map(([dx, dy]) => [dx, dy, 0.2]),
];

const STAR_COLOR = "rgb(214 222 255)";
const TILE = 20;
const STAR_CHANCE = 0.1;
const MARGIN = 3;

const mix = (a, b, t) => a + (b - a) * t;

function sample(stops, x, interpolate) {
  const i = Math.max(1, stops.findIndex(([pos]) => pos >= x));
  const [from, a] = stops[i - 1];
  const [to, b] = stops[i];
  return interpolate(a, b, (x - from) / (to - from));
}

const mixColor = (a, b, t) => a.map((channel, i) => mix(channel, b[i], t));

function random(x, y, salt) {
  let hash = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(salt, 1274126177);
  hash = Math.imul(hash ^ (hash >>> 13), 1103515245);
  return ((hash ^ (hash >>> 16)) >>> 0) / 2 ** 32;
}

function drawStars(ctx, width, height) {
  ctx.fillStyle = STAR_COLOR;
  const offset = (tile, salt, x, y) => tile * TILE + MARGIN + Math.floor(random(x, y, salt) * (TILE - 2 * MARGIN));

  for (let tileX = 0; tileX * TILE * CELL < width; tileX++) {
    for (let tileY = 0; tileY * TILE * CELL < height; tileY++) {
      if (random(tileX, tileY, 1) >= STAR_CHANCE) continue;

      const column = offset(tileX, 2, tileX, tileY);
      const row = offset(tileY, 3, tileX, tileY);
      if (column * CELL >= width) continue;

      const patternTop = height * (1 - sample(HEIGHT, (column * CELL) / width, mix));
      if ((row + 2 * MARGIN) * CELL > patternTop) continue;

      const size = random(tileX, tileY, 4);
      const star = size < 0.65 ? DOT : size < 0.92 ? CROSS : SPARKLE;
      for (const [dx, dy, alpha] of star) {
        ctx.globalAlpha = alpha;
        ctx.fillRect((column + dx) * CELL, (row + dy) * CELL, CELL, CELL);
      }
    }
  }
  ctx.globalAlpha = 1;
}

function draw(canvas) {
  const { clientWidth: width, clientHeight: height } = canvas;
  const scale = window.devicePixelRatio;
  canvas.width = width * scale;
  canvas.height = height * scale;

  const ctx = canvas.getContext("2d");
  ctx.scale(scale, scale);

  const palette = darkScheme.matches ? DARK : LIGHT;
  if (darkScheme.matches) drawStars(ctx, width, height);

  for (let column = 0; column * CELL < width; column++) {
    const x = (column * CELL) / width;
    const top = sample(HEIGHT, x, mix) * height;
    const bottomColor = sample(palette.bottom, x, mixColor);
    const topColor = sample(palette.top, x, mixColor);

    for (let row = 0; row * CELL < top; row++) {
      const rise = (row * CELL) / top;
      const density = 0.8 * (1 - rise) + 0.1;
      if (density <= (BAYER[row % 4][column % 4] + 0.5) / 16) continue;

      ctx.fillStyle = `rgb(${mixColor(bottomColor, topColor, rise).join(" ")})`;
      ctx.fillRect(column * CELL, height - (row + 1) * CELL, CELL, CELL);
    }
  }
}

export function initBackground(canvas) {
  const redraw = () => draw(canvas);
  const observer = new ResizeObserver(redraw);
  observer.observe(canvas);
  darkScheme.addEventListener("change", redraw);

  return () => {
    observer.disconnect();
    darkScheme.removeEventListener("change", redraw);
  };
}
