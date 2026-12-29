<script setup>
import { onBeforeUnmount, onMounted, ref, useTemplateRef, watch } from "vue";

import LunaStars from "./LunaStars.vue";
import { MOODS } from "./moods.js";
import modelUrl from "./luna.glb?url";
import placeholderUrl from "./luna.png?url";

const PLACEHOLDER_MOOD = "happy";

const props = defineProps({
  mood: { type: String, default: "neutral", validator: (mood) => mood in MOODS },
});

const canvas = useTemplateRef("canvas");
const ready = ref(false);
let scene;
let unmounted = false;

onMounted(async () => {
  try {
    const { LunaScene } = await import("./LunaScene.js");
    if (unmounted) return;
    scene = new LunaScene(canvas.value, PLACEHOLDER_MOOD);
    scene.setMood(props.mood);
    await scene.load(modelUrl);
    ready.value = !unmounted;
  } catch (error) {
    if (unmounted) return;
    console.warn("Showing a still picture, because the 3D avatar could not start.", error);
    scene?.destroy();
    scene = undefined;
  }
});
onBeforeUnmount(() => {
  unmounted = true;
  scene?.destroy();
});
watch(
  () => props.mood,
  (mood) => scene?.setMood(mood),
);
</script>

<template>
  <div aria-hidden="true">
    <div class="relative aspect-[1126/1030] w-full">
      <div class="absolute top-[-8%] left-[-8%] h-[116%] w-[116%]">
        <img v-if="!ready" :src="placeholderUrl" alt="" class="absolute top-[16.73%] left-[16.88%] w-[67.95%]" />
        <canvas ref="canvas" class="absolute inset-0 size-full" :class="{ invisible: !ready }" />
      </div>
      <LunaStars :beside-headset="ready && MOODS[mood].headset" class="absolute inset-0 size-full" />
    </div>
  </div>
</template>
