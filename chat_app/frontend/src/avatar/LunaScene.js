import { Euler, PerspectiveCamera, Quaternion, Scene, Vector3, WebGLRenderer } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

import { MOODS } from "./moods.js";
import { PoseSprings } from "./PoseSprings.js";

const FRAME_MS = 1000 / 30;
const FRAME_TOLERANCE_MS = 4;
const MAX_STEP_SECONDS = 0.05;
const BLINK_MS = 190;

const ASPECT = 1126 / 1030;
const VIEW_CENTER = new Vector3(-0.025, 0.102, 0);
const VIEW_HALF_HEIGHT = 1.164;
const FIELD_OF_VIEW = 14;
const OVERSCAN = 1.16;

const HEADSET_LIFT = 0.5;
const LAPTOP_DROP = 0.2;
const LID_CLOSED = -Math.PI / 2;

const clamp = (value) => Math.max(0, Math.min(1, value));

export class LunaScene {
  #canvas;
  #camera = new PerspectiveCamera(FIELD_OF_VIEW, ASPECT, 0.1, 50);
  #scene = new Scene();
  #renderer;
  #resize;
  #calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  #mood;
  #springs;
  #parts;
  #morphs = [];
  #headPose;
  #laptopHeight;
  #lidOpen;
  #turn = new Quaternion();
  #angles = new Euler(0, 0, 0, "YXZ");
  #blinkStart = -Infinity;
  #nextBlink = 2500;
  #time = 0;
  #bobPhase = 0;
  #lastFrame = performance.now();
  #request;
  #destroyed = false;

  constructor(canvas, mood) {
    this.#canvas = canvas;
    this.#mood = MOODS[mood];
    this.#springs = new PoseSprings(this.#mood, this.#time, { calm: this.#calm });
    this.#renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
    this.#aimCamera();
    this.#resize = new ResizeObserver(() => this.#fit());
    this.#resize.observe(canvas);
  }

  async load(url) {
    const gltf = await new GLTFLoader().loadAsync(url);
    if (this.#destroyed) return;

    this.#collectParts(gltf.scene);
    this.#scene.add(gltf.scene);
    this.#request = requestAnimationFrame(this.#frame);
  }

  setMood(name) {
    this.#mood = MOODS[name];
  }

  destroy() {
    this.#destroyed = true;
    cancelAnimationFrame(this.#request);
    this.#resize.disconnect();
    this.#scene.traverse(({ geometry, material }) => {
      geometry?.dispose();
      material?.map?.dispose();
      material?.dispose();
    });
    this.#renderer.dispose();
    this.#renderer.forceContextLoss();
  }

