const KEYBOARD_MIN_HEIGHT = 120;
const KEYBOARD_ESTIMATE = 0.5;
const KEYBOARD_TIMEOUT = 1000;

const DURATION = 370;
const EASING = "cubic-bezier(0.38, 0.7, 0.125, 1)";

const root = document.documentElement;
const touch = window.matchMedia("(pointer: coarse)");

let width = 0;
let fullHeight = 0;
let current = { height: 0, top: 0, keyboard: false };
let animation;
let timer;

const storageKey = () => `keyboard-height-${width}`;

function apply(next) {
  current = next;
  animation?.cancel();
  root.style.setProperty("--app-height", `${next.height}px`);
  root.style.setProperty("--app-full-height", `${fullHeight}px`);
  root.style.setProperty("--app-top", `${next.top}px`);
  root.toggleAttribute("data-keyboard", next.keyboard);
}

function slideFrom(height) {
  const keyframes = [{ height: `${height}px` }, { height: `${current.height}px` }];
  animation = document.getElementById("app").animate(keyframes, { duration: DURATION, easing: EASING });
}

const visibleHeight = () => document.getElementById("app").getBoundingClientRect().height;

function update() {
  const viewport = window.visualViewport;
  if (viewport.scale !== 1) return;

  const resized = viewport.width !== width;
  if (resized || !touch.matches) {
    width = viewport.width;
    fullHeight = 0;
  }

  fullHeight = Math.max(fullHeight, window.innerHeight, viewport.height);

  const keyboardHeight = fullHeight - viewport.height;
  const keyboard = touch.matches && keyboardHeight > KEYBOARD_MIN_HEIGHT;
  if (keyboard) localStorage.setItem(storageKey(), keyboardHeight);

  const next = { height: viewport.height, top: viewport.offsetTop, keyboard };
  if (!resized && next.height === current.height && next.top === current.top && keyboard === current.keyboard) return;

  const slides = !resized && (keyboard || current.keyboard) && next.top === 0 && current.top === 0;
  const from = visibleHeight();
  apply(next);
  if (slides) slideFrom(from);
}

function verifyLater() {
  clearTimeout(timer);
  timer = setTimeout(update, KEYBOARD_TIMEOUT);
}

export function openKeyboard(event) {
  const input = event.currentTarget;
  if (!touch.matches || document.activeElement === input || !event.cancelable) return;
  event.preventDefault();

  const keyboardHeight = Number(localStorage.getItem(storageKey())) || Math.round(fullHeight * KEYBOARD_ESTIMATE);
  const from = visibleHeight();
  apply({ height: fullHeight - keyboardHeight, top: 0, keyboard: true });
  input.focus({ preventScroll: true });
  slideFrom(from);
  verifyLater();
}

export function closeKeyboard() {
  if (!current.keyboard || current.top !== 0) return;
  const from = visibleHeight();
  apply({ height: fullHeight, top: 0, keyboard: false });
  slideFrom(from);
  verifyLater();
}

export function trackViewport() {
  const viewport = window.visualViewport;
  if (!viewport) return;
  root.style.setProperty("--keyboard-transition", `${DURATION}ms ${EASING}`);
  viewport.addEventListener("resize", update);
  viewport.addEventListener("scroll", update);
  update();
}