  #aimCamera() {
    const distance = (VIEW_HALF_HEIGHT * OVERSCAN) / Math.tan((FIELD_OF_VIEW * Math.PI) / 360);
    this.#camera.position.set(VIEW_CENTER.x, VIEW_CENTER.y, distance);
    this.#camera.lookAt(VIEW_CENTER);
  }

  #collectParts(root) {
    const part = (name) => root.getObjectByName(name);
    this.#parts = {
      head: part("Head"),
      headset: part("Headset"),
      headsetSolid: this.#fadable(part("HeadsetBody")),
      headsetShadow: part("HeadsetShadow"),
      laptop: part("Laptop"),
      laptopLid: part("LaptopLid"),
      laptopSolid: this.#fadable(part("LaptopBase"), part("LaptopLidBody")),
      laptopGlow: part("LaptopGlow"),
      glowArc: part("Glow_eyesArc"),
      glowOpen: part("Glow_eyesOpen"),
      glowClosed: part("Glow_eyesClosed"),
    };
    this.#headPose = this.#parts.head.quaternion.clone();
    this.#laptopHeight = this.#parts.laptop.position.y;
    this.#lidOpen = this.#parts.laptopLid.rotation.x;
    root.traverse((object) => object.morphTargetDictionary && this.#morphs.push(object));
  }

  // While a part fades, a copy that only writes depth keeps its inside hidden.
  #fadable(...bodies) {
    const material = bodies[0].material;
    const depthMaterial = material.clone();
    depthMaterial.colorWrite = false;
    depthMaterial.transparent = true;
    const depths = bodies.map((body) => {
      const depth = body.clone();
      depth.material = depthMaterial;
      depth.renderOrder = 1;
      body.renderOrder = 2;
      body.parent.add(depth);
      return depth;
    });
    return { material, depths };
  }

  #fit() {
    const { clientWidth, clientHeight } = this.#canvas;
    if (!clientWidth || !clientHeight) return;
    this.#renderer.setPixelRatio(Math.max(2, Math.min(3, devicePixelRatio)));
    this.#renderer.setSize(clientWidth, clientHeight, false);
    this.#camera.aspect = clientWidth / clientHeight;
    this.#camera.zoom = Math.min(1, this.#camera.aspect / ASPECT);
    this.#camera.updateProjectionMatrix();
    if (this.#parts) this.#renderer.render(this.#scene, this.#camera);
  }

  #frame = (now) => {
    this.#request = requestAnimationFrame(this.#frame);
    const elapsed = now - this.#lastFrame;
    if (elapsed < FRAME_MS - FRAME_TOLERANCE_MS) return;

    this.#lastFrame = now;
    if (getComputedStyle(this.#canvas).visibility === "hidden") return;

    const seconds = Math.min(MAX_STEP_SECONDS, elapsed / 1000);
    this.#time += seconds * 1000;
    this.#bobPhase += (seconds * 1000) / this.#mood.bobPeriod;
    this.#springs.move(this.#mood, this.#time, seconds);
    this.#poseFace();
    this.#poseHeadset();
    this.#poseLaptop();
    this.#poseBody();
    this.#renderer.render(this.#scene, this.#camera);
  };

  #poseFace() {
    const time = this.#time;
    if (time > this.#nextBlink) {
      this.#blinkStart = time;
      this.#nextBlink = time + 2200 + Math.random() * 3500;
    }
    const { eyesOpen: open, eyesClosed: closed } = this.#springs.values;
    const blink = Math.sin(clamp((time - this.#blinkStart) / BLINK_MS) * Math.PI) * clamp(open);
    const weights = { ...this.#springs.values, eyesOpen: open * (1 - blink), eyesLid: blink };
    for (const { morphTargetDictionary, morphTargetInfluences } of this.#morphs) {
      for (const [name, index] of Object.entries(morphTargetDictionary)) morphTargetInfluences[index] = weights[name];
    }

    this.#fade(this.#parts.glowArc, 1 - (open + closed) * 1.5);
    this.#fade(this.#parts.glowOpen, (open * 1.5 - 0.5) * (1 - blink));
    this.#fade(this.#parts.glowClosed, closed * 1.5 - 0.5);
  }

  #poseHeadset() {
    const progress = this.#springs.values.headset;
    const { headset, headsetSolid, headsetShadow } = this.#parts;
    headset.visible = this.#mood.headset || progress > 0.02;
    headset.position.y = HEADSET_LIFT * (1 - progress);
    this.#fadeSolid(headsetSolid, progress);
    this.#fade(headsetShadow, progress * 2 - 1);
  }

  #poseLaptop() {
    const time = this.#time;
    const progress = this.#springs.values.laptop;
    const { laptop, laptopLid, laptopSolid, laptopGlow } = this.#parts;
    const bob = this.#calm ? 0 : Math.sin(this.#bobPhase - 0.6) * -0.008;
    const flicker = this.#calm ? 0 : Math.sin(time / 410) * 0.06 + Math.sin(time / 173) * 0.04;
    laptop.visible = this.#mood.laptop || progress > 0.02;
    laptop.position.y = this.#laptopHeight - LAPTOP_DROP * (1 - progress) + bob;
    laptopLid.rotation.x = LID_CLOSED + (this.#lidOpen - LID_CLOSED) * progress;
    this.#fadeSolid(laptopSolid, progress);
    this.#fade(laptopGlow, (progress * 2 - 1) * (0.9 + flicker));
  }

  #poseBody() {
    const time = this.#time;
    const { head } = this.#parts;
    const { yaw, pitch, roll, laptop } = this.#springs.values;
    const sway = this.#calm ? 0 : 1;
    head.position.y = Math.sin(this.#bobPhase) * -0.016 * sway;
    this.#angles.set(
      pitch + Math.sin(time / 2300) * 0.02 * sway,
      yaw + (Math.sin(time / 2900) * 0.05 + Math.sin(time / 800) * 0.035 * laptop) * sway,
      roll - Math.sin(time / 1700) * 0.021 * sway,
    );
    head.quaternion.copy(this.#turn.setFromEuler(this.#angles)).multiply(this.#headPose);
  }

  #fadeSolid({ material, depths }, progress) {
    const opacity = clamp(progress * 1.6 - 0.2);
    for (const depth of depths) depth.visible = opacity < 1;
    if (material.transparent !== opacity < 1) {
      material.transparent = opacity < 1;
      material.needsUpdate = true;
    }
    material.opacity = opacity;
  }

  #fade(object, opacity) {
    object.material.opacity = clamp(opacity);
    object.visible = opacity > 0.004;
  }
}
